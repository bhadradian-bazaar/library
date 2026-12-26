"""Tests for scripts/library-check using temporary made-up libraries only.

Usage: python -B scripts/test_library_check.py -v
"""
import os
import shutil
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "library-check")


def find_bash():
    """Return a usable bash executable path (preferring Git Bash on Windows)."""
    if os.name == "nt":
        for cand in (
            r"C:\Program Files\Git\bin\bash.exe",
            r"C:\Program Files\Git\usr\bin\bash.exe",
        ):
            if os.path.isfile(cand):
                return cand
    found = shutil.which("bash")
    if not found:
        raise RuntimeError("bash executable not found on PATH")
    return found


BASH = find_bash()


def write_file(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def snapshot_tree(root):
    """Capture relative paths and bytes for every file under root."""
    snap = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        for name in sorted(filenames):
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, root).replace("\\", "/")
            with open(full, "rb") as fh:
                snap[rel] = fh.read()
    return snap


class LibraryCheckTests(unittest.TestCase):
    def run_script(self, *args):
        return subprocess.run(
            [BASH, SCRIPT, *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
        )

    def test_no_args_prints_help_and_exits_1(self):
        proc = self.run_script()
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("Usage:", proc.stdout)

    def test_help_flags_exit_0(self):
        for flag in ("help", "-h", "--help"):
            proc = self.run_script(flag)
            self.assertEqual(proc.returncode, 0, f"{flag}: {proc.stdout + proc.stderr}")
            self.assertIn("Usage:", proc.stdout)

    def test_unknown_action_exits_1(self):
        proc = self.run_script("not-an-action")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("Usage:", proc.stdout)

    def test_extra_args_to_check_exits_1(self):
        with tempfile.TemporaryDirectory(prefix="libcheck-extra-") as tmp:
            proc = self.run_script("check", tmp, tmp)
            self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
            self.assertIn("Usage:", proc.stdout)

    def test_missing_directory_exits_2(self):
        with tempfile.TemporaryDirectory(prefix="libcheck-nodir-") as tmp:
            missing_dir = os.path.join(tmp, "does-not-exist")
            proc = self.run_script("check", missing_dir)
            self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
            self.assertIn("directory not found", proc.stderr)

    def test_all_relative_links_present_exits_0_and_changes_nothing(self):
        with tempfile.TemporaryDirectory(prefix="libcheck-ok-") as tmp:
            write_file(os.path.join(tmp, "CONTRIBUTING.md"), "# Guide\n\n## Rules\n")
            write_file(os.path.join(tmp, "books", "Northern Paiute", "Story One.txt"), "text\n")
            write_file(os.path.join(tmp, "books", "Quaker", "Notes_(1913).txt"), "notes\n")
            write_file(os.path.join(tmp, "books", "Quaker", "On Infants' Early Deaths.txt"), "text\n")
            write_file(os.path.join(tmp, "images", "cover.png"), "png\n")
            write_file(
                os.path.join(tmp, "README.md"),
                "\n".join(
                    [
                        "# Sample Library",
                        "",
                        "See [guide](CONTRIBUTING.md) and [rules](CONTRIBUTING.md#rules).",
                        "Read [story](books/Northern%20Paiute/Story%20One.txt).",
                        "Also [titled](CONTRIBUTING.md \"How to add\") and [angled](<books/Northern Paiute/Story One.txt>).",
                        "Image: ![cover](images/cover.png)",
                        "Anchor: [top](#sample-library)",
                        "Web: [web](https://example.invalid/never-fetched) [http](http://example.invalid/x)",
                        "Other: [ftp](ftp://example.invalid/book) [proto](//example.invalid/y) [data](data:text/plain,ok)",
                        "Inline code ignored: `[fake](missing-inline.txt)`",
                        "```markdown",
                        "[fake-in-fence](missing-fence.txt)",
                        "```",
                        "[ref-ok]: books/Northern%20Paiute/Story%20One.txt",
                        "[ref-web]: https://example.invalid/ref",
                    ]
                )
                + "\n",
            )
            write_file(
                os.path.join(tmp, "books", "Quaker", "index.md"),
                "\n".join(
                    [
                        "# Quaker shelf",
                        "- [Back](../../README.md)",
                        "- [Notes](Notes_(1913).txt)",
                        "- [Essay](On%20Infants%27%20Early%20Deaths.txt)",
                    ]
                )
                + "\n",
            )

            before = snapshot_tree(tmp)
            proc = self.run_script("check", tmp)
            after = snapshot_tree(tmp)

            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("PASS library-check:", proc.stdout)
            self.assertEqual(before, after)

            short = self.run_script("c", tmp)
            self.assertEqual(short.returncode, 0, short.stdout + short.stderr)

    def test_missing_links_reported_with_file_line_and_link_exits_3(self):
        with tempfile.TemporaryDirectory(prefix="libcheck-bad-") as tmp:
            write_file(os.path.join(tmp, "exists.txt"), "ok\n")
            write_file(
                os.path.join(tmp, "README.md"),
                "\n".join(
                    [
                        "# Broken Library",
                        "Good: [ok](exists.txt)",
                        "Bad plain: [gone](missing.txt)",
                        "Bad encoded: [space](books/No%20Such%20Book.txt)",
                        "Bad image: ![pic](images/missing%20pic.png)",
                        "Bad fragment: [frag](nowhere.md#part)",
                        "Bad escape: [up](../../outside.txt)",
                        "[badref]: books/missing-ref.txt",
                        "Web ignored: [web](https://example.invalid/404)",
                    ]
                )
                + "\n",
            )
            write_file(
                os.path.join(tmp, "books", "shelf.md"),
                "\n".join(
                    [
                        "# Shelf",
                        "Two on one line: [ok](../exists.txt) and [nope](ghost.txt)",
                    ]
                )
                + "\n",
            )

            before = snapshot_tree(tmp)
            proc = self.run_script("check", tmp)
            after = snapshot_tree(tmp)

            self.assertEqual(proc.returncode, 3, proc.stdout + proc.stderr)
            self.assertEqual(before, after)
            self.assertIn("README.md:3: missing.txt", proc.stdout)
            self.assertIn("README.md:4: books/No%20Such%20Book.txt", proc.stdout)
            self.assertIn("README.md:5: images/missing%20pic.png", proc.stdout)
            self.assertIn("README.md:6: nowhere.md#part", proc.stdout)
            self.assertIn("README.md:7: ../../outside.txt", proc.stdout)
            self.assertIn("README.md:8: books/missing-ref.txt", proc.stdout)
            self.assertIn("books/shelf.md:2: ghost.txt", proc.stdout)
            self.assertNotIn("exists.txt", proc.stdout)
            self.assertNotIn("example.invalid", proc.stdout)
            self.assertIn("FAIL library-check: 7 missing relative link(s)", proc.stdout)

    def test_wrong_upper_or_lower_case_is_missing(self):
        with tempfile.TemporaryDirectory(prefix="libcheck-case-") as tmp:
            write_file(os.path.join(tmp, "Books", "Real.txt"), "ok\n")
            write_file(
                os.path.join(tmp, "README.md"),
                "[ok](Books/Real.txt)\n[file](Books/real.txt)\n[folder](books/Real.txt)\n[dir](Books/)\n[top](.)\n",
            )
            proc = self.run_script("check", tmp)
            self.assertEqual(proc.returncode, 3, proc.stdout + proc.stderr)
            self.assertIn("README.md:2: Books/real.txt", proc.stdout)
            self.assertIn("README.md:3: books/Real.txt", proc.stdout)
            self.assertIn("2 missing relative link(s)", proc.stdout)


if __name__ == "__main__":
    unittest.main()

# 20261226 Created in cooperation with Jeff, Antigravity CLI, and Gemini (pod gemini-clio).
# 20261226 Updated in cooperation with Jeff, Claude Code, and claude-opus-5-6 (pod linux). Upper and lower case must match, as on GitHub.
