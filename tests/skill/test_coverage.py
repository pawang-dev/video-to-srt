import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import _setup

try:
    import numpy as np
    import soundfile as sf
except ImportError:  # optional heavy deps: the test is skipped, not failed
    np = sf = None

import build_srt

SCRIPT = _setup.SCRIPTS / "coverage.py"


@unittest.skipUnless(np and sf and shutil.which("ffmpeg"), "needs numpy, soundfile and ffmpeg")
class Coverage(unittest.TestCase):
    """Synthetic audio: tone 0-2 s, silence 2-4 s, tone 4-6 s. Only the first tone gets a subtitle."""

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="cov_"))
        sr = 16000
        t = np.arange(sr * 2) / sr
        tone = (0.3 * np.sin(2 * np.pi * 220 * t)).astype("float32")
        audio = np.concatenate([tone, np.zeros(sr * 2, "float32"), tone])
        cls.wav = cls.dir / "tones.wav"
        sf.write(cls.wav, audio, sr)

    def run_cov(self, cues):
        srt = self.dir / "t.srt"
        build_srt.write_srt(cues, srt)
        r = subprocess.run([sys.executable, str(SCRIPT), str(self.wav), str(srt)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_reports_the_uncovered_tone_only(self):
        out = self.run_cov([{"start": 0.0, "end": 2.0, "text": "first"}])
        self.assertIn("0:04.0 - 0:06.0", out)
        self.assertNotIn("0:00.0", out)  # the covered tone is not reported

    def test_full_coverage_reports_none(self):
        out = self.run_cov([{"start": 0.0, "end": 2.0, "text": "a"}, {"start": 4.0, "end": 6.0, "text": "b"}])
        self.assertIn("none", out)


if __name__ == "__main__":
    unittest.main()
