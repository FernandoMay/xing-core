"""Tests for real, read-only agent operations."""

import tempfile
import unittest
import unittest.mock
from pathlib import Path

from runtime.operations import audit_utf8


class AuditUtf8Tests(unittest.TestCase):
    def test_scans_real_utf8_file_and_hashes_original_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            payload = "XING — agente real\n".encode("utf-8")
            (root / "notes.txt").write_bytes(payload)

            result = audit_utf8(root)

            self.assertEqual(result["files_scanned"], 1)
            self.assertEqual(result["utf8_compliant"], 1)
            self.assertEqual(result["issues_found"], 0)
            self.assertEqual(result["files"][0]["sha256"], __import__("hashlib").sha256(payload).hexdigest())
            self.assertEqual(result["files"][0]["path"], "notes.txt")

    def test_reports_invalid_utf8_with_path_and_offset(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "broken.txt").write_bytes(b"valid\xfftext")

            result = audit_utf8(root)

            self.assertEqual(result["files_scanned"], 1)
            self.assertEqual(result["utf8_compliant"], 0)
            self.assertEqual(result["issues_found"], 1)
            self.assertEqual(result["issues"][0]["path"], "broken.txt")
            self.assertEqual(result["issues"][0]["error"], "invalid_utf8")
            self.assertEqual(result["issues"][0]["byte_offset"], "5")

    def test_skips_binary_and_excluded_directories(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "image.bin").write_bytes(b"\x00\x01")
            (root / ".git").mkdir()
            (root / ".git" / "internal.txt").write_text("ignored", encoding="utf-8")
            (root / "readme.txt").write_text("visible", encoding="utf-8")

            result = audit_utf8(root)

            self.assertEqual(result["files_scanned"], 1)
            self.assertEqual(result["skipped_files"], 1)
            self.assertEqual([item["path"] for item in result["files"]], ["readme.txt"])

    def test_scan_id_is_reproducible(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "a.txt").write_text("same input", encoding="utf-8")

            first = audit_utf8(root)
            second = audit_utf8(root)

            self.assertEqual(first["scan_id"], second["scan_id"])

    def test_read_errors_are_counted_in_metrics(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "locked.txt").write_text("secret", encoding="utf-8")

            with unittest.mock.patch.object(
                Path, "read_bytes", side_effect=PermissionError("denied")
            ):
                result = audit_utf8(root)

            self.assertEqual(result["read_errors"], 1)
            # The file was attempted: it must not silently vanish from counters.
            self.assertEqual(result["files_scanned"], 1)
            self.assertEqual(result["utf8_compliant"], 0)
            self.assertEqual(result["issues"][0]["error"], "read_error:PermissionError")

    def test_scan_id_changes_when_issue_content_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "broken.txt"
            target.write_bytes(b"ok\xff")
            first = audit_utf8(root)["scan_id"]
            target.write_bytes(b"ok\xfe")
            second = audit_utf8(root)["scan_id"]
            self.assertNotEqual(first, second)

    def test_rejects_non_directory_and_invalid_limit(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            file_path = root / "file.txt"
            file_path.write_text("x", encoding="utf-8")
            with self.assertRaises(NotADirectoryError):
                audit_utf8(file_path)
            with self.assertRaises(ValueError):
                audit_utf8(root, max_file_bytes=0)


if __name__ == "__main__":
    unittest.main()
