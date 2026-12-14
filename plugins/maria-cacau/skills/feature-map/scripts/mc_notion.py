#!/usr/bin/env python3
"""Keeps the Maria Cacau pages in Notion equal to local files, through the `ntn` CLI.

    mc_notion.py push <feature.json> [--only ID,ID] [--force]   features and test scenarios
    mc_notion.py card <card.json> [--check]                    creates one board card, or only validates it
    mc_notion.py card-status <KTK-n> "<Status>"                moves one board card
    mc_notion.py scenarios [--feature NAME]                    lists id, status, active, title

`push` creates what has no page yet, rewrites only the sections it owns, and skips what did not
change. It never touches Status or Ativo of an existing scenario: those belong to the user.
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

FEATURES = "4358775d-8565-81bd-9cee-000bffb6a3b6"
SCENARIOS = "4358775d-8565-81bc-ab48-000bfdd5ae90"
CARDS = "07cd4c1f-4474-4a3c-a97a-e21ebb2053a7"
PROJECT = "2368775d-8565-803d-8f47-f38a1525d4d0"

OWNED = {"A dor", "Como funciona", "Regras", "Fluxo completo", "Telas", "Fora do escopo", "Decisões vigentes",
         "Perguntas em aberto", "Fluxo", "Cenário", "Observação", "Teste"}
CARD_TYPES = ("Task", "Bug", "Spike", "Melhoria", "Ideia", "Apoio", "Ferramenta")
CARD_STATUS = ("Backlog", "A fazer", "Em análise", "Em andamento", "Pausada", "Code review",
               "Validação de design", "Validação de QA", "Aprovada", "Concluída", "Entregue",
               "Descartada")


class NotionError(RuntimeError):
    pass


# Notion

def ntn(path, body=None, method=None):
    command = ["ntn", "api", path]
    if body is not None:
        command += ["-X", method or "POST", "-d", "@-"]
    elif method:
        command += ["-X", method]
    for attempt in range(4):
        try:
            result = subprocess.run(command, input=json.dumps(body) if body is not None else None,
                                    stdin=subprocess.DEVNULL if body is None else None,
                                    capture_output=True, text=True, timeout=90)
        except FileNotFoundError:
            raise NotionError("the `ntn` CLI is not installed")
        except subprocess.TimeoutExpired:
            raise NotionError(f"{path}: no answer in 90 s")
        try:
            data = json.loads(result.stdout)
        except ValueError:
            data = {"object": "error", "message": (result.stderr or result.stdout).strip()[:300]}
        if data.get("object") != "error":
            time.sleep(0.35)
            return data
        if data.get("status") not in (429, 500, 502, 503, 504):
            break
        time.sleep(2 ** attempt)
    raise NotionError(f"{path}: {data.get('message')}")


def upload(image: Path) -> str:
    kind = {".png": "image/png", ".gif": "image/gif"}[image.suffix.lower()]
    with image.open("rb") as stream:
        result = subprocess.run(["ntn", "files", "create", "--filename", image.name, "--content-type", kind, "--json"],
                                stdin=stream, capture_output=True, text=True, timeout=180)
    try:
        return json.loads(result.stdout)["id"]
    except (ValueError, KeyError):
        raise NotionError(f"upload of {image.name} failed: {(result.stderr or result.stdout).strip()[:200]}")


def rows(source, where=None):
    cursor, found = None, []
    while True:
        body = {"page_size": 100, **({"filter": where} if where else {}), **({"start_cursor": cursor} if cursor else {})}
        data = ntn(f"/v1/data_sources/{source}/query", body)
        found += data["results"]
        if not data.get("has_more"):
            return found
        cursor = data["next_cursor"]


def children(page):
    cursor, found = None, []
    while True:
        data = ntn(f"/v1/blocks/{page}/children?page_size=100" + (f"&start_cursor={cursor}" if cursor else ""))
        found += data["results"]
        if not data.get("has_more"):
            return found
        cursor = data["next_cursor"]


# Blocks

def text(content, bold=False):
    return {"type": "text", "text": {"content": content}, "annotations": {"bold": bold}}


def heading(title):
    return {"type": "heading_2", "heading_2": {"rich_text": [text(title)]}}


def paragraph(*parts):
    return {"type": "paragraph", "paragraph": {"rich_text": list(parts)}}


def bullet(content):
    return {"type": "bulleted_list_item", "bulleted_list_item": {"rich_text": [text(content)]}}


def picture(path):
    return {"type": "image", "local": str(path)}


def steps(word, lines):
    return [paragraph(text(word if index == 0 else "E", True), text(" " + line)) for index, line in enumerate(lines)]


def scenario_blocks(scenario, image):
    blocks = [heading("Fluxo"), picture(image)] if image else []
    blocks += [heading("Cenário"), *steps("Dado", scenario["given"]), *steps("Quando", scenario["when"]),
               *steps("Então", scenario["then"])]
    if scenario.get("note"):
        blocks += [heading("Observação"), paragraph(text(scenario["note"]))]
    return blocks + [heading("Teste"), paragraph(text(scenario.get("test") or "Ainda não automatizado."))]


def bold(content):
    """`**text**` becomes bold; everything else is literal."""
    return [text(part, index % 2 == 1) for index, part in enumerate(content.split("**")) if part]


def callout(emoji, color, content):
    return {"type": "callout", "callout": {"rich_text": bold(content), "color": f"{color}_background",
                                           "icon": {"type": "emoji", "emoji": emoji}}}


def table(header, lines):
    cells = [[bold(str(cell)) for cell in line] for line in [header, *lines]]
    return {"type": "table", "table": {"table_width": len(header), "has_column_header": True, "has_row_header": False,
            "children": [{"type": "table_row", "table_row": {"cells": line}} for line in cells]}}


def captioned(base, item):
    return {**picture(base / item["image"]), "caption": item.get("caption", "")}


def gallery(base, items):
    """Two pictures a row, each with its caption."""
    blocks = []
    for index in range(0, len(items), 2):
        columns = [{"type": "column", "column": {"children": [captioned(base, item)]}} for item in items[index:index + 2]]
        if len(columns) == 1:
            columns.append({"type": "column", "column": {"children": [paragraph(text(" "))]}})
        blocks.append({"type": "column_list", "column_list": {"children": columns}})
    return blocks


def toggle(title, kids, as_heading=False):
    """`kids` go in a second request: Notion refuses this many levels at once."""
    if as_heading:
        block = heading(title)
        block["heading_2"]["is_toggleable"] = True
    else:
        block = {"type": "toggle", "toggle": {"rich_text": [text(title, True)]}}
    return {**block, "kids": kids}


def pending(question):
    lines = [f"**PENDENTE:** {question['question']}", f"**Opções:** {' / '.join(question['options'])}",
             f"**Quem decide:** {question['owner']}"]
    return callout("❓", "yellow", "\n".join(lines))


def content(base, part):
    """Blocks of one part of a card or toggle: text, bullets, todo, table, code, image and gallery, in this order."""
    blocks = [paragraph(*bold(line)) for line in part.get("text", [])]
    blocks += [{"type": "bulleted_list_item", "bulleted_list_item": {"rich_text": bold(line)}} for line in part.get("bullets", [])]
    blocks += [{"type": "to_do", "to_do": {"rich_text": bold(item["text"]), "checked": item.get("done", False)}}
               for item in part.get("todo", [])]
    if part.get("table"):
        blocks.append(table(part["table"][0], part["table"][1:]))
    if part.get("code"):
        blocks.append({"type": "code", "code": {"language": part.get("language", "python"), "rich_text": [text(part["code"])]}})
    if part.get("image"):
        blocks.append(captioned(base, part))
    return blocks + gallery(base, part.get("gallery", []))


def feature_blocks(feature, base):
    blocks = [callout("🎯", "blue", f"**A dor:** {feature['pain']}")]
    if feature.get("how"):
        blocks += [heading("Como funciona"), paragraph(*bold(feature["how"]))]
    if feature.get("flow"):
        blocks += [heading("Fluxo completo"), picture(base / feature["flow"])]
    if feature.get("screens"):
        blocks.append(toggle("Telas", gallery(base, feature["screens"]), as_heading=True))
    if feature.get("rules"):
        blocks += [heading("Regras"), table(["Nº", "Regra"], [[f"R{n}", rule] for n, rule in enumerate(feature["rules"], 1)])]
    if feature.get("out_of_scope"):
        blocks += [heading("Fora do escopo"), *map(bullet, feature["out_of_scope"])]
    if feature.get("decisions"):
        blocks += [heading("Decisões vigentes"), table(["Decisão", "Por quê", "Data"], feature["decisions"])]
    if feature.get("questions"):
        blocks += [heading("Perguntas em aberto"), *map(pending, feature["questions"])]
    return blocks


def card_blocks(data, base):
    blocks = [callout("🎯", "blue", f"**{data.get('why_label', 'Por quê')}:** {data['why']}"),
              callout("✅", "green", f"**Pronto quando:** {data['done']}")]
    if data.get("context"):
        blocks.append(paragraph(*bold(data["context"])))
    for section in data["sections"]:
        inner = content(base, section)
        if section.get("toggle"):
            blocks.append(toggle(section["heading"], inner, as_heading=True))
            continue
        blocks += [heading(section["heading"]), *inner]
        blocks += [toggle(item["title"], content(base, item)) for item in section.get("toggles", [])]
    if data.get("questions"):
        blocks += [heading("Perguntas em aberto"), *map(pending, data["questions"])]
    if data.get("delivery"):
        blocks += [heading("Entrega"), table(data["delivery"][0], data["delivery"][1:])]
    return blocks


def walk(value, change):
    """Copies nested blocks, replacing each local picture with `change(picture)`."""
    if isinstance(value, list):
        return [walk(item, change) for item in value]
    if isinstance(value, dict):
        return change(value) if "local" in value else {key: walk(item, change) for key, item in value.items()}
    return value


def digest(blocks, properties):
    """Pictures count by content, so a redrawn but identical one is not uploaded again."""
    seen = walk(blocks, lambda b: {**b, "local": hashlib.sha256(Path(b["local"]).read_bytes()).hexdigest()})
    return hashlib.sha256(json.dumps([seen, properties], sort_keys=True).encode()).hexdigest()


def owned_ids(blocks):
    """The opening callout, and blocks from an owned heading up to the next heading that is not owned."""
    ids, inside = [], False
    for index, block in enumerate(blocks):
        kind = block["type"]
        words = "".join(t["plain_text"] for t in (block[kind] or {}).get("rich_text", [])).strip()
        if kind.startswith("heading_"):
            inside = words in OWNED
        if inside or (index == 0 and kind == "callout" and words.startswith("A dor")):
            ids.append(block["id"])
    return ids


def sent_picture(block):
    return {"type": "image", "image": {"type": "file_upload", "file_upload": {"id": upload(Path(block["local"]))},
                                       "caption": [text(block["caption"])] if block.get("caption") else []}}


def append(parent, blocks, at_start=False):
    ready = walk(blocks, sent_picture)
    body = {"children": [{key: value for key, value in block.items() if key != "kids"} for block in ready]}
    if at_start:
        body["position"] = {"type": "start"}
    created = ntn(f"/v1/blocks/{parent}/children", body, "PATCH")["results"]
    for block, result in zip(ready, created):
        if block.get("kids"):
            append(result["id"], block["kids"])


def write_body(page, blocks, new):
    """New content goes in before the old one leaves: a failure never leaves the page empty."""
    old = [] if new else owned_ids(children(page))
    append(page, blocks, at_start=True)
    for block in old:
        ntn(f"/v1/blocks/{block}", method="DELETE")


# Commands

def validate(data, base):
    errors = []
    feature = data.get("feature") or {}
    errors += [f"feature: missing '{key}'" for key in ("name", "pain") if not feature.get(key)]
    seen = set()
    for index, scenario in enumerate(data.get("scenarios", []), 1):
        where = scenario.get("id") or f"scenario {index}"
        errors += [f"{where}: missing '{key}'" for key in ("title", "type", "given", "when", "then") if not scenario.get(key)]
        errors += [f"{where}: '{key}' must be a list" for key in ("given", "when", "then")
                   if scenario.get(key) and not isinstance(scenario[key], list)]
        if scenario.get("type") not in (None, "Smoke", "Automation"):
            errors.append(f"{where}: type must be Smoke or Automation")
        if scenario.get("title") in seen:
            errors.append(f"{where}: repeated title")
        seen.add(scenario.get("title"))
    names = [feature.get("flow")] + [s["image"] for s in feature.get("screens", [])]
    names += [s.get("image") for s in data.get("scenarios", [])]
    return errors + [f"image not found: {name}" for name in names if name and not (base / name).is_file()]


def pictures(value):
    if isinstance(value, dict):
        found = [value["image"]] if isinstance(value.get("image"), str) else []
        return found + [name for item in value.values() for name in pictures(item)]
    return [name for item in value for name in pictures(item)] if isinstance(value, list) else []


def validate_card(data, base):
    errors = [f"card: missing '{key}'" for key in ("title", "type", "summary", "why", "done", "sections") if not data.get(key)]
    if data.get("type") not in CARD_TYPES:
        errors.append(f"card: type must be one of {', '.join(CARD_TYPES)}")
    for section in data.get("sections", []):
        if not section.get("heading") or len(section) < 2:
            errors.append(f"card: empty section '{section.get('heading', '?')}'")
        many = [k for k in ("image", "gallery") if section.get(k)]
        if len(many) > 1:
            errors.append(f"{section['heading']}: one large picture or a gallery in a toggle, not both")
        if section.get("gallery") and not section.get("toggle"):
            errors.append(f"{section['heading']}: a gallery goes inside a toggle")
    for question in data.get("questions", []):
        errors += [f"question: missing '{key}'" for key in ("question", "options", "owner") if not question.get(key)]
    return errors + [f"image not found: {name}" for name in pictures(data) if not (base / name).is_file()]


def title_of(page, column):
    return "".join(t["plain_text"] for t in page["properties"][column]["title"])


def number_of(page):
    unique = page["properties"]["ID"]["unique_id"]
    return f"{unique['prefix']}-{unique['number']}"


def relation(*ids):
    return {"relation": [{"id": i} for i in ids if i]}


def push(file, only, force):
    path = Path(file)
    data, base = json.loads(path.read_text(encoding="utf-8")), path.parent
    errors = validate(data, base)
    if errors:
        raise NotionError("\n".join(errors))
    state_path = base / ".notion-state.json"
    state = json.loads(state_path.read_text()) if state_path.exists() else {}

    def save(key, value):
        state[key] = value
        state_path.write_text(json.dumps(state, indent=1, sort_keys=True))

    feature = data["feature"]
    image = base / feature["flow"] if feature.get("flow") else None
    blocks = feature_blocks(feature, base)
    properties = {"Dor": {"rich_text": [text(feature["pain"])]},
                  "Fluxo": {"select": {"name": feature.get("flow_kind") or ("Com telas" if image else "Sem fluxo")}}}
    page = next((p for p in rows(FEATURES) if title_of(p, "Feature") == feature["name"]), None)
    mark = digest(blocks, properties)
    if page and state.get("feature") == mark and not force:
        print(f"=  {number_of(page)} {feature['name']}")
    else:
        new = page is None
        if new:
            first = {**properties, "Feature": {"title": [text(feature["name"])]},
                     "Status": {"status": {"name": feature.get("status", "Em estudo")}}}
            page = ntn("/v1/pages", {"parent": {"type": "data_source_id", "data_source_id": FEATURES}, "properties": first})
        else:
            ntn(f"/v1/pages/{page['id']}", {"properties": properties}, "PATCH")
        write_body(page["id"], blocks, new)
        save("feature", mark)
        print(f"{'+' if new else '~'}  {number_of(page)} {feature['name']}")

    existing = {number_of(p): p for p in rows(SCENARIOS)}
    by_title = {title_of(p, "Cenário"): p for p in existing.values()
                if page["id"] in [r["id"] for r in p["properties"]["Feature"]["relation"]]}
    for scenario in data.get("scenarios", []):
        target = existing.get(scenario.get("id")) if scenario.get("id") else by_title.get(scenario["title"])
        if scenario.get("id") and not target:
            raise NotionError(f"{scenario['id']} does not exist in Notion")
        owners = [r["id"] for r in target["properties"]["Feature"]["relation"]] if target else []
        if owners and page["id"] not in owners:
            raise NotionError(f"{scenario['id']} belongs to another feature")
        if only and (scenario.get("id") or "") not in only:
            continue
        blocks = scenario_blocks(scenario, base / scenario["image"] if scenario.get("image") else None)
        properties = {"Cenário": {"title": [text(scenario["title"])]}, "Tipo": {"select": {"name": scenario["type"]}},
                      "Feature": relation(page["id"])}
        mark = digest(blocks, properties)
        key = scenario.get("id") or (number_of(target) if target else None)
        if target and state.get(key) == mark and not force:
            print(f"=  {key} {scenario['title']}")
            continue
        new = target is None
        if new:
            first = {**properties, "Status": {"status": {"name": "Proposto"}}, "Ativo": {"checkbox": True},
                     "Card": relation(data.get("card"))}
            target = ntn("/v1/pages", {"parent": {"type": "data_source_id", "data_source_id": SCENARIOS}, "properties": first})
            key = number_of(target)
            scenario["id"] = key
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        else:
            ntn(f"/v1/pages/{target['id']}", {"properties": properties}, "PATCH")
        write_body(target["id"], blocks, new)
        save(key, mark)
        print(f"{'+' if new else '~'}  {key} {scenario['title']}")
    print(page["url"])


def board_card(number):
    found = rows(CARDS, {"property": "ID", "unique_id": {"equals": int(str(number).upper().removeprefix("KTK-"))}})
    if len(found) != 1:
        raise NotionError(f"{number}: {len(found)} cards found")
    if PROJECT not in [r["id"] for r in found[0]["properties"]["Projeto"]["relation"]]:
        raise NotionError(f"{number} is not a Maria Cacau card")
    return found[0]


def board_script():
    """board.py of the kings-workspace plugin: the one place that creates a board card."""
    if os.environ.get("KINGS_BOARD_SCRIPT"):
        return Path(os.environ["KINGS_BOARD_SCRIPT"])
    listed = subprocess.run(["claude", "plugin", "list", "--json"], stdin=subprocess.DEVNULL, capture_output=True,
                            text=True, timeout=60)
    for plugin in json.loads(listed.stdout or "[]"):
        if plugin["id"].startswith("kings-workspace@") and plugin.get("enabled"):
            script = Path(plugin.get("readFromFolder") or plugin["installPath"]) / "skills/board/scripts/board.py"
            if script.is_file():
                return script
    raise NotionError("cards are created by the kings-workspace plugin, which is not installed: "
                      "claude plugin install kings-workspace@kingsai")


def create_item(item):
    """Creates the card with board.py and returns its page id."""
    profile = os.environ.get("KINGS_BOARD_FILE") or str(Path.home() / ".kings-ai/board/board.json")
    with tempfile.TemporaryDirectory() as folder:
        file = Path(folder) / "item.json"
        file.write_text(json.dumps(item, ensure_ascii=False), encoding="utf-8")
        try:
            result = subprocess.run([sys.executable, str(board_script()), "item", str(file)], stdin=subprocess.DEVNULL,
                                    env={**os.environ, "KINGS_BOARD_FILE": profile}, capture_output=True, text=True, timeout=300)
        except subprocess.TimeoutExpired:
            raise NotionError("board.py: no answer in 300 s; the card may exist already")
    created = re.search(r"^\+  .*?([0-9a-f]{32})$", result.stdout, re.M)
    if result.returncode or not created:
        raise NotionError((result.stdout + result.stderr).strip())
    print(created[0])
    return created[1]


def card(file, check):
    path = Path(file)
    data, base = json.loads(path.read_text(encoding="utf-8")), path.parent
    errors = validate_card(data, base)
    if errors:
        raise NotionError("\n".join(errors))
    blocks = card_blocks(data, base)
    if data.get("questions"):
        print(f"!  {len(data['questions'])} open question(s): not ready for an agent")
    if check:
        return
    item = {key: data[key] for key in ("title", "type", "summary", "priority") if data.get(key)}
    if data.get("parent"):
        board_card(data["parent"])
        item["parent"] = data["parent"]
    append(create_item({**item, "project": PROJECT}), blocks)


def card_status(number, status):
    if status not in CARD_STATUS:
        raise NotionError(f"unknown status '{status}'. Use one of: {', '.join(CARD_STATUS)}")
    found = board_card(number)
    ntn(f"/v1/pages/{found['id']}", {"properties": {"Status": {"status": {"name": status}}}}, "PATCH")
    print(f"~  {number} {title_of(found, 'Nome')} -> {status}")


def list_scenarios(feature):
    names = {p["id"]: title_of(p, "Feature") for p in rows(FEATURES)}
    for page in sorted(rows(SCENARIOS), key=lambda p: p["properties"]["ID"]["unique_id"]["number"]):
        values = page["properties"]
        owners = [names.get(r["id"], "?") for r in values["Feature"]["relation"]]
        if feature and feature not in owners:
            continue
        print("\t".join([number_of(page), ", ".join(owners), values["Status"]["status"]["name"],
                         "on" if values["Ativo"]["checkbox"] else "off", title_of(page, "Cenário")]))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("push")
    one.add_argument("file")
    one.add_argument("--only", default="")
    one.add_argument("--force", action="store_true")
    one = commands.add_parser("card")
    one.add_argument("file")
    one.add_argument("--check", action="store_true")
    one = commands.add_parser("card-status")
    one.add_argument("number")
    one.add_argument("status")
    commands.add_parser("scenarios").add_argument("--feature")
    args = parser.parse_args(argv)
    try:
        if args.command == "push":
            push(args.file, {i for i in args.only.split(",") if i}, args.force)
        elif args.command == "card":
            card(args.file, args.check)
        elif args.command == "card-status":
            card_status(args.number, args.status)
        else:
            list_scenarios(args.feature)
    except (NotionError, OSError, ValueError) as error:
        print(f"STATUS: ERROR\n{error}", file=sys.stderr)
        return 1
    print("STATUS: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
