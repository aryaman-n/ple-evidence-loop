"""Fixed reviewer helper against temporary files only; no network or task data."""
import hashlib
import io
import json
import os
import stat
import struct
import subprocess
import sys
import tempfile
import unittest
import warnings
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import review_tools


class InspectionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def snapshot(self):
        """Reading may update atime; assert names, contents, modes and mtimes."""
        state = {}
        for path in self.root.rglob("*"):
            details = path.lstat()
            digest = None
            if stat.S_ISREG(details.st_mode):
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
            elif stat.S_ISLNK(details.st_mode):
                digest = os.readlink(path)
            state[str(path.relative_to(self.root))] = (details.st_mode, details.st_mtime_ns, digest)
        return state

    def inspect(self, path, action="metadata", **args):
        before = self.snapshot()
        command = review_tools.inspection_command({"path": str(path), "action": action, **args})
        process = subprocess.run(["/bin/bash", "-c", command], cwd=self.root,
                                 capture_output=True, text=True, timeout=10)
        self.assertEqual(process.returncode, 0, process.stderr)
        result = json.loads(process.stdout)
        self.assertEqual(self.snapshot(), before)
        return result

    def make_zip(self, name="files.zip", entries=None):
        path = self.root / name
        with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for member, data in entries or [("report.txt", b"Force = 12 N\n")]:
                archive.writestr(member, data)
        return path

    def test_file_directory_and_zip_metadata_are_read_only(self):
        text = self.root / "note.txt"
        text.write_text("Synthetic engineering note\n")
        archive = self.make_zip(entries=[("folder/", b""), ("folder/note.txt", b"Checked\n"),
                                         ("empty.pdf", b"")])
        metadata = self.inspect(text)
        self.assertEqual((metadata["status"], metadata["kind"], metadata["bytes"]),
                         ("ok", "file", text.stat().st_size))
        self.assertEqual(metadata["format_validation"], "not performed")
        directory = self.inspect(self.root)
        self.assertEqual({entry["name"] for entry in directory["entries"]}, {"note.txt", "files.zip"})
        catalog = self.inspect(archive, "zip")
        self.assertEqual(catalog["member_count"], 3)
        self.assertEqual(catalog["empty_file_count"], 1)
        self.assertFalse(catalog["truncated"])
        self.assertIn("CRC/schema unverified", catalog["format_validation"])

    def test_text_and_member_reads_are_bounded_without_extracting(self):
        text = self.root / "large.txt"
        text.write_text("x" * 9000)
        archive = self.make_zip(entries=[("large.txt", b"y" * 9000), ("empty.txt", b"")])
        for target, args, expected in ((text, {}, "x"), (archive, {"member": "large.txt"}, "y")):
            result = self.inspect(target, "text", **args)
            self.assertEqual(result["text"], expected * 8192)
            self.assertEqual(result["bytes"], 9000)
            self.assertTrue(result["truncated"])
        empty = self.inspect(archive, "text", member="empty.txt")
        self.assertEqual(empty["text"], "")
        self.assertEqual(empty["bytes"], 0)
        self.assertFalse(empty["truncated"])

    def test_shell_metacharacters_and_traversal_member_names_are_only_data(self):
        hostile = "report'; touch SHOULD_NOT_EXIST; echo '$(touch ALSO_BAD).txt"
        path = self.root / hostile
        path.write_text("Exact literal path\n")
        self.assertEqual(self.inspect(path, "text")["text"], "Exact literal path\n")
        member = "../outside'; touch ARCHIVE_BAD; echo '$(touch ALSO_BAD).txt"
        archive = self.make_zip(name="archive;$(touch BAD_ZIP).zip", entries=[(member, b"Exact member\n")])
        self.assertEqual(self.inspect(archive, "text", member=member)["text"], "Exact member\n")
        self.assertEqual(set(p.name for p in self.root.iterdir()), {hostile, archive.name})

    def test_duplicate_encrypted_missing_and_directory_members_are_rejected(self):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            duplicate = self.make_zip("duplicate.zip", [("same.txt", b"a"), ("same.txt", b"b")])
        self.assertEqual(self.inspect(duplicate, "text", member="same.txt")["status"], "unsupported")
        archive = self.make_zip("members.zip", [("folder/", b""), ("content.txt", b"not encrypted")])
        self.assertEqual(self.inspect(archive, "text", member="absent")["status"], "unsupported")
        self.assertEqual(self.inspect(archive, "text", member="folder/")["status"], "unsupported")
        encrypted = self.make_zip("encrypted-flag.zip")
        # Metadata-only fixture: set encryption flags so the helper must decline
        # before attempting to decode the ordinary synthetic payload.
        data = bytearray(encrypted.read_bytes())
        for signature, offset in ((b"PK\x03\x04", 6), (b"PK\x01\x02", 8)):
            index = data.index(signature) + offset
            struct.pack_into("<H", data, index, struct.unpack_from("<H", data, index)[0] | 1)
        encrypted.write_bytes(data)
        self.assertTrue(self.inspect(encrypted, "zip")["members"][0]["encrypted"])
        self.assertEqual(self.inspect(encrypted, "text", member="report.txt")["status"], "unsupported")

    def test_symlinks_special_files_binary_and_invalid_zip_are_explicitly_unverified(self):
        target = self.root / "binary.dat"
        target.write_bytes(b"not\0text")
        link = self.root / "link"
        link.symlink_to(target)
        fifo = self.root / "pipe"
        os.mkfifo(fifo)
        for path, action in ((link, "metadata"), (fifo, "text"), (target, "text"), (target, "zip")):
            with self.subTest(name=path.name, action=action):
                result = self.inspect(path, action)
                self.assertEqual(result["status"], "unsupported")
                self.assertFalse(result["verified"])
        missing = self.inspect(self.root / "absent.txt")
        self.assertEqual(missing["status"], "error")
        self.assertFalse(missing["verified"])

    def test_large_archive_and_nested_archive_limits_do_not_read_unbounded_contents(self):
        oversized = self.root / "oversized.zip"
        with oversized.open("wb") as stream:
            stream.truncate(32 * 1024 * 1024 + 1)
        result = self.inspect(oversized, "zip")
        self.assertEqual(result["status"], "unsupported")
        self.assertIn("32 MiB", result["reason"])
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as nested:
            nested.writestr("sheet.xml", "<worksheet/>")
        archive = self.make_zip("nested.zip", [("small.xlsx", buffer.getvalue()),
                                               ("too-large.zip", b"x" * (4 * 1024 * 1024 + 1))])
        catalog = self.inspect(archive, "zip", member="small.xlsx")
        self.assertEqual(catalog["member_count"], 1)
        self.assertEqual(catalog["members"][0]["name"], "sheet.xml")
        result = self.inspect(archive, "zip", member="too-large.zip")
        self.assertEqual(result["status"], "unsupported")
        self.assertIn("4 MiB", result["reason"])

    def test_directory_and_archive_listings_have_explicit_entry_limits(self):
        directory = self.root / "many"
        directory.mkdir()
        for index in range(101):
            (directory / f"item-{index}.txt").write_text("x")
        archive = self.make_zip(entries=[(f"item-{i}.txt", b"x") for i in range(101)])
        listing = self.inspect(directory)
        self.assertEqual(len(listing["entries"]), 100)
        self.assertTrue(listing["truncated"])
        catalog = self.inspect(archive, "zip")
        self.assertEqual(catalog["member_count"], 101)
        self.assertEqual(len(catalog["members"]), 100)
        self.assertTrue(catalog["truncated"])

    def test_invalid_command_arguments_fail_before_any_execution(self):
        for args in ({}, {"path": "x", "command": "touch forbidden"}, {"path": "x", "action": "write"},
                     {"path": "x\0y"}, {"path": 1}, {"path": "x", "member": ""}, {"path": "x" * 4097}):
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    review_tools.inspection_command(args)


class ArithmeticTests(unittest.TestCase):
    def test_finite_scalar_math_and_bounded_powers(self):
        for expression, expected in (("(12 * 3 + 4) / 5", 8), ("2 ** 12", 4096),
                                     ("-3 * -4", 12), ("2 ** -3", 0.125), ("9 ** 0.5", 3)):
            with self.subTest(expression=expression):
                self.assertEqual(review_tools.calculate(expression), expected)

    def test_code_names_collections_pathlike_and_resource_attacks_are_rejected(self):
        expressions = ["__import__('os').system('touch SHOULD_NOT_EXIST')", "open('/tmp/x','w')",
                       "(1).__class__", "x + 1", "[1][0]", "[x for x in range(5)]", "{'a': 1}",
                       "True + 1", "'text'", "1j", "/tmp/value", "1/0", "0 ** -1", "2 ** 1000000",
                       "9 ** 9 ** 9", "(-1) ** 0.5", "1e309", "1e100 * 10", "1+" * 100 + "1",
                       "-" * 20 + "1", "1" * 257, None]
        for expression in expressions:
            with self.subTest(expression=expression):
                with self.assertRaises(ValueError):
                    review_tools.calculate(expression)


if __name__ == "__main__":
    unittest.main()
