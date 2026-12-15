import contextlib
import importlib.util
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

PATH = Path(__file__).resolve().parent.parent / "plugins/maria-cacau/skills/feature-map/scripts/mc_notion.py"
spec = importlib.util.spec_from_file_location("mc_notion", PATH)
mc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mc)

SCENARIO = {"title": "T", "type": "Automation", "given": ["que a"], "when": ["b"], "then": ["c", "d"]}


def words(block):
    return "".join(t["text"]["content"] for t in block[block["type"]]["rich_text"])


class Validation(unittest.TestCase):
    def setUp(self):
        self.base = Path(tempfile.mkdtemp())

    def test_scenario_steps_must_be_lists(self):
        data = {"feature": {"name": "F", "pain": "P"}, "scenarios": [{**SCENARIO, "when": "b"}]}
        self.assertEqual(mc.validate(data, self.base), ["scenario 1: 'when' must be a list"])


    def test_image_extension_is_checked_up_front(self):
        (self.base / "shot.jpg").write_bytes(b"x")
        data = {"feature": {"name": "F", "pain": "P", "flow": "shot.jpg"}}
        self.assertEqual(mc.validate(data, self.base), ["image type not supported (use PNG or GIF): shot.jpg"])


class Retries(unittest.TestCase):
    def call(self, answers, *args):
        """Runs ntn() against fake CLI answers; returns the result or the error, and how many calls were made."""
        replies = [subprocess.CompletedProcess([], 0, json.dumps(a), "") for a in answers]
        with mock.patch.object(mc.subprocess, "run", side_effect=replies) as run, mock.patch.object(mc.time, "sleep"):
            try:
                outcome = mc.ntn(*args)
            except mc.NotionError as error:
                outcome = error
        return outcome, run.call_count

    bad_gateway = {"object": "error", "status": 502, "message": "bad gateway"}

    def test_a_creating_post_is_never_repeated_after_a_5xx(self):
        outcome, calls = self.call([self.bad_gateway, {"id": "p"}], "/v1/pages", {"properties": {}})
        self.assertEqual(calls, 1)
        self.assertIn("may have been created", str(outcome))

    def test_a_creating_post_is_repeated_after_a_429(self):
        outcome, calls = self.call([{"object": "error", "status": 429, "message": "slow"}, {"id": "p"}], "/v1/pages", {"properties": {}})
        self.assertEqual((outcome, calls), ({"id": "p"}, 2))

    def test_reads_and_patches_are_repeated_after_a_5xx(self):
        self.assertEqual(self.call([self.bad_gateway, {"id": "p"}], "/v1/pages/p")[1], 2)
        self.assertEqual(self.call([self.bad_gateway, {"id": "p"}], "/v1/pages/p", {"properties": {}}, "PATCH")[1], 2)
        self.assertEqual(self.call([self.bad_gateway, {"results": []}], "/v1/data_sources/x/query", {"page_size": 1})[1], 2)


class Blocks(unittest.TestCase):
    def test_second_result_starts_with_e(self):
        lines = [words(b) for b in mc.scenario_blocks(SCENARIO, None) if b["type"] == "paragraph"]
        self.assertEqual(lines[:4], ["Dado que a", "Quando b", "Então c", "E d"])

    def test_rules_are_numbered(self):
        blocks = mc.feature_blocks({"pain": "P", "rules": ["a", "b"]}, Path("."))
        rows = next(b for b in blocks if b["type"] == "table")["table"]["children"]
        self.assertEqual([r["table_row"]["cells"][0][0]["text"]["content"] for r in rows], ["Nº", "R1", "R2"])

    def test_gallery_keeps_two_columns(self):
        rows = mc.gallery(Path("."), [{"image": "a"}, {"image": "b"}, {"image": "c"}])
        self.assertEqual([len(r["column_list"]["children"]) for r in rows], [2, 2])

    def test_same_picture_gives_the_same_digest(self):
        base = Path(tempfile.mkdtemp())
        for name in ("a.png", "b.png"):
            (base / name).write_bytes(b"same")
        one, two = ([mc.toggle("t", [mc.picture(base / n)])] for n in ("a.png", "b.png"))
        self.assertEqual(mc.digest(one, {}), mc.digest(two, {}))


class Ownership(unittest.TestCase):
    @staticmethod
    def block(number, kind, content):
        return {"id": number, "type": kind, kind: {"rich_text": [{"plain_text": content}]}}

    def test_only_owned_sections_are_replaced(self):
        page = [self.block(1, "callout", "A dor: x"), self.block(2, "heading_2", "Regras"), self.block(3, "paragraph", "r"),
                self.block(4, "heading_2", "Minhas anotações"), self.block(5, "paragraph", "n")]
        self.assertEqual(mc.owned_ids(page), [1, 2, 3])

    def test_callout_written_by_the_user_stays(self):
        self.assertEqual(mc.owned_ids([self.block(1, "callout", "Atenção")]), [])


class Commands(unittest.TestCase):
    def push(self, scenario):
        """Pushes one scenario of feature F; Notion already has the same title in feature G."""
        def page(number, owner):
            return {"id": f"s{number}", "url": "", "properties": {
                "ID": {"unique_id": {"prefix": "MCBDD", "number": number}}, "Cenário": {"title": [{"plain_text": "T"}]},
                "Feature": {"relation": [{"id": owner}]}}}
        feature = {"id": "F", "url": "", "properties": {"ID": {"unique_id": {"prefix": "MCFEAT", "number": 1}},
                                                         "Feature": {"title": [{"plain_text": "F"}]}}}
        path = Path(tempfile.mkdtemp()) / "feature.json"
        path.write_text(json.dumps({"feature": {"name": "F", "pain": "P"}, "scenarios": [scenario]}))
        created = []

        def ntn(url, body=None, method=None):
            if url == "/v1/pages":
                created.append(body)
                return page(2, "F")
            return {"results": []}
        with mock.patch.object(mc, "rows", side_effect=lambda source, where=None: [feature] if source == mc.FEATURES else [page(1, "G")]), \
                mock.patch.object(mc, "ntn", side_effect=ntn):
            return mc.main(["push", str(path)]), created, json.loads(path.read_text())

    def test_same_title_in_another_feature_is_a_new_scenario(self):
        code, created, saved = self.push(SCENARIO)
        self.assertEqual((code, len(created), saved["scenarios"][0]["id"]), (0, 1, "MCBDD-2"))

    def test_id_of_another_feature_is_refused(self):
        self.assertEqual(self.push({**SCENARIO, "id": "MCBDD-1"})[:2], (1, []))

    def test_an_unexpected_error_still_ends_with_status_error(self):
        err = io.StringIO()
        with mock.patch.object(mc, "push", side_effect=KeyError(".jpg")), contextlib.redirect_stderr(err):
            code = mc.main(["push", "feature.json"])
        self.assertEqual(code, 1)
        self.assertTrue(err.getvalue().startswith("STATUS: ERROR"))


if __name__ == "__main__":
    unittest.main()
