#!/usr/bin/env python3
"""Negative+positive tests for validate_cards.run(). Run: python3 -m unittest discover -s tests"""
import copy
import csv
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import validate_cards as v  # noqa: E402

HERE = os.path.dirname(__file__)
EX = os.path.join(HERE, "..", "examples", "marmeladenvampire-05")


def load():
    return json.load(open(os.path.join(EX, "cards.json"), encoding="utf-8"))


class ValidatorTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.cfg = os.path.join(self.tmp, "config.md")
        open(self.cfg, "w", encoding="utf-8").write(
            "notetype: DeckMasterPro\nfields: Front,Back\ncards_per_episode: 10\n")
        self.src = os.path.join(EX, "folge.txt")

    def write(self, payload, csv_items=None):
        cards = os.path.join(self.tmp, "cards.json")
        csvp = os.path.join(self.tmp, "cards.csv")
        with open(cards, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False)
        with open(csvp, "w", encoding="utf-8") as f:
            f.write("#separator:Comma\n#notetype:DeckMasterPro\n#columns:Front,Back\n")
            w = csv.writer(f, quoting=csv.QUOTE_ALL, lineterminator="\n")
            for it in (csv_items if csv_items is not None else payload["items"]):
                w.writerow([it["front"], it["back"]])
        return v.run(cards, csvp, self.src, self.cfg)

    def test_example_passes(self):
        res = self.write(load())
        self.assertTrue(res["pass"], res["errors"])

    def test_noun_without_article_fails(self):
        p = load()
        p["items"][0]["lemma"] = "Knoblauchwürstchen, -"
        res = self.write(p)
        self.assertIn("缺冠词", " ".join(res["errors"]))

    def test_ascii_umlaut_fails(self):
        p = load()
        p["items"][0]["lemma"] = "das Knoblauchwuerstchen"
        res = self.write(p)
        self.assertIn("原生键盘", " ".join(res["errors"]))

    def test_sentence_not_in_source_fails(self):
        p = load()
        p["items"][1]["sentence"] = "Dieser Satz steht nicht in der Folge."
        res = self.write(p)
        self.assertIn("找不到", " ".join(res["errors"]))

    def test_bare_ipa_fails(self):
        p = load()
        p["items"][2]["ipa"] = "zɪç vʊndɐn"
        res = self.write(p)
        self.assertIn("IPA", " ".join(res["errors"]))

    def test_duplicate_lemma_fails(self):
        p = load()
        p["items"][3]["lemma"] = p["items"][2]["lemma"]
        res = self.write(p)
        self.assertIn("重复", " ".join(res["errors"]))

    def test_front_without_blank_or_question_fails(self):
        p = load()
        p["items"][4]["front"] = "Erdgeschoss"
        res = self.write(p)
        self.assertIn("最小题干", " ".join(res["errors"]))

    def test_too_few_items_fails(self):
        p = load()
        p["items"] = p["items"][:3]
        res = self.write(p)
        self.assertIn("词条数", " ".join(res["errors"]))

    def test_csv_mismatch_fails(self):
        p = load()
        original = load()
        p["items"][0]["back"] = "die · 改了但不一致"
        res = self.write(p, csv_items=original["items"])
        self.assertIn("不一致", " ".join(res["errors"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
