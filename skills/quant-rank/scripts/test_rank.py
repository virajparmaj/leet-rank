"""Offline behavior tests. Use unittest discovery from the repository root."""

import inspect
import json
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

import examples_checked
from rank import REF, bind, evaluate, lines, load_rows, prep, run, setup
from validate import audit


class PilotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = setup()
        cls.data = load_rows(REF / "sample.jsonl")
        cls.reviews = load_rows(REF / "reviews.jsonl")
        cls.judgments = load_rows(REF / "preparation.jsonl")
        cls.rows = {
            i: evaluate(cls.data[i], cls.reviews[i], cls.cfg, j) for i, j in cls.judgments.items()
        }

    def test_reproduction(self):
        audit()
        self.assertTrue(
            all(0 <= v <= 100 for row in self.rows.values() for v in row["scores"].values())
        )
        for r in self.cfg["taxonomy"].values():
            self.assertFalse(set(r["refs"].split()) - {"-"} - self.cfg["sources"].keys())
        urls = [r["url"] for r in self.cfg["sources"].values()]
        self.assertEqual(len(urls), len(set(urls)))
        self.assertTrue(all(u.startswith("https://") for u in urls))

    def test_statement_provenance(self):
        sibling = REF.parents[1] / "fintech-rank/sample"
        notes = load_rows(sibling / "assessments.jsonl")
        meta = load_rows(sibling / "metadata.jsonl")
        for i, r in self.rows.items():
            if "statement" in self.data[i]:
                continue
            s = r["judgment"]["support"]
            self.assertEqual(self.data[i], meta[i])
            self.assertGreaterEqual(notes[i]["level"], 2)
            self.assertEqual(s["statement"], notes[i]["operation"])
            self.assertEqual(s["constraints"], notes[i]["constraint"])
            self.assertEqual(s["statement_ref"], notes[i]["statement_source"])
            self.assertEqual(r["confidence"]["method"], "derived")

    def test_implementations(self):
        examples_checked.verify()
        for key, impl in [
            ("53", examples_checked.maximum_subarray),
            ("239", examples_checked.maxima),
            ("528", examples_checked.Weighted),
        ]:
            self.assertEqual(self.data[key]["implementation"], inspect.getsource(impl))

    def test_metadata_and_reports_do_not_inflate(self):
        record, card = self.data["528"], self.reviews["528"]
        full = self.rows["528"]
        thin = dict(record, title="Stock puzzle", acceptance_rate=0.1, difficulty="Hard")
        for k in ("implementation", "solution_verification"):
            thin.pop(k)
        alternate = dict(card, input_hash=bind(thin, self.cfg), evidence=[], ratings=[0] * 7)
        j = dict(self.judgments["528"], review_hash=prep.review_hash(alternate))
        low = evaluate(thin, alternate, self.cfg, j)
        self.assertEqual(full["scores"], low["scores"])
        self.assertEqual(full["confidence"]["method"], "checked")
        self.assertEqual(low["confidence"]["method"], "derived")
        self.assertEqual(full["confidence"]["interview"], "C")
        self.assertEqual(low["confidence"]["interview"], "F")
        del thin["statement"]
        alternate["input_hash"] = bind(thin, self.cfg)
        j["review_hash"] = prep.review_hash(alternate)
        with self.assertRaisesRegex(ValueError, "Statement required"):
            evaluate(thin, alternate, self.cfg, j)

    def test_claims_and_missing_values(self):
        card, j = self.reviews["1"], self.judgments["1"]
        for invalid in [
            {"category": "A", "ref": "cit", "scope": "title alone"},
            {"category": "C", "ref": "ad", "scope": "only a job"},
        ]:
            with self.assertRaises(ValueError):
                evaluate(self.data["1"], dict(card, evidence=[invalid]), self.cfg, j)
        for bad in (dict(j, learning=None), dict(j, direct={"quant": 4}), dict(j, foundations=5)):
            with self.assertRaises(ValueError):
                evaluate(self.data["1"], card, self.cfg, bad)

    def test_coverage_and_order(self):
        pool = list(self.rows.values())
        a = prep.allocate(pool, self.cfg)
        self.assertEqual(a, prep.allocate(reversed(pool), self.cfg))
        self.assertFalse(a["coverage"]["10"]["unmet"])
        self.assertEqual(a["coverage"]["100"]["shortfall"], 26)
        tied = [dict(pool[0], id=i) for i in ["21", "3"]]
        self.assertEqual(prep.ordered(tied)[0]["id"], "3")
        for view in ("portfolio", "quant", "investment"):
            self.assertFalse(prep.allocate(pool, self.cfg, view)["coverage"]["10"]["unmet"])
        self.assertGreater(
            self.rows["303"]["scores"]["portfolio"], self.rows["303"]["scores"]["investment"]
        )
        self.assertGreater(
            self.rows["184"]["scores"]["investment"], self.rows["184"]["scores"]["quant"]
        )
        self.assertGreater(self.rows["121"]["scores"]["overall"], self.rows["188"]["scores"]["overall"])

    def test_queue_and_cache(self):
        with TemporaryDirectory() as d:
            out = Path(d)
            data, cards = out / "data.jsonl", out / "cards.jsonl"
            data.write_text(lines(self.data.values()))
            cards.write_text(lines(self.reviews.values()))
            self.assertEqual(run(data, None, out, self.cfg, batch=1)["reviewed"], 0)
            self.assertEqual(len(load_rows(out / "next.jsonl")), 1)
            self.assertEqual(run(data, cards, out, self.cfg)["cache_hits"], 0)
            self.assertEqual(run(data, cards, out, self.cfg)["cache_hits"], len(self.rows))
            orig = (out / "rankings.json").read_text()
            self.assertEqual(
                run(data, cards, out, self.cfg, "portfolio")["practice_sizes"], [10, 25, 50]
            )
            self.assertEqual((out / "rankings.json").read_text(), orig)
            self.assertEqual(json.loads((out / "practice.json").read_text())["view"], "portfolio")
            alt = deepcopy(self.cfg)
            alt["weights"] = {"direct": 0, "foundations": 100, "learning": 0}
            self.assertEqual(run(data, cards, out, alt)["cache_hits"], 0)
            self.assertNotEqual((out / "rankings.json").read_text(), orig)
            alt["version"] = "next"
            self.assertEqual(run(data, cards, out, alt)["pending"], len(self.data))
            data.write_text(lines([dict(self.data["1"], examples=[1])]))
            self.assertEqual(run(data, cards, out, self.cfg)["pending"], 1)
            data.write_text(lines([self.data["1"]] * 2))
            with self.assertRaises(ValueError):
                load_rows(data)
