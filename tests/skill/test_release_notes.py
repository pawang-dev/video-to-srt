import subprocess
import unittest

import _setup

SCRIPT = _setup.ROOT / "scripts" / "release-notes.sh"


def notes(version):
    return subprocess.run(["bash", str(SCRIPT), version], capture_output=True, text=True, cwd=_setup.ROOT)


import os
import tempfile
from pathlib import Path


class ReleaseNotes(unittest.TestCase):
    def test_stops_at_the_next_section_and_skips_earlier_ones(self):
        cl = Path(tempfile.mkdtemp()) / "CHANGELOG.md"
        cl.write_text("# Changelog\n\n## [Unreleased]\n- u\n\n## [1.1.0] - d\n- b\n\n## [1.0.0] - d\n- a\n", encoding="utf-8")
        r = subprocess.run(["bash", str(SCRIPT), "1.1.0"], capture_output=True, text=True,
                           env={**os.environ, "CHANGELOG": str(cl)})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("- b", r.stdout)
        self.assertNotIn("- a", r.stdout)
        self.assertNotIn("- u", r.stdout)

    def test_extracts_the_requested_section_only(self):
        r = notes("0.1.0")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("video-to-srt", r.stdout)
        self.assertNotIn("## [", r.stdout)  # no headings of neighbouring sections

    def test_leading_v_is_accepted(self):
        self.assertEqual(notes("v0.1.0").stdout, notes("0.1.0").stdout)

    def test_unknown_version_fails(self):
        r = notes("9.9.9")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("no CHANGELOG.md section", r.stderr)


if __name__ == "__main__":
    unittest.main()
