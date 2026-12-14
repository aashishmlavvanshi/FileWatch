"""Unit tests for hash_monitor.py."""

from __future__ import annotations

import hashlib
import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from hash_monitor import DEFAULT_FOLDER, hash_file, hash_folder


class TestHashMonitor(unittest.TestCase):
    def test_hash_file_reads_in_chunks_and_matches_sha256(self) -> None:
        content = b"A" * 500 + b"B" * 500 + b"C" * 250
        expected = hashlib.sha256(content).hexdigest()

        with tempfile.TemporaryDirectory() as tmpdir:
            sample = Path(tmpdir) / "chunked.txt"
            sample.write_bytes(content)

            # Force multiple chunks with a small chunk_size
            actual = hash_file(sample, chunk_size=64)
            self.assertEqual(actual, expected)

    def test_test_folder_has_5_to_10_files_and_identical_repeat_runs(self) -> None:
        files = [p for p in DEFAULT_FOLDER.iterdir() if p.is_file()]
        self.assertGreaterEqual(len(files), 5)
        self.assertLessEqual(len(files), 10)

        with redirect_stdout(io.StringIO()):
            first_run = hash_folder(DEFAULT_FOLDER)
            second_run = hash_folder(DEFAULT_FOLDER)

        self.assertEqual(len(first_run), len(files))
        self.assertEqual(first_run, second_run)
        for digest in first_run.values():
            self.assertIsNotNone(digest)
            self.assertEqual(len(digest), 64)

    def test_single_character_change_changes_hash(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            sample = Path(tmpdir) / "note.txt"
            sample.write_text("hello world\n", encoding="utf-8")
            before = hash_file(sample)

            sample.write_text("hello worle\n", encoding="utf-8")
            after = hash_file(sample)

            self.assertIsNotNone(before)
            self.assertIsNotNone(after)
            self.assertNotEqual(before, after)

    def test_missing_file_does_not_crash(self) -> None:
        stderr_buf = io.StringIO()
        with redirect_stderr(stderr_buf):
            result = hash_file(Path("nonexistent_dir/missing_file.txt"))

        self.assertIsNone(result)
        self.assertIn("Missing file", stderr_buf.getvalue())

    def test_unreadable_file_does_not_crash(self) -> None:
        stderr_buf = io.StringIO()
        with patch.object(Path, "open", side_effect=PermissionError("Access denied")):
            with redirect_stderr(stderr_buf):
                result = hash_file(Path("locked_file.txt"))

        self.assertIsNone(result)
        self.assertIn("Unreadable file", stderr_buf.getvalue())

    def test_missing_folder_does_not_crash(self) -> None:
        stderr_buf = io.StringIO()
        with redirect_stderr(stderr_buf):
            results = hash_folder(Path("missing_test_folder"))

        self.assertEqual(results, {})
        self.assertIn("Missing folder", stderr_buf.getvalue())


if __name__ == "__main__":
    unittest.main()
