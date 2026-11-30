import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import _setup
import build_srt

SCRIPT = _setup.SCRIPTS / "build_srt.py"


def cue(s, e, t="Hello"):
    return {"start": s, "end": e, "text": t}


class Check(unittest.TestCase):
    def problems(self, cues, **kw):
        return build_srt.check(cues, **kw)

    def test_clean_cues_have_no_problems(self):
        self.assertEqual(self.problems([cue(0, 2), cue(2.1, 4)]), [])

    def test_overlap_is_reported_unless_allowed(self):
        cues = [cue(0, 3), cue(2, 4)]
        self.assertTrue(any("overlaps" in p for p in self.problems(cues)))
        self.assertEqual(self.problems(cues, allow_overlap=True), [])

    def test_end_before_start(self):
        self.assertTrue(any("end <= start" in p for p in self.problems([cue(2, 2)])))

    def test_too_short_too_long_and_fast(self):
        self.assertTrue(any("very short" in p for p in self.problems([cue(0, 0.2)])))
        self.assertTrue(any("very long" in p for p in self.problems([cue(0, 12)])))
        self.assertTrue(any("reading speed" in p for p in self.problems([cue(0, 1, "x" * 40)])))

    def test_long_line(self):
        self.assertTrue(any("longer than 60" in p for p in self.problems([cue(0, 6, "y" * 61)])))


class FileRoundtrip(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="srt_"))

    def test_write_sorts_and_numbers_cues(self):
        out = self.dir / "a.srt"
        build_srt.write_srt([cue(5, 6, "second"), cue(1, 2, "first")], out)
        text = out.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("1\n00:00:01,000 --> 00:00:02,000\nfirst\n"))
        self.assertIn("2\n00:00:05,000 --> 00:00:06,000\nsecond\n", text)

    def test_read_keeps_multiline_text_accents_and_bom(self):
        p = self.dir / "b.srt"
        p.write_text("\ufeff1\n00:00:01,500 --> 00:00:03,000\nMañana por la mañana,\nla extraña araña.\n\n", encoding="utf-8")
        cues = build_srt.read_srt(p)
        self.assertEqual(len(cues), 1)
        self.assertEqual(cues[0]["start"], 1.5)
        self.assertEqual(cues[0]["text"], "Mañana por la mañana,\nla extraña araña.")

    def test_cli_parse_build_check(self):
        src = self.dir / "c.srt"
        build_srt.write_srt([cue(0, 2, "one"), cue(2.5, 4, "two")], src)
        js, out = self.dir / "c.json", self.dir / "c2.srt"
        run = lambda *a: subprocess.run([sys.executable, str(SCRIPT), *a], capture_output=True, text=True)
        self.assertEqual(run("parse", str(src), "-o", str(js)).returncode, 0)
        self.assertEqual(len(json.loads(js.read_text(encoding="utf-8"))), 2)
        self.assertEqual(run("build", str(js), "-o", str(out)).returncode, 0)
        self.assertEqual(out.read_text(encoding="utf-8"), src.read_text(encoding="utf-8"))
        checked = run("check", str(out))
        self.assertEqual(checked.returncode, 0)
        self.assertIn("0 warning(s)", checked.stdout)

    def test_build_accepts_string_times(self):
        js, out = self.dir / "d.json", self.dir / "d.srt"
        js.write_text(json.dumps([{"start": "0:01.0", "end": "00:00:03,000", "text": "x"}]), encoding="utf-8")
        r = subprocess.run([sys.executable, str(SCRIPT), "build", str(js), "-o", str(out)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("00:00:01,000 --> 00:00:03,000", out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
