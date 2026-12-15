#!/usr/bin/env python3
"""Keeps the Maria Cacau pages in Notion equal to local files, through the `ntn` CLI.

    mc_notion.py push <feature.json> [--only ID,ID] [--force]   features and test scenarios
    mc_notion.py scenarios [--feature NAME]                    lists id, status, active, title

`push` creates what has no page yet, rewrites only the sections it owns, and skips what did not
change. It never touches Status or Ativo of an existing scenario: those belong to the user.
"""

import argparse
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

FEATURES = "4358775d-8565-81bd-9cee-000bffb6a3b6"
SCENARIOS = "4358775d-8565-81bc-ab48-000bfdd5ae90"

OWNED = {"A dor", "Como funciona", "Regras", "Fluxo completo", "Telas", "Fora do escopo", "Decisões vigentes",
         "Perguntas em aberto", "Fluxo", "Cenário", "Observação", "Teste"}


class NotionError(RuntimeError):
    pass


# Notion

def ntn(path, body=None, method=None):
    # A POST that creates is never repeated after a 5xx: Notion may have created the page already.
    creating = (method or ("POST" if body is not None else "GET")) == "POST" and not path.endswith(("/query", "/search"))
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
            raise NotionError(f"{path}: no answer in 90 s" + (" (the page may have been created: look for it before trying again)" if creating else ""))
        try:
            data = json.loads(result.stdout)
        except ValueError:
            data = {"object": "error", "message": (result.stderr or result.stdout).strip()[:300]}
        if data.get("object") != "error":
            time.sleep(0.35)
            return data
        status = data.get("status")
        if creating and status in (500, 502, 503, 504):
            raise NotionError(f"{path}: {data.get('message')} (the page may have been created: look for it before trying again)")
        if status not in (429, 500, 502, 503, 504):
            break
        time.sleep(2 ** attempt)
    raise NotionError(f"{path}: {data.get('message')}")


IMAGE_KINDS = {".png": "image/png", ".gif": "image/gif"}


def upload(image: Path) -> str:
    kind = IMAGE_KINDS[image.suffix.lower()]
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
    errors += [f"image type not supported (use PNG or GIF): {name}" for name in names
               if name and Path(name).suffix.lower() not in IMAGE_KINDS]
    return errors + [f"image not found: {name}" for name in names if name and not (base / name).is_file()]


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
    commands.add_parser("scenarios").add_argument("--feature")
    args = parser.parse_args(argv)
    try:
        if args.command == "push":
            push(args.file, {i for i in args.only.split(",") if i}, args.force)
        else:
            list_scenarios(args.feature)
    except Exception as error:  # noqa: BLE001 - whatever fails, the caller must see STATUS: ERROR
        print(f"STATUS: ERROR\n{error or type(error).__name__}", file=sys.stderr)
        return 1
    print("STATUS: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
