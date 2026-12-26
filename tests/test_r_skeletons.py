"""Black-box R syntax (parse) and end-to-end execution tests for populated code skeletons."""

from __future__ import annotations

import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from typing import Any

from scripts.schema import load_kb_tracks
from tests import DATA_DIR, RSCRIPT_EXE


def _get_populated_cards() -> list[dict[str, Any]]:
    main_path = DATA_DIR / "main_track.json"
    side_path = DATA_DIR / "side_track.json"
    require_real = os.environ.get("CMKB_REQUIRE_REAL_DATA") == "1"
    if not (main_path.exists() and side_path.exists()):
        if require_real:
            raise AssertionError(
                "CMKB_REQUIRE_REAL_DATA=1 set, but data/main_track.json or data/side_track.json is missing"
            )
        raise unittest.SkipTest("Real data/ files not generated yet; skipping R skeleton tests until Gate 1")

    main_data, side_data = load_kb_tracks(DATA_DIR)
    all_cards = list(main_data.get("cards", [])) + list(side_data.get("cards", []))
    return [c for c in all_cards if c.get("status") == "populated"]


def _get_installed_r_packages() -> set[str]:
    if not RSCRIPT_EXE.exists():
        raise unittest.SkipTest(f"Rscript not found at {RSCRIPT_EXE}")
    proc = subprocess.run(
        [str(RSCRIPT_EXE), "--vanilla", "-e", "cat(rownames(installed.packages()), sep='\\n')"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
    )
    if proc.returncode != 0:
        raise AssertionError(f"Failed to query installed R packages: {proc.stderr}")
    return {line.strip() for line in proc.stdout.splitlines() if line.strip()}


class TestRSkeletons(unittest.TestCase):
    def test_all_populated_r_skeletons_parse(self) -> None:
        populated = _get_populated_cards()
        self.assertGreaterEqual(len(populated), 20, "Expected at least 20 populated core cards")
        if not RSCRIPT_EXE.exists():
            self.skipTest(f"Rscript not found at {RSCRIPT_EXE}")

        failures: list[str] = []
        with tempfile.TemporaryDirectory(prefix="cmkb_rparse_") as tmpdir:
            tmp = Path(tmpdir)
            for card in populated:
                cid = card["id"]
                r_code = (card.get("code_skeleton") or {}).get("r") or ""
                if not r_code.strip():
                    failures.append(f"{cid}: empty code_skeleton.r")
                    continue
                r_file = tmp / f"{cid}.R"
                r_file.write_text(r_code, encoding="utf-8")
                expr = (
                    f"parse(text=paste(readLines({r_file.as_posix()!r}, encoding='UTF-8', warn=FALSE), collapse='\\n'))"
                )
                proc = subprocess.run(
                    [str(RSCRIPT_EXE), "--vanilla", "-e", expr],
                    cwd=tmpdir,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=20,
                )
                if proc.returncode != 0:
                    err = (proc.stderr or proc.stdout).strip()
                    failures.append(f"{cid}: {err}")

        self.assertEqual(failures, [], msg="R parse() failures:\n" + "\n".join(failures))

    def test_locally_installed_r_skeletons_execute(self) -> None:
        populated = _get_populated_cards()
        self.assertGreaterEqual(len(populated), 20)
        installed_pkgs = _get_installed_r_packages()

        executed: list[str] = []
        skipped: list[tuple[str, list[str]]] = []
        failures: list[str] = []

        with tempfile.TemporaryDirectory(prefix="cmkb_rexec_") as tmpdir:
            tmp = Path(tmpdir)
            for card in populated:
                cid = card["id"]
                r_pkgs = list((card.get("packages") or {}).get("r") or [])
                missing = [pkg for pkg in r_pkgs if pkg not in installed_pkgs]
                if missing:
                    skipped.append((cid, missing))
                    continue

                r_code = (card.get("code_skeleton") or {}).get("r") or ""
                if not r_code.strip():
                    failures.append(f"{cid}: empty code_skeleton.r")
                    continue

                run_dir = tmp / cid
                run_dir.mkdir(parents=True, exist_ok=True)
                script_file = run_dir / f"{cid}.R"
                script_file.write_text(r_code, encoding="utf-8")

                proc = subprocess.run(
                    [str(RSCRIPT_EXE), "--vanilla", str(script_file)],
                    cwd=str(run_dir),
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=60,
                )
                if proc.returncode != 0:
                    err = (proc.stderr or proc.stdout).strip()
                    failures.append(f"{cid} (pkgs={r_pkgs}): exit={proc.returncode}\n{err}")
                else:
                    executed.append(cid)

        if skipped:
            skip_msg = ", ".join(f"{cid} (missing: {'/'.join(m)})" for cid, m in skipped)
            print(f"\n[test_r_skeletons] Skipped {len(skipped)} card(s) lacking CRAN packages: {skip_msg}")
        print(f"[test_r_skeletons] Executed {len(executed)}/{len(populated)} R skeletons end-to-end: {executed}")

        self.assertGreater(len(executed), 0, "Expected at least one locally executable R skeleton")
        self.assertEqual(failures, [], msg="R execution failures:\n" + "\n\n".join(failures))

    def test_m6_03_acomp_and_m3_03_stata_skeleton_regression(self) -> None:
        populated = _get_populated_cards()
        by_id = {c["id"]: c for c in populated}

        self.assertIn("M6-03", by_id)
        m6_r = (by_id["M6-03"].get("code_skeleton") or {}).get("r") or ""
        self.assertIn("acomp(raw, total = 1440)", m6_r)
        self.assertIsNone(
            re.search(r"acomp\([^)]*\)\s*\*\s*1440", m6_r),
            msg="M6-03 R skeleton must not multiply acomp() by 1440",
        )

        self.assertIn("M3-03", by_id)
        m3_card = by_id["M3-03"]
        m3_stata = (m3_card.get("code_skeleton") or {}).get("stata") or ""
        m3_stata_pkgs = (m3_card.get("packages") or {}).get("stata") or []
        self.assertTrue(m3_stata.strip())
        self.assertNotIn("estimand(ato)", m3_stata.lower())
        self.assertNotIn("teffects overlap", m3_stata_pkgs)


if __name__ == "__main__":
    unittest.main()
