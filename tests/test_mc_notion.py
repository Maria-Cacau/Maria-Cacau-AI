import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

PATH = Path(__file__).resolve().parent.parent / "plugins/maria-cacau/skills/feature-map/scripts/mc_notion.py"
spec = importlib.util.spec_from_file_location("mc_notion", PATH)
mc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mc)

CARD = {"title": "T", "type": "Task", "summary": "S", "why": "W", "done": "D", "sections": [{"heading": "H", "text": ["x"]}]}
SCENARIO = {"title": "T", "type": "Automation", "given": ["que a"], "when": ["b"], "then": ["c", "d"]}


def words(block):
    return "".join(t["text"]["content"] for t in block[block["type"]]["rich_text"])


class Validation(unittest.TestCase):
    def setUp(self):
        self.base = Path(tempfile.mkdtemp())

    def test_complete_card_is_valid(self):
        self.assertEqual(mc.validate_card(CARD, self.base), [])

    def test_card_without_done_is_refused(self):
        self.assertIn("card: missing 'done'", mc.validate_card({**CARD, "done": ""}, self.base))

    def test_gallery_outside_a_toggle_is_refused(self):
        card = {**CARD, "sections": [{"heading": "H", "gallery": [{"image": "a.png"}]}]}
        self.assertTrue(any("inside a toggle" in e for e in mc.validate_card(card, self.base)))

    def test_missing_picture_is_found_at_any_depth(self):
        card = {**CARD, "sections": [{"heading": "H", "toggles": [{"title": "x", "gallery": [{"image": "a.png"}]}]}]}
        self.assertIn("image not found: a.png", mc.validate_card(card, self.base))

    def test_question_needs_options_and_owner(self):
        errors = mc.validate_card({**CARD, "questions": [{"question": "?"}]}, self.base)
        self.assertEqual(len(errors), 2)

    def test_scenario_steps_must_be_lists(self):
        data = {"feature": {"name": "F", "pain": "P"}, "scenarios": [{**SCENARIO, "when": "b"}]}
        self.assertEqual(mc.validate(data, self.base), ["scenario 1: 'when' must be a list"])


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

    def test_check_never_calls_notion(self):
        path = Path(tempfile.mkdtemp()) / "card.json"
        path.write_text(json.dumps(CARD))
        with mock.patch.object(mc, "ntn", side_effect=AssertionError):
            self.assertEqual(mc.main(["card", str(path), "--check"]), 0)

    def card(self, board):
        """Runs `card` against a stand-in for board.py; returns the exit code, the item it got and the append calls."""
        folder = Path(tempfile.mkdtemp())
        (folder / "card.json").write_text(json.dumps(CARD))
        (folder / "board.py").write_text(f"import shutil, sys\nshutil.copy(sys.argv[2], {str(folder / 'item.json')!r})\n{board}")
        with mock.patch.dict(mc.os.environ, {"KINGS_BOARD_SCRIPT": str(folder / "board.py")}), \
                mock.patch.object(mc, "ntn", side_effect=AssertionError), mock.patch.object(mc, "append") as append:
            code = mc.main(["card", str(folder / "card.json")])
        return code, json.loads((folder / "item.json").read_text()), append.call_args_list

    def test_card_is_created_by_the_board_script(self):
        page = "0123456789abcdef0123456789abcdef"
        code, item, appended = self.card(f"print('+  KTK-9 | T | https://n/T-{page}')\nprint('STATUS: OK')")
        self.assertEqual((code, item), (0, {"title": "T", "type": "Task", "summary": "S", "project": mc.PROJECT}))
        self.assertEqual([call.args[0] for call in appended], [page])

    def test_card_refused_by_the_board_script_gets_no_body(self):
        code, _, appended = self.card("print('!  already exists')\nsys.exit(1)")
        self.assertEqual((code, appended), (1, []))

    def test_missing_board_plugin_is_explained(self):
        with mock.patch.dict(mc.os.environ, {"KINGS_BOARD_SCRIPT": ""}), \
                mock.patch.object(mc.subprocess, "run", return_value=mock.Mock(stdout="[]")), \
                self.assertRaisesRegex(mc.NotionError, "kings-workspace"):
            mc.board_script()

    def test_unknown_status_is_refused(self):
        with mock.patch.object(mc, "ntn", side_effect=AssertionError):
            self.assertEqual(mc.main(["card-status", "KTK-1", "Feito"]), 1)

    def test_delivered_status_is_accepted(self):
        page = {"id": "p", "properties": {"Projeto": {"relation": [{"id": mc.PROJECT}]},
                                          "ID": {"unique_id": {"prefix": "KTK", "number": 1}},
                                          "Nome": {"title": [{"plain_text": "T"}]}}}
        with mock.patch.object(mc, "rows", return_value=[page]), mock.patch.object(mc, "ntn") as ntn:
            self.assertEqual(mc.main(["card-status", "KTK-1", "Entregue"]), 0)
        self.assertEqual(ntn.call_args.args[1], {"properties": {"Status": {"status": {"name": "Entregue"}}}})

    def test_card_of_another_project_is_refused(self):
        page = {"id": "p", "properties": {"Projeto": {"relation": [{"id": "other"}]}}}
        with mock.patch.object(mc, "rows", return_value=[page]), mock.patch.object(mc, "ntn", side_effect=AssertionError):
            self.assertEqual(mc.main(["card-status", "KTK-1", "Concluída"]), 1)


if __name__ == "__main__":
    unittest.main()
