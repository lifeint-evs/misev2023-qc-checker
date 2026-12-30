"""Unit tests for misev2023-qc-checker."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from misev2023_qc.checker import evaluate_report, format_markdown


class Misev2023CheckerTest(unittest.TestCase):
    def test_plant_ev_no_mammalian_marker_penalty(self):
        data = json.loads((ROOT / "examples/sample_plant_ev.json").read_text(encoding="utf-8"))
        res = evaluate_report(data)
        self.assertEqual(res["score"], 100)
        self.assertEqual(res["grade"], "A")
        self.assertEqual(len(res["gaps"]), 0)
        md_zh = format_markdown(res, lang="zh")
        self.assertIn("免硬测动物 CD9/CD63/CD81", md_zh)

    def test_tissue_ev_full_pass(self):
        data = json.loads((ROOT / "examples/sample_tissue_ev.json").read_text(encoding="utf-8"))
        res = evaluate_report(data)
        self.assertEqual(res["score"], 100)
        self.assertEqual(res["grade"], "A")

    def test_incomplete_cell_ev_reports_gaps_and_quote_links(self):
        data = json.loads((ROOT / "examples/sample_incomplete_cell_ev.json").read_text(encoding="utf-8"))
        res = evaluate_report(data)
        self.assertLess(res["score"], 75)
        gap_keys = {g["key"] for g in res["gaps"]}
        self.assertTrue({"morphology", "cat1_cat2_positive", "cat3_negative_control", "purity_orthogonal"}.issubset(gap_keys))
        self.assertGreater(res["estimated_remediation_cny"], 0)
        md_zh = format_markdown(res, lang="zh")
        md_en = format_markdown(res, lang="en")
        self.assertIn("https://www.lifeint.cn/quote/", md_zh)
        self.assertIn("200 元/样", md_zh)
        self.assertIn("https://www.lifeint.cn/list_115.htm?locale=en-US", md_en)

    def test_organoid_and_mitoev_addendum(self):
        res = evaluate_report({
            "sample_id": "MITO-01",
            "source_type": "mitoev",
            "starting_volume_or_mass": "1 mL",
            "pre_analytical_notes": "Cleared",
            "isolation_method": "EXODUS",
            "sizing_quantification": ["NanoFCM"],
            "morphology": ["TEM"],
            "positive_markers": ["CD63", "TSG101"],
            "negative_markers": ["GM130"],
            "source_specific_checks": {"low_input_recovery_note": False},
        })
        gap_keys = {g["key"] for g in res["gaps"]}
        self.assertIn("micro_ev_addendum", gap_keys)
        mito_gap = next(g for g in res["gaps"] if g["key"] == "micro_ev_addendum")
        self.assertEqual(mito_gap["estimated_cny"], 600)

    def test_cli_json_and_md_output(self):
        env = dict(os.environ)
        env["PYTHONPATH"] = str(ROOT / "src")
        proc_md = subprocess.run(
            [sys.executable, "-m", "misev2023_qc.cli", str(ROOT / "examples/sample_incomplete_cell_ev.json"), "--lang", "zh"],
            env=env, capture_output=True, text=True, check=True,
        )
        self.assertIn("MISEV2023 质控合规自查报告", proc_md.stdout)
        proc_json = subprocess.run(
            [sys.executable, "-m", "misev2023_qc.cli", str(ROOT / "examples/sample_plant_ev.json"), "--format", "json"],
            env=env, capture_output=True, text=True, check=True,
        )
        parsed = json.loads(proc_json.stdout)
        self.assertEqual(parsed["score"], 100)


if __name__ == "__main__":
    unittest.main()
