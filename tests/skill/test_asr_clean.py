import unittest

import _setup  # noqa: F401

try:
    import asr_probe
except ImportError:  # numpy missing: skip
    asr_probe = None


@unittest.skipUnless(asr_probe, "needs numpy")
class CleanNoise(unittest.TestCase):
    def test_strips_music_markers_and_stage_directions(self):
        self.assertEqual(asr_probe.clean("[MUSIC] Hello (upbeat music) ♪ world *clap*", False), "Hello world")

    def test_marker_only_output_becomes_empty(self):
        self.assertEqual(asr_probe.clean("(speaking in foreign language)", False), "")
        self.assertEqual(asr_probe.clean("[MUSIC PLAYING]", False), "")

    def test_raw_keeps_everything(self):
        self.assertEqual(asr_probe.clean("[MUSIC] hi", True), "[MUSIC] hi")


if __name__ == "__main__":
    unittest.main()
