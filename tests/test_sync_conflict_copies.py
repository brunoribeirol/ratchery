#!/usr/bin/env python3
"""Tests for sync-conflict copy detection in `doctor`
(docs/specs/doctor-sync-conflict-copies.md). Stdlib only, no deps.

Run: python3 tests/test_sync_conflict_copies.py
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_doctor_tier_json import _IsolatedHome, aw  # noqa: E402


class TestSyncConflictCopies(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def touch(self, rel: str) -> None:
        target = self.root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("x")

    def test_clean_tree_reports_nothing(self):
        self.touch("src/risco.py")
        self.assertEqual(aw.sync_conflict_copies(self.root), [])
        self.assertIsNone(aw.sync_conflict_issue(self.root))

    def test_file_copy_next_to_original_is_reported(self):
        for rel in ("src/__pycache__/risco.cpython-312.pyc",
                    "src/__pycache__/risco.cpython-312 2.pyc",
                    ".git/index", ".git/index 2", ".gitignore", ".gitignore 2",
                    "dist/pkg.tar.gz", "dist/pkg 3.tar.gz"):
            self.touch(rel)
        self.assertEqual(aw.sync_conflict_copies(self.root), [
            ".git/index 2",
            ".gitignore 2",
            "dist/pkg 3.tar.gz",
            "src/__pycache__/risco.cpython-312 2.pyc",
        ])

    def test_directory_copy_next_to_original_is_reported(self):
        (self.root / "course" / "lesson").mkdir(parents=True)
        (self.root / "course" / "lesson 2").mkdir()
        self.assertEqual(aw.sync_conflict_copies(self.root), ["course/lesson 2"])

    def test_numbered_name_without_original_is_not_reported(self):
        self.touch("docs/Chapter 2.md")
        self.touch("docs/Season 10")
        self.assertEqual(aw.sync_conflict_copies(self.root), [])

    def test_symlinked_directory_is_not_followed(self):
        outside = tempfile.TemporaryDirectory()
        self.addCleanup(outside.cleanup)
        (Path(outside.name) / "a.txt").write_text("x")
        (Path(outside.name) / "a 2.txt").write_text("x")
        os.symlink(outside.name, self.root / "linked")
        self.assertEqual(aw.sync_conflict_copies(self.root), [])

    def test_issue_message_is_capped(self):
        for i in range(aw.SYNC_CONFLICT_REPORT_LIMIT + 3):
            self.touch(f"f{i:02d}.txt")
            self.touch(f"f{i:02d} 2.txt")
        message = aw.sync_conflict_issue(self.root)
        self.assertIn(f"({aw.SYNC_CONFLICT_REPORT_LIMIT + 3})", message)
        self.assertIn("and 3 more", message)


class TestDoctorReportsSyncConflictCopies(_IsolatedHome):
    def doctor_errors(self) -> list[str]:
        result = self.run_cli("doctor", "--path", str(self.project), "--json")
        return json.loads(result.stdout)["errors"]

    def test_doctor_errors_on_conflict_copy(self):
        (self.project / "notes.md").write_text("x")
        (self.project / "notes 2.md").write_text("x")
        errors = self.doctor_errors()
        self.assertTrue(
            any(e.startswith("Sync-conflict copies found (1): notes 2.md") for e in errors), errors
        )

    def test_doctor_silent_without_conflict_copy(self):
        (self.project / "notes.md").write_text("x")
        self.assertFalse(any("Sync-conflict" in e for e in self.doctor_errors()))


if __name__ == "__main__":
    unittest.main()
