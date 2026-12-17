"""Checks a pull request (or a PR about to be opened) against the Maria Cacau git flow.

  check_pr.py --repo OWNER/REPO --pr N            an open or merged PR, read with `gh`
  check_pr.py --repo OWNER/REPO --draft FILE      a PR not opened yet: JSON with
                                                  title, body, labels, base, head

Prints one line per rule, `OK` or `FAIL <rule>: <what to change>`, and exits 1 when any rule
fails. The release-type bracket ([MAJOR]/[MINOR]/[PATCH]/[NONE]) is required only when the
repo's pull request workflow turns the title check on (`pr-title: true`), and refused otherwise.
"""
import argparse
import base64
import json
import re
import subprocess
import sys

TYPES = {
    # title type: labels it must carry
    "Feature": {"enhancement"},
    "Fix": {"bug"},
    "Test": {"tests", "no-evidence"},
    "CI": {"CI-CD"},
    "Docs": {"documentation"},
    "Refactor": {"enhancement"},
}
TEST_KINDS = ("tests:automation", "tests:smoke", "tests:unit")
AREA_LABELS = {"design system": "design-system"}
# Repos that are an area themselves: repeating it in the title says nothing.
REPO_AREA = {"Maria-Cacau/MC-DesignSystem": "design system"}
NO_EVIDENCE = "no-evidence"
NO_VERSION = "no-version"
VERSION_TYPES = ("MAJOR", "MINOR", "PATCH", "NONE")
BRANCH_PREFIX = {"Feature": "feature", "Fix": "fix", "Test": "test", "CI": "ci", "Docs": "docs", "Refactor": "refactor"}
BOT_HEADS = re.compile(r"^release/\d+\.\d+\.\d+$")
SYNC_LABEL = "gitflow-sync"
# Sync PRs only pull merged work down the flow: main -> develop, develop -> an epic.
SYNC_PAIRS = re.compile(r"^(main->develop|develop->epic/.+)$")
TITLE = re.compile(
    # The card goes only when there is one, the release type only in repos that check it.
    r"^(?=[A-Z\[])(?:(?:\[(?P<card>KTK-\d+)\])?(?:\[(?P<version>[A-Z]+)\])? )?"
    r"(?P<type>[A-Za-z]+)(?: - (?P<area>[^:]+))?: "
    r"(?P<text>\S.*)$"
)
# The evidence check reads any Notion link of the section; `[EVD-n](link)` is the preferred form.
EVIDENCE_LINK = re.compile(r"https://(?:app\.notion\.com|www\.notion\.so|notion\.so)/\S+")
SECTION = re.compile(r"^## +(.+?)\s*$", re.M)


def gh(*args: str) -> str:
    result = subprocess.run(["gh", *args], capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"gh {' '.join(args)}: {result.stderr.strip()}")
    return result.stdout


def version_required(repo: str, ref: str) -> bool:
    """True when the repo's pull request workflow at `ref` runs the title check."""
    # pr.yml is the standard (one workflow per PR); older repos wire the check in pre-merge.yml.
    for workflow in ("pr.yml", "pre-merge.yml"):
        text = workflow_text(repo, ref, workflow)
        if text is not None:
            if re.search(r"^\s*pr-title:\s*true\s*$", text, re.M):
                return True
            break
    # Maria-Cacau-Actions validates the title in its own pipeline.yml, with the pr-title-check action.
    pipeline = workflow_text(repo, ref, "pipeline.yml")
    return pipeline is not None and re.search(r"^\s*(?:-\s*)?uses:\s*\S*/pr-title-check@", pipeline, re.M) is not None


def workflow_text(repo: str, ref: str, workflow: str) -> str | None:
    result = subprocess.run(
        ["gh", "api", f"repos/{repo}/contents/.github/workflows/{workflow}?ref={ref}", "-q", ".content"],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        return None
    return base64.b64decode(result.stdout.strip() or b"").decode(errors="replace")


def sections(body: str) -> dict[str, str]:
    """Body split by `## ` headings, HTML comments removed."""
    clean = re.sub(r"<!--.*?-->", "", body or "", flags=re.S)
    parts = SECTION.split(clean)
    return {parts[i].strip(): parts[i + 1].strip() for i in range(1, len(parts) - 1, 2)}


def check(pr: dict, needs_version: bool, repo: str = "") -> list[str]:
    title, body, base, head = pr["title"].strip(), pr.get("body") or "", pr["base"], pr["head"]
    labels = set(pr.get("labels", []))
    results = []

    def rule(name: str, ok: bool, fix: str) -> None:
        results.append("OK   " + name if ok else f"FAIL {name}: {fix}")

    if BOT_HEADS.match(head):
        return ["OK   release branch: opened by the release workflow, not checked"]

    if SYNC_PAIRS.match(f"{head}->{base}"):
        rule("sync label", SYNC_LABEL in labels, f"a {head} -> {base} sync PR carries the label {SYNC_LABEL}")
        return results

    match = TITLE.match(title)
    rule("title format", bool(match),
         "use `[KTK-<n>] <Type>: <text>`, or `<Type> - <Area>: <text>` when the area adds something (card only when there is one), "
         "e.g. `[KTK-239] Feature: DSProgressBar`")
    kind = match.group("type") if match else ""
    rule("title type", kind in TYPES, f"type must be one of {', '.join(TYPES)} (got '{kind}')")
    version = match.group("version") if match else None
    if needs_version and base == "main":
        rule("release type", version in VERSION_TYPES or (version is None and NO_VERSION in labels),
             "this repo checks the release type: `[KTK-<n>][MINOR] <Type>: ...` with MAJOR, MINOR, PATCH or NONE, or label `no-version`")
    elif not needs_version:
        # A repo that checks the type asks for it only where a version is made (PRs into main); elsewhere it is ignored.
        rule("release type", version is None, "this repo has no release type in the title: remove the `[...]` after the card")
    card = match.group("card") if match else ""

    if kind in TYPES:
        missing = TYPES[kind] - labels
        rule("type label", not missing, f"add label(s) {', '.join(sorted(missing))} for a {kind} PR")
    if kind == "Test":
        rule("test label", bool(labels & set(TEST_KINDS)), f"say which tests: {', '.join(TEST_KINDS)}")
    area = (match.group("area") or "").strip().lower() if match else ""
    if area and area == REPO_AREA.get(repo):
        rule("title area", False, f"drop the area, the repo already is {match.group('area')}: `<Type>: <text>`")
    elif area in AREA_LABELS:
        rule("area label", AREA_LABELS[area] in labels, f"add label {AREA_LABELS[area]} for the {match.group('area')} area")

    parts = sections(body)
    infos = parts.get("Infos", "")
    if card:
        rule("Infos card", re.search(rf"\|\s*Card\s*\|\s*\[{re.escape(card)}\]\(https://\S+\)", infos) is not None,
             f"`## Infos` needs the row `| Card | [{card}](<card link>) |` with the same card as the title")
    rule("Overview", bool(parts.get("Overview")), "fill `## Overview` with what changes and why, in 1-3 sentences")
    adjustments = [line for line in parts.get("Ajustes feitos", "").splitlines() if re.match(r"^\s*-\s+\S", line)]
    rule("Ajustes feitos", bool(adjustments), "list the changes as bullets under `## Ajustes feitos`")
    evidence = EVIDENCE_LINK.search(parts.get("Evidências", "")) is not None
    # Whether a PR has evidence of its own is a judgement (Docs, workflow/evidence.md); the script only
    # checks that one of the two is there.
    rule("evidence", evidence or NO_EVIDENCE in labels,
         "link the evidence under `## Evidências` as `[EVD-<n>](<notion link>)`, or label `no-evidence` "
         "when the PR has no evidence of its own")

    prefix = BRANCH_PREFIX.get(kind)
    stacked = re.fullmatch(r"(?:feature|fix|refactor)/[a-z0-9]+(?:-[a-z0-9]+)*", base) is not None and head == f"{base}-tests"
    named = prefix is not None and re.fullmatch(rf"{prefix}/[a-z0-9]+(?:-[a-z0-9]+)*", head) is not None
    # An epic PR brings the whole epic branch into develop, whatever the title type.
    epic = base == "develop" and re.fullmatch(r"epic/[a-z0-9]+(?:-[a-z0-9]+)*", head) is not None
    rule("branch name", named or epic or (kind == "Test" and stacked),
         f"branch should be `{prefix or '<type>'}/<kebab-case-name>` (got `{head}`)")
    if kind == "Test" and named:
        stacked = re.fullmatch(r"(?:feature|fix|refactor|test)/[a-z0-9]+(?:-[a-z0-9]+)*", base) is not None
    allowed_base = base == "main" if kind == "CI" else (base in ("develop", "main") or base.startswith("epic/") or stacked)
    rule("base branch", allowed_base,
         "CI PRs target `main`" if kind == "CI" else
         f"base must be `develop`, an `epic/<name>`, `main`, or the demand branch when the head is `<base>-tests` (got base `{base}`, head `{head}`)")
    return results


def load_pr(repo: str, number: int) -> dict:
    data = json.loads(gh("pr", "view", str(number), "-R", repo, "--json", "title,body,labels,baseRefName,headRefName"))
    return {
        "title": data["title"], "body": data["body"], "labels": [label["name"] for label in data["labels"]],
        "base": data["baseRefName"], "head": data["headRefName"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", required=True)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--pr", type=int)
    group.add_argument("--draft")
    args = parser.parse_args()

    if args.pr:
        pr = load_pr(args.repo, args.pr)
    else:
        with open(args.draft, encoding="utf-8") as f:
            pr = json.load(f)
    results = check(pr, version_required(args.repo, pr["base"]), args.repo)
    print("\n".join(results))
    return 1 if any(line.startswith("FAIL") for line in results) else 0


if __name__ == "__main__":
    sys.exit(main())
