"""Black-box acceptance and negative-gate tests for scripts/validate.py."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Callable
from unittest import mock

from scripts.schema import load_kb_tracks, save_json
from scripts.validate import _compare_resolved_metadata, _verify_network_and_xml, validate_all
from tests import DATA_DIR, REPO_ROOT, build_fixture_kb, make_exemplar


def _run_with_mutation(
    mutator: Callable[[dict, dict], None],
    *,
    populated_count: int = 24,
) -> dict:
    with tempfile.TemporaryDirectory(prefix="cmkb_val_") as tmpdir:
        tmp = Path(tmpdir)
        main_data, side_data = build_fixture_kb(tmp, populated_count=populated_count)
        mutator(main_data, side_data)
        save_json(tmp / "main_track.json", main_data)
        save_json(tmp / "side_track.json", side_data)
        return validate_all(tmp, check_network=False)


class TestValidateNegativeGates(unittest.TestCase):
    def test_baseline_fixture_passes_zero_errors(self) -> None:
        with tempfile.TemporaryDirectory(prefix="cmkb_val_ok_") as tmpdir:
            tmp = Path(tmpdir)
            build_fixture_kb(tmp)
            res = validate_all(tmp, check_network=False)
            self.assertTrue(res["valid"], msg=f"Unexpected errors: {res['errors']}")
            self.assertEqual(res["error_count"], 0)
            self.assertEqual(res["summary"]["main"]["total_cards"], 54)
            self.assertEqual(res["summary"]["side"]["total_cards"], 16)

    def test_visual_width_limit_violations_rejected(self) -> None:
        cases = [
            ("tag_name_over_12_cjk", lambda m, s: m["cards"][0].__setitem__("tag_name", "一二三四五六七八九十甲乙丙"), "tag_name"),
            ("tag_name_over_12_ascii", lambda m, s: m["cards"][0].__setitem__("tag_name", "A" * 25), "tag_name"),
            ("one_line_def_over_45", lambda m, s: m["cards"][0].__setitem__("one_line_def", "字" * 46), "one_line_def"),
            ("mini_scenario_over_240", lambda m, s: m["cards"][0].__setitem__("mini_scenario", "字" * 241), "mini_scenario"),
            ("when_to_use_over_28", lambda m, s: m["cards"][0].__setitem__("when_to_use", ["字" * 29]), "when_to_use"),
            ("failure_red_lines_over_32", lambda m, s: m["cards"][0].__setitem__("failure_red_lines", ["字" * 33]), "failure_red_lines"),
            (
                "exemplar_highlight_over_45",
                lambda m, s: m["cards"][0]["exemplars"][0].__setitem__("highlight", "字" * 46),
                "highlight",
            ),
        ]
        for label, mutator, expected_field in cases:
            with self.subTest(case=label):
                res = _run_with_mutation(mutator)
                self.assertFalse(res["valid"], msg=f"{label} should fail validation")
                self.assertTrue(
                    any(expected_field in err and "visual width" in err for err in res["errors"]),
                    msg=f"Expected visual width error on {expected_field}, got: {res['errors']}",
                )

    def test_visual_width_exact_boundary_passes(self) -> None:
        def _mut(m: dict, _s: dict) -> None:
            c = m["cards"][0]
            c["tag_name"] = "甲" * 12  # exactly 12.0 visual units
            c["one_line_def"] = "乙" * 45  # exactly 45.0 visual units
            c["mini_scenario"] = "己" * 240  # exactly 240.0 visual units
            c["when_to_use"] = ["丙" * 28]
            c["failure_red_lines"] = ["丁" * 32]
            c["exemplars"][0]["highlight"] = "戊" * 45

        res = _run_with_mutation(_mut)
        self.assertTrue(res["valid"], msg=f"Exact boundary failed: {res['errors']}")

    def test_multiline_and_empty_card_front_fields_rejected(self) -> None:
        cases = [
            ("tag_name_newline", lambda m, s: m["cards"][0].__setitem__("tag_name", "方法\n换行"), "tag_name"),
            ("one_line_def_newline", lambda m, s: m["cards"][0].__setitem__("one_line_def", "第一行\r\n第二行"), "one_line_def"),
            ("mini_scenario_newline", lambda m, s: m["cards"][0].__setitem__("mini_scenario", "情景一\n情景二"), "mini_scenario"),
            ("when_to_use_newline", lambda m, s: m["cards"][0].__setitem__("when_to_use", ["条目一\n条目二"]), "when_to_use"),
            ("failure_red_lines_newline", lambda m, s: m["cards"][0].__setitem__("failure_red_lines", ["红线\n折行"]), "failure_red_lines"),
            ("highlight_newline", lambda m, s: m["cards"][0]["exemplars"][0].__setitem__("highlight", "摘要\n折行"), "highlight"),
            ("tag_name_empty", lambda m, s: m["cards"][0].__setitem__("tag_name", "   "), "tag_name"),
            ("one_line_def_empty", lambda m, s: m["cards"][0].__setitem__("one_line_def", ""), "one_line_def"),
            ("mini_scenario_empty", lambda m, s: m["cards"][0].__setitem__("mini_scenario", "   "), "mini_scenario"),
            ("when_to_use_empty_item", lambda m, s: m["cards"][0].__setitem__("when_to_use", [""]), "when_to_use"),
            ("failure_red_lines_empty_item", lambda m, s: m["cards"][0].__setitem__("failure_red_lines", ["  "]), "failure_red_lines"),
        ]
        for label, mutator, expected_field in cases:
            with self.subTest(case=label):
                res = _run_with_mutation(mutator)
                self.assertFalse(res["valid"], msg=f"{label} should fail")
                self.assertTrue(
                    any(expected_field in err for err in res["errors"]),
                    msg=f"Expected error referencing {expected_field}, got: {res['errors']}",
                )

    def test_banned_cliches_rejected_in_kb_fields_but_allowed_in_external_paper_meta(self) -> None:
        banned_samples = ["依托", "标杆", "彻底杜绝", "全面赋能", "卓越", "全量", "深刻", "生态闭环", "一站式"]
        for phrase in banned_samples:
            with self.subTest(phrase=phrase):
                res = _run_with_mutation(
                    lambda m, s, p=phrase: m["cards"][0].__setitem__("one_line_def", f"该方法{p}完成临床预测评估")
                )
                self.assertFalse(res["valid"])
                self.assertTrue(
                    any("banned phrase" in err and phrase in err for err in res["errors"]),
                    msg=f"Expected banned phrase {phrase!r} error, got: {res['errors']}",
                )

        # Legitimate statistical terms ("精准医学", "降维") and external paper title/journal must NOT fail
        def _legit_mut(m: dict, s: dict) -> None:
            m["cards"][0]["one_line_def"] = "用于精准医学队列高维特征降维与风险预测"
            m["cards"][0]["exemplars"][0]["title"] = "依托全量队列的卓越标杆临床方法研究"
            m["cards"][0]["exemplars"][0]["journal"] = "卓越医学标杆期刊"

        res_ok = _run_with_mutation(_legit_mut)
        self.assertTrue(res_ok["valid"], msg=f"False positive on legit terms/external title: {res_ok['errors']}")

    def test_tmle_mistranslation_rejected_and_canonical_required(self) -> None:
        # Mistranslation in KB field
        res_kb = _run_with_mutation(
            lambda m, s: m["cards"][0].__setitem__("one_line_def", "采用目标微调最小二乘进行因果估计")
        )
        self.assertFalse(res_kb["valid"])
        self.assertTrue(any("目标微调最小二乘" in err for err in res_kb["errors"]))

        # Mistranslation even in exemplar title must fail (TMLE_BANNED_TERMS scans all fields)
        res_title = _run_with_mutation(
            lambda m, s: m["cards"][0]["exemplars"][0].__setitem__("title", "基于目标微调最小二乘的临床研究")
        )
        self.assertFalse(res_title["valid"])
        self.assertTrue(any("目标微调最小二乘" in err for err in res_title["errors"]))

        # M3-04 missing canonical translation "目标最大似然估计" must fail
        def _strip_tmle_zh(m: dict, _s: dict) -> None:
            for c in m["cards"]:
                if c["id"] == "M3-04":
                    c["name_zh"] = "TMLE 估计方法"
                    c["one_line_def"] = "结合机器学习与靶向更新的双重稳健估计方法"

        res_missing_zh = _run_with_mutation(_strip_tmle_zh)
        self.assertFalse(res_missing_zh["valid"])
        self.assertTrue(any("目标最大似然估计" in err for err in res_missing_zh["errors"]))

    def test_pollution_patterns_rejected(self) -> None:
        patterns = [
            "未采用限制性平均生存时间差（RMST-D）",
            "未采用四路分解法（4-Way Decomposition）",
            "前置准备",
            "清洗入组",
            "统计建模",
        ]
        for pat in patterns:
            with self.subTest(pattern=pat):
                res = _run_with_mutation(
                    lambda m, s, p=pat: m["cards"][0].__setitem__("one_line_def", f"阶段标记为{p}的统计模型")
                )
                self.assertFalse(res["valid"])
                self.assertTrue(
                    any("pollution pattern" in err for err in res["errors"]),
                    msg=f"Expected pollution pattern error for {pat!r}, got: {res['errors']}",
                )

    def test_duplicates_aliases_and_bare_msm_rejected(self) -> None:
        # Duplicate card ID
        def _dup_id(m: dict, _s: dict) -> None:
            m["cards"][1]["id"] = m["cards"][0]["id"]

        res_id = _run_with_mutation(_dup_id)
        self.assertFalse(res_id["valid"])
        self.assertTrue(any("duplicate card ID" in err for err in res_id["errors"]))

        # Overlapping alias across two cards
        def _overlap_alias(m: dict, _s: dict) -> None:
            m["cards"][1]["aliases"].append("  method   m1-01 ")

        res_alias = _run_with_mutation(_overlap_alias)
        self.assertFalse(res_alias["valid"])
        self.assertTrue(any("collides with" in err for err in res_alias["errors"]))

        # Bare "MSM" on M4-03 or M5-04
        for target_id in ("M4-03", "M5-04"):
            with self.subTest(target_id=target_id):
                def _bare_msm(m: dict, _s: dict, tid: str = target_id) -> None:
                    for c in m["cards"]:
                        if c["id"] == tid:
                            c["aliases"].append("MSM")

                res_msm = _run_with_mutation(_bare_msm)
                self.assertFalse(res_msm["valid"])
                self.assertTrue(
                    any("bare 'MSM' is forbidden" in err for err in res_msm["errors"]),
                    msg=f"Expected bare MSM rejection for {target_id}, got: {res_msm['errors']}",
                )

    def test_side_track_pitfall_stage_mismatch_rejected(self) -> None:
        res = _run_with_mutation(
            lambda m, s: s["cards"][0].__setitem__("pitfall_stage", "数据库偏倚")
        )
        self.assertFalse(res["valid"])
        self.assertTrue(
            any("pitfall_stage" in err for err in res["errors"]),
            msg=f"Expected pitfall_stage mismatch error, got: {res['errors']}",
        )

    def test_status_exemplar_code_and_checklist_gates(self) -> None:
        # 待补范例 with non-empty exemplars
        def _pending_with_ex(m: dict, _s: dict) -> None:
            pending = next(c for c in m["cards"] if c["status"] == "待补范例")
            pending["exemplars"] = [make_exemplar(777)]

        res1 = _run_with_mutation(_pending_with_ex)
        self.assertFalse(res1["valid"])
        self.assertTrue(any("must have empty exemplars" in err for err in res1["errors"]))

        # populated with < 2 exemplars
        res2 = _run_with_mutation(lambda m, s: m["cards"][0].__setitem__("exemplars", [make_exemplar(1)]))
        self.assertFalse(res2["valid"])
        self.assertTrue(any("requires 2..5 exemplars" in err for err in res2["errors"]))

        # populated with > 5 exemplars
        res3 = _run_with_mutation(
            lambda m, s: m["cards"][0].__setitem__(
                "exemplars",
                [make_exemplar(i, doi=f"10.1000/test.{i}", pmid=f"35000{i}") for i in range(6)],
            )
        )
        self.assertFalse(res3["valid"])
        self.assertTrue(any("requires 2..5 exemplars" in err for err in res3["errors"]))

        # populated missing R code skeleton
        res4 = _run_with_mutation(lambda m, s: m["cards"][0]["code_skeleton"].__setitem__("r", ""))
        self.assertFalse(res4["valid"])
        self.assertTrue(any("code_skeleton.r" in err for err in res4["errors"]))

        # populated invalid R syntax
        res5 = _run_with_mutation(lambda m, s: m["cards"][0]["code_skeleton"].__setitem__("r", "fit <- glm(y ~ x"))
        self.assertFalse(res5["valid"])
        self.assertTrue(any("R syntax check failed" in err for err in res5["errors"]))

        # populated with < 2 reviewer_checklist items
        res6 = _run_with_mutation(lambda m, s: m["cards"][0].__setitem__("reviewer_checklist", ["只有一项"]))
        self.assertFalse(res6["valid"])
        self.assertTrue(any("reviewer_checklist" in err for err in res6["errors"]))

    def test_secondary_identifier_conflicts_and_case_insensitive_matches(self) -> None:
        base_resolved = {
            "title": "Clinical methodology exemplar study 1",
            "journals": ["BMJ"],
            "year": 2023,
            "doi": "10.1136/bmj.TEST.0001",
            "pmid": "30000001",
            "pmcid": "pmc11877412",
            "source": "europepmc",
        }
        # Case-insensitive DOI/PMCID match passes cleanly
        ok_mismatches = _compare_resolved_metadata(
            title="Clinical methodology exemplar study 1",
            journal="BMJ",
            year=2023,
            doi="10.1136/BMJ.test.0001",
            pmid="30000001",
            pmcid="PMC11877412",
            resolved=base_resolved,
        )
        self.assertEqual(ok_mismatches, [])

        # Numeric-only PMCID returned from some APIs also matches PMC-prefixed PMCID
        ok_digit_pmc = _compare_resolved_metadata(
            title="Clinical methodology exemplar study 1",
            journal="BMJ",
            year=2023,
            doi="10.1136/bmj.test.0001",
            pmid="30000001",
            pmcid="PMC11877412",
            resolved={**base_resolved, "pmcid": "11877412"},
        )
        self.assertEqual(ok_digit_pmc, [])

        # Secondary identifier conflicts: DOI matches, PMID/PMCID conflicts, or DOI mismatch
        conflict_cases = [
            ("pmid_conflict", {"pmid": "99999999"}, "pmid mismatch"),
            ("pmcid_conflict", {"pmcid": "PMC9999999"}, "pmcid mismatch"),
            ("doi_conflict", {"doi": "10.1001/jama.2025.0000"}, "doi mismatch"),
        ]
        for label, overrides, expected_msg in conflict_cases:
            with self.subTest(case=label):
                kwargs = {
                    "title": "Clinical methodology exemplar study 1",
                    "journal": "BMJ",
                    "year": 2023,
                    "doi": "10.1136/bmj.test.0001",
                    "pmid": "30000001",
                    "pmcid": "PMC11877412",
                    "resolved": base_resolved,
                }
                kwargs.update(overrides)
                mismatches = _compare_resolved_metadata(**kwargs)
                self.assertTrue(
                    any(expected_msg in m for m in mismatches),
                    msg=f"Expected {expected_msg!r}, got {mismatches}",
                )

        # End-to-end _verify_network_and_xml with mocked resolver
        card_ok = {
            "id": "M1-01",
            "exemplars": [
                make_exemplar(1, doi="10.1136/BMJ.test.0001", pmid="30000001", pmcid="PMC11877412"),
                make_exemplar(2, doi="10.1136/bmj.test.0001", pmid="99999999", pmcid="PMC11877412"),
            ],
        }
        errs: list[str] = []
        with mock.patch("scripts.validate.resolve_paper_metadata", return_value=base_resolved):
            recs = _verify_network_and_xml([card_ok], None, errs)
        self.assertEqual(len(recs), 2)
        self.assertTrue(recs[0]["verified"])
        self.assertFalse(recs[1]["verified"])
        self.assertTrue(any("M1-01.exemplars[1]: pmid mismatch" in e for e in errs))


class TestValidateRealDataset(unittest.TestCase):
    def test_real_kb_passes_offline_validation_and_counts(self) -> None:
        main_path = DATA_DIR / "main_track.json"
        side_path = DATA_DIR / "side_track.json"
        require_real = os.environ.get("CMKB_REQUIRE_REAL_DATA") == "1"
        if not (main_path.exists() and side_path.exists()):
            if require_real:
                self.fail("CMKB_REQUIRE_REAL_DATA=1 set, but data/main_track.json or data/side_track.json is missing")
            self.skipTest("Real data/ files not generated yet; skipping real-dataset gate until Gate 1")

        res = validate_all(DATA_DIR, check_network=False)
        self.assertTrue(res["valid"], msg=f"validate.py errors: {res['errors']}")
        self.assertEqual(res["error_count"], 0)

        main_data, side_data = load_kb_tracks(DATA_DIR)
        self.assertEqual(len(main_data["categories"]), 9)
        self.assertEqual(len(side_data["categories"]), 4)
        self.assertEqual(len(main_data["cards"]), 61)
        self.assertEqual(len(side_data["cards"]), 16)
        self.assertGreaterEqual(res["summary"]["total_populated"], 20)

        # CLI invocation check as well
        proc = subprocess.run(
            [sys.executable, str(REPO_ROOT / "scripts" / "validate.py"), "--data-dir", str(DATA_DIR)],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stdout + "\n" + proc.stderr)


if __name__ == "__main__":
    unittest.main()
