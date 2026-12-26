"""Black-box CLI and behavioral tests for scripts/scan_journals.py and scripts/ingest_paper.py."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from scripts.ingest_paper import run_ingest
from scripts.scan_journals import scan_candidates
from scripts.schema import load_json, load_kb_tracks, normalize_term, save_json
from tests import DATA_DIR, POOL_DIR, REPO_ROOT, TEMPLATE_PATH, build_fixture_kb, make_exemplar


def _prepare_temp_repo(tmp: Path, *, use_real_data_if_present: bool = True) -> Path:
    data_dir = tmp / "data"
    if use_real_data_if_present and (DATA_DIR / "main_track.json").exists() and (DATA_DIR / "side_track.json").exists():
        data_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(DATA_DIR / "main_track.json", data_dir / "main_track.json")
        shutil.copy2(DATA_DIR / "side_track.json", data_dir / "side_track.json")
    else:
        build_fixture_kb(data_dir)
    tmpl_dir = tmp / "templates"
    tmpl_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(TEMPLATE_PATH, tmpl_dir / "index.html")
    return data_dir


class TestScanJournalsCLI(unittest.TestCase):
    def test_offline_scan_neutral_pool_schema_and_kb_exclusion(self) -> None:
        if not POOL_DIR.exists():
            self.skipTest(f"Read-only neutral pool directory not found: {POOL_DIR}")

        with tempfile.TemporaryDirectory(prefix="cmkb_scan_") as tmpdir:
            tmp = Path(tmpdir)
            kb_dir = DATA_DIR if (DATA_DIR / "main_track.json").exists() else tmp / "kb"
            if kb_dir != DATA_DIR:
                build_fixture_kb(kb_dir)
            out_json = tmp / "candidate_methods.json"

            proc = subprocess.run(
                [
                    sys.executable,
                    str(REPO_ROOT / "scripts" / "scan_journals.py"),
                    "--offline",
                    "--pool-dir",
                    str(POOL_DIR),
                    "--kb-dir",
                    str(kb_dir),
                    "--out",
                    str(out_json),
                ],
                cwd=str(REPO_ROOT),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=60,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stdout + "\n" + proc.stderr)
            self.assertTrue(out_json.exists())

            payload = load_json(out_json)
            self.assertEqual(payload["mode"], "offline")
            self.assertEqual(payload["journals_queried"], [])
            self.assertGreaterEqual(payload["pool_stats"]["neutral_pool_docs"], 650)
            self.assertGreater(payload["pool_stats"]["kb_known_terms"], 0)
            self.assertIsInstance(payload["candidates"], list)
            self.assertGreater(len(payload["candidates"]), 0)

            main_data, side_data = load_kb_tracks(kb_dir)
            kb_norms = set()
            for card in main_data["cards"] + side_data["cards"]:
                for term in [card["tag_name"], card["name_zh"], card["name_en"], *card["aliases"]]:
                    kb_norms.add(normalize_term(term))

            for cand in payload["candidates"]:
                self.assertIn("method_term", cand)
                self.assertIn("normalized_key", cand)
                self.assertIn("paper_count", cand)
                self.assertIn(cand["suggested_track"], ("main", "side"))
                self.assertEqual(cand["status"], "novel_candidate")
                self.assertIsInstance(cand["sample_papers"], list)
                self.assertNotIn(
                    cand["normalized_key"],
                    kb_norms,
                    msg=f"Known KB term {cand['method_term']!r} leaked into novel candidates",
                )

    def test_offline_zero_network_calls_and_word_boundary_matching(self) -> None:
        with tempfile.TemporaryDirectory(prefix="cmkb_scan_wb_") as tmpdir:
            tmp = Path(tmpdir)
            kb_dir = tmp / "kb"
            pool_dir = tmp / "pool"
            pool_dir.mkdir(parents=True, exist_ok=True)
            build_fixture_kb(kb_dir)

            # Synthetic pool testing strict word boundaries:
            # - "MRI" and "HR" must NOT match "MR"
            # - "XIPCWY" must NOT match "IPCW", while "using IPCW for censoring" MUST match once
            save_json(
                pool_dir / "triage_neutral_all.json",
                [
                    {
                        "pmcid": "PMC9990001",
                        "title": "MRI and HR evaluation in XIPCWY retrospective cohort",
                        "journal": "BMJ",
                        "pubdate": "2024",
                    },
                    {
                        "pmcid": "PMC9990002",
                        "title": "Marginal survival analysis using IPCW for informative censoring",
                        "journal": "JAMA",
                        "pubdate": "2025",
                    },
                ],
            )
            save_json(pool_dir / "method_alias_registry.json", {"n_docs": 2, "nodes": {}})

            with mock.patch("requests.get", side_effect=AssertionError("Network call forbidden in offline mode")):
                res = scan_candidates(pool_dir=pool_dir, kb_dir=kb_dir, offline=True)

            terms = {c["method_term"]: c for c in res["candidates"]}
            self.assertIn("IPCW", terms)
            self.assertEqual(terms["IPCW"]["paper_count"], 1)
            self.assertEqual(terms["IPCW"]["sample_papers"][0]["pmcid"], "PMC9990002")

    def test_real_pool_excludes_leaked_kb_nodes_and_dedups_disproportionality(self) -> None:
        require_real = os.environ.get("CMKB_REQUIRE_REAL_DATA") == "1"
        has_real_kb = (DATA_DIR / "main_track.json").exists() and (DATA_DIR / "side_track.json").exists()
        if not has_real_kb:
            if require_real:
                self.fail("CMKB_REQUIRE_REAL_DATA=1 set, but real data/*.json is missing")
            self.skipTest("Real data/ files not present")
        if not POOL_DIR.exists():
            self.skipTest(f"Read-only neutral pool directory not found: {POOL_DIR}")

        res = scan_candidates(pool_dir=POOL_DIR, kb_dir=DATA_DIR, offline=True)
        candidates = res["candidates"]
        terms_text = [c["method_term"] for c in candidates]

        # Previously leaked known KB nodes must all be excluded
        leaked_patterns = [
            ("OR/HR/RR/PR/IRR", re.compile(r"OR[／/]HR[／/]RR[／/]PR[／/]IRR|相对效应量的报告口径", re.IGNORECASE)),
            ("Sensitivity analysis", re.compile(r"敏感性[／/]稳健性分析|sensitivity\s+analysis", re.IGNORECASE)),
            ("Subgroup analysis", re.compile(r"亚组[／/]分层分析|subgroup\s+analysis", re.IGNORECASE)),
            ("Linear regression", re.compile(r"线性回归[／/]OLS|linear\s+regression", re.IGNORECASE)),
            ("Competing risks", re.compile(r"竞争风险（伞形词）|\bcompeting\s+risks?\b", re.IGNORECASE)),
            ("Validation", re.compile(r"内/外部验证与交叉验证|^validation$", re.IGNORECASE)),
            ("Prediction model/Nomogram", re.compile(r"预测模型[／/]列线图|prediction\s+model|nomogram", re.IGNORECASE)),
            ("GEE", re.compile(r"\bGEE\b|广义估计方程")),
            ("Negative binomial", re.compile(r"负二项|negative\s+binomial", re.IGNORECASE)),
        ]
        for label, pat in leaked_patterns:
            hits = [t for t in terms_text if pat.search(t)]
            self.assertEqual(hits, [], msg=f"Known KB node {label!r} leaked into candidates: {hits}")

        disprop = [
            c for c in candidates
            if "disproportionality" in c["method_term"].lower() or "不成比例分析" in c["method_term"]
        ]
        self.assertLessEqual(
            len(disprop),
            1,
            msg=f"Expected at most 1 Disproportionality Analysis candidate, got: {[c['method_term'] for c in disprop]}",
        )


class TestIngestPaperCLI(unittest.TestCase):
    def test_duplicate_doi_rejected_offline_exit_2(self) -> None:
        with tempfile.TemporaryDirectory(prefix="cmkb_ing_dup_") as tmpdir:
            tmp = Path(tmpdir)
            data_dir = _prepare_temp_repo(tmp)
            main_data, _ = load_kb_tracks(data_dir)
            pop_card = next(c for c in main_data["cards"] if c.get("exemplars"))
            existing_doi = pop_card["exemplars"][0]["doi"]
            target_id = pop_card["id"]

            # Subprocess CLI verification
            proc = subprocess.run(
                [
                    sys.executable,
                    str(REPO_ROOT / "scripts" / "ingest_paper.py"),
                    "--doi",
                    existing_doi,
                    "--target-card",
                    target_id,
                    "--data-dir",
                    str(data_dir),
                    "--dry-run",
                ],
                cwd=str(REPO_ROOT),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=30,
            )
            self.assertEqual(proc.returncode, 2, msg=proc.stdout + "\n" + proc.stderr)
            out = json.loads(proc.stdout)
            self.assertEqual(out["status"], "duplicate_rejected")

            # Also verify zero network calls during local duplicate pre-check
            args = SimpleNamespace(
                doi=existing_doi,
                pmid=None,
                pmcid=None,
                pdf=None,
                json=None,
                target_card=target_id,
                data_dir=str(data_dir),
                xml_dir=None,
                dry_run=True,
                apply=False,
            )
            with mock.patch("requests.get", side_effect=AssertionError("Should reject duplicate before network")):
                code, payload = run_ingest(args)
            self.assertEqual(code, 2)
            self.assertEqual(payload["status"], "duplicate_rejected")

    def test_json_new_exemplar_dry_run_and_apply(self) -> None:
        with tempfile.TemporaryDirectory(prefix="cmkb_ing_ok_") as tmpdir:
            tmp = Path(tmpdir)
            data_dir = _prepare_temp_repo(tmp)
            main_data, _ = load_kb_tracks(data_dir)
            # Pick a populated card with < 5 exemplars so adding 1 stays within 2..5
            target_card = next(
                c for c in main_data["cards"] if c["status"] == "populated" and len(c["exemplars"]) < 5
            )
            target_id = target_card["id"]
            before_bytes = (data_dir / "main_track.json").read_bytes()

            ex_file = tmp / "new_ex.json"
            new_ex = make_exemplar(
                9876,
                doi="10.1001/jama.2025.98765",
                pmid="39998877",
                title="Novel clinical validation of target method in multi-center cohort",
                journal="JAMA",
                year=2025,
                highlight="多中心临床队列验证该方法稳健性与外推性",
            )
            save_json(ex_file, {"target_card": target_id, "exemplar": new_ex})

            # Dry-run
            proc_dry = subprocess.run(
                [
                    sys.executable,
                    str(REPO_ROOT / "scripts" / "ingest_paper.py"),
                    "--json",
                    str(ex_file),
                    "--data-dir",
                    str(data_dir),
                    "--dry-run",
                ],
                cwd=str(REPO_ROOT),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=30,
            )
            self.assertEqual(proc_dry.returncode, 0, msg=proc_dry.stdout + "\n" + proc_dry.stderr)
            self.assertEqual(json.loads(proc_dry.stdout)["status"], "ready")
            self.assertEqual((data_dir / "main_track.json").read_bytes(), before_bytes)

            # Apply
            proc_apply = subprocess.run(
                [
                    sys.executable,
                    str(REPO_ROOT / "scripts" / "ingest_paper.py"),
                    "--json",
                    str(ex_file),
                    "--data-dir",
                    str(data_dir),
                    "--apply",
                ],
                cwd=str(REPO_ROOT),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=60,
            )
            self.assertEqual(proc_apply.returncode, 0, msg=proc_apply.stdout + "\n" + proc_apply.stderr)
            apply_out = json.loads(proc_apply.stdout)
            self.assertEqual(apply_out["status"], "applied")

            updated_main, _ = load_kb_tracks(data_dir)
            updated_card = next(c for c in updated_main["cards"] if c["id"] == target_id)
            self.assertEqual(len(updated_card["exemplars"]), len(target_card["exemplars"]) + 1)
            self.assertTrue((tmp / "index.html").exists())
            self.assertTrue((tmp / "docs" / "kb_bundle.json").exists())

    def test_invalid_exemplar_apply_rolls_back_atomically(self) -> None:
        with tempfile.TemporaryDirectory(prefix="cmkb_ing_rb_") as tmpdir:
            tmp = Path(tmpdir)
            data_dir = _prepare_temp_repo(tmp)
            main_data, _ = load_kb_tracks(data_dir)
            target_card = next(
                c for c in main_data["cards"] if c["status"] == "populated" and len(c["exemplars"]) < 5
            )
            target_id = target_card["id"]

            main_before = (data_dir / "main_track.json").read_bytes()
            side_before = (data_dir / "side_track.json").read_bytes()

            bad_ex_file = tmp / "bad_ex.json"
            bad_ex = make_exemplar(
                9999,
                doi="10.1001/jama.2025.99999",
                pmid="39999999",
                highlight="依托卓越标杆全量模型彻底杜绝偏倚",  # banned phrases -> validate.py fails
            )
            save_json(bad_ex_file, {"target_card": target_id, "exemplar": bad_ex})

            proc = subprocess.run(
                [
                    sys.executable,
                    str(REPO_ROOT / "scripts" / "ingest_paper.py"),
                    "--json",
                    str(bad_ex_file),
                    "--data-dir",
                    str(data_dir),
                    "--apply",
                ],
                cwd=str(REPO_ROOT),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=60,
            )
            self.assertEqual(proc.returncode, 1, msg=proc.stdout + "\n" + proc.stderr)
            out = json.loads(proc.stdout)
            self.assertEqual(out["status"], "rolled_back")

            # Byte-for-byte atomic rollback check
            self.assertEqual((data_dir / "main_track.json").read_bytes(), main_before)
            self.assertEqual((data_dir / "side_track.json").read_bytes(), side_before)

    def test_missing_or_malformed_inputs_return_structured_error_without_traceback(self) -> None:
        with tempfile.TemporaryDirectory(prefix="cmkb_ing_err_") as tmpdir:
            tmp = Path(tmpdir)
            data_dir = _prepare_temp_repo(tmp)
            malformed_json = tmp / "malformed.json"
            malformed_json.write_text("{not valid json", encoding="utf-8")

            cases = [
                ("missing_pdf", ["--pdf", str(tmp / "nonexistent.pdf")]),
                ("missing_json", ["--json", str(tmp / "nonexistent.json")]),
                ("malformed_json", ["--json", str(malformed_json)]),
            ]
            for label, flag_args in cases:
                with self.subTest(case=label):
                    proc = subprocess.run(
                        [
                            sys.executable,
                            str(REPO_ROOT / "scripts" / "ingest_paper.py"),
                            *flag_args,
                            "--data-dir",
                            str(data_dir),
                            "--dry-run",
                        ],
                        cwd=str(REPO_ROOT),
                        capture_output=True,
                        text=True,
                        encoding="utf-8",
                        errors="replace",
                        timeout=30,
                    )
                    self.assertEqual(proc.returncode, 1, msg=proc.stdout + "\n" + proc.stderr)
                    self.assertNotIn("Traceback", proc.stdout + proc.stderr)
                    out = json.loads(proc.stdout)
                    self.assertEqual(out["status"], "error")
                    self.assertIsInstance(out.get("message"), str)
                    self.assertTrue(out["message"].strip())


if __name__ == "__main__":
    unittest.main()
