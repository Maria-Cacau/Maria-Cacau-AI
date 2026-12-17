import base64
import importlib.util
import subprocess
import unittest
from pathlib import Path
from unittest import mock

PATH = Path(__file__).resolve().parent.parent / "plugins/maria-cacau/skills/git-flow/scripts/check_pr.py"
spec = importlib.util.spec_from_file_location("check_pr", PATH)
check_pr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_pr)

BODY = """## Infos

| Tipo | Link |
|---|---|
| Card | [KTK-148](https://app.notion.com/p/abc) |

## Overview

O badge passa a usar o DSDot.

## Ajustes feitos

- Badge usa DSDot

## Evidências

[EVD-16](https://app.notion.com/p/def)
"""


def pr(**overrides):
    base = {"title": "[KTK-148] Feature - Design System: badge usa o DSDot", "body": BODY,
            "labels": ["enhancement", "design-system"], "base": "epic/design-system", "head": "feature/ds-badge-dot"}
    return {**base, **overrides}


def fails(data, needs_version=False):
    return [line.split(":")[0].removeprefix("FAIL ") for line in check_pr.check(data, needs_version) if line.startswith("FAIL")]


class CheckTests(unittest.TestCase):
    def test_a_correct_pr_passes(self):
        self.assertEqual(fails(pr()), [])

    def test_title_without_card_or_type_fails(self):
        self.assertIn("title format", fails(pr(title="Add DSSidebar with grouped nav items")))

    def test_title_without_area(self):
        self.assertEqual(fails(pr(title="[KTK-148] Feature: DSProgressBar")), [])
        self.assertIn("title format", fails(pr(title="[KTK-148] Feature - DSProgressBar")))

    def test_area_that_repeats_the_repo_fails(self):
        named = pr(title="[KTK-148] Feature - Design System: DSProgressBar")
        ds = [line for line in check_pr.check(named, False, "Maria-Cacau/MC-DesignSystem") if line.startswith("FAIL")]
        self.assertEqual([line.split(":")[0] for line in ds], ["FAIL title area"])
        app = [line for line in check_pr.check(named, False, "Maria-Cacau/Maria-Cacau-App") if line.startswith("FAIL")]
        self.assertEqual(app, [])

    def test_unknown_type(self):
        self.assertIn("title type", fails(pr(title="[KTK-1] Feat: x")))

    def test_release_type_follows_the_repo(self):
        self.assertIn("release type", fails(pr(title="[KTK-148][MINOR] Feature - Design System: x")))
        self.assertIn("release type", fails(pr(base="main"), needs_version=True))
        self.assertNotIn("release type", fails(pr(base="main", title="[KTK-148][MINOR] Feature - Design System: x"), needs_version=True))

    def test_release_type_is_ignored_outside_main(self):
        for title in ("[KTK-148] Feature - Design System: x", "[KTK-148][PATCH] Feature - Design System: x"):
            self.assertNotIn("release type", fails(pr(title=title), needs_version=True))
            self.assertNotIn("release type", fails(pr(title=title, base="develop"), needs_version=True))

    def test_no_version_label_replaces_the_release_type(self):
        unversioned = pr(title="[KTK-148] Feature: DSProgressBar", labels=["enhancement", "no-version"], base="main")
        self.assertEqual(fails(unversioned, needs_version=True), [])
        self.assertIn("release type", fails({**unversioned, "labels": ["enhancement"]}, needs_version=True))

    def test_labels_follow_type_and_area(self):
        self.assertEqual(fails(pr(labels=[])), ["type label", "area label"])
        self.assertIn("type label", fails(pr(title="[KTK-1] Fix - Design System: x", head="fix/x")))

    def test_card_must_match_the_title(self):
        self.assertIn("Infos card", fails(pr(title="[KTK-999] Feature - Design System: x")))

    def test_empty_sections_fail(self):
        body = BODY.replace("O badge passa a usar o DSDot.", "<!-- O que muda -->").replace("- Badge usa DSDot", "-")
        self.assertEqual(fails(pr(body=body)), ["Overview", "Ajustes feitos"])

    def test_evidence_link_or_no_evidence_label(self):
        no_link = BODY.replace("[EVD-16](https://app.notion.com/p/def)", "")
        self.assertIn("evidence", fails(pr(body=no_link)))
        self.assertNotIn("evidence", fails(pr(body=no_link, labels=["enhancement", "design-system", "no-evidence"])))
        ci = pr(title="[KTK-143] CI: pre-merge", body=no_link.replace("KTK-148", "KTK-143"),
                labels=["CI-CD", "no-evidence"], base="main", head="ci/pre-merge")
        self.assertEqual(fails(ci), [])

    def test_card_is_optional(self):
        body = BODY.replace("| Card | [KTK-148](https://app.notion.com/p/abc) |", "")
        self.assertNotIn("title format", fails(pr(title="Fix - Design System: ponto do badge", body=body)))
        self.assertNotIn("Infos card", fails(pr(title="Fix - Design System: ponto do badge", body=body)))

    def test_bare_notion_link_counts_as_evidence(self):
        body = BODY.replace("[EVD-16](https://app.notion.com/p/def)", "https://app.notion.com/p/def")
        self.assertEqual(fails(pr(body=body)), [])

    def test_branch_name_and_base(self):
        self.assertIn("branch name", fails(pr(head="feature/DS_Badge")))
        self.assertIn("base branch", fails(pr(base="feature/other")))
        ci = pr(title="[KTK-1] CI: x", body=BODY.replace("KTK-148", "KTK-1"), labels=["CI-CD"], base="develop", head="ci/x")
        self.assertIn("base branch", fails(ci))

    def test_stacked_tests_pr_may_target_the_demand_branch(self):
        stacked = pr(base="feature/ds-badge-dot", head="feature/ds-badge-dot-tests")
        self.assertEqual(fails(stacked), [])
        fix = pr(title="[KTK-1] Fix - Design System: x", body=BODY.replace("KTK-148", "KTK-1"),
                 labels=["bug", "design-system"], base="fix/ds-dot", head="fix/ds-dot-tests")
        self.assertEqual(fails(fix), [])

    def test_stacked_base_needs_head_to_be_base_tests(self):
        self.assertIn("base branch", fails(pr(base="feature/ds-badge-dot", head="feature/ds-other-tests")))
        self.assertIn("base branch", fails(pr(base="feature/ds-badge-dot", head="feature/ds-badge-dot")))
        self.assertIn("base branch", fails(pr(base="docs/ds-badge-dot", head="docs/ds-badge-dot-tests")))

    def test_tests_pr(self):
        tests = pr(title="[KTK-1] Test - App: x", body=BODY.replace("KTK-148", "KTK-1"), base="epic/testes", head="test/products",
                   labels=["tests", "tests:automation", "no-evidence"])
        self.assertEqual(fails(tests), [])
        self.assertEqual(fails({**tests, "labels": ["tests", "no-evidence"]}), ["test label"])
        self.assertIn("type label", fails({**tests, "labels": ["tests:automation", "no-evidence"]}))
        self.assertEqual(fails({**tests, "base": "test/smoke"}), [])
        self.assertEqual(fails({**tests, "base": "feature/stock", "head": "feature/stock-tests"}), [])
        self.assertIn("base branch", fails({**tests, "base": "docs/x"}))

    def test_ci_stacked_still_requires_main(self):
        ci = pr(title="[KTK-1] CI: x", body=BODY.replace("KTK-148", "KTK-1"), labels=["CI-CD"],
                base="ci/x", head="ci/x-tests")
        self.assertIn("base branch", fails(ci))

    def test_sync_prs_only_need_the_sync_label(self):
        sync = pr(title="Sync - main → develop", body="", labels=["gitflow-sync"], base="develop", head="main")
        self.assertEqual(fails(sync), [])
        self.assertEqual(fails({**sync, "labels": []}), ["sync label"])
        self.assertEqual(fails({**sync, "base": "epic/design-system", "head": "develop"}), [])
        self.assertIn("title type", fails({**sync, "base": "main", "head": "develop"}))

    def test_epic_pr_into_develop_is_valid(self):
        epic = pr(base="develop", head="epic/design-system")
        self.assertEqual(fails(epic), [])
        self.assertIn("branch name", fails({**epic, "base": "main"}))
        self.assertIn("branch name", fails({**epic, "head": "epic/Design_System"}))

    def test_release_branches_are_skipped(self):
        self.assertEqual(fails(pr(title="Release: 5.2.0", body="", labels=[], base="main", head="release/5.2.0")), [])


class VersionRequiredTests(unittest.TestCase):
    def required(self, files):
        def gh(command, **_):
            name = command[2].split("/workflows/")[1].split("?")[0]
            found = name in files
            return subprocess.CompletedProcess(command, 0 if found else 1, base64.b64encode(files.get(name, "").encode()).decode(), "")

        with mock.patch.object(check_pr.subprocess, "run", side_effect=gh):
            return check_pr.version_required("o/r", "main")

    def test_reads_pr_yml_first_then_pre_merge(self):
        on, off = "    with:\n      pr-title: true\n", "    with:\n      audit: true\n"
        self.assertTrue(self.required({"pr.yml": on}))
        self.assertTrue(self.required({"pre-merge.yml": on}))
        self.assertFalse(self.required({"pr.yml": off, "pre-merge.yml": on}))
        self.assertFalse(self.required({}))

    def test_actions_repo_validates_the_title_in_pipeline_yml(self):
        pipeline = "      - name: PR title\n        uses: Kings-Platform/KingsActions/actions/pr-title-check@v2\n"
        self.assertTrue(self.required({"pr.yml": "    with:\n      audit: true\n", "pipeline.yml": pipeline}))
        self.assertTrue(self.required({"pipeline.yml": pipeline}))
        self.assertFalse(self.required({"pipeline.yml": "      - uses: actions/checkout@v7\n"}))


if __name__ == "__main__":
    unittest.main()
