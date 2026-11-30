import shutil
import unittest

import _setup  # noqa: F401

try:
    from PIL import Image, ImageDraw, ImageFont
    import ocr_frames
except ImportError:  # numpy/pillow missing: skip
    Image = None


def render(text, fg, bg, size=(640, 140)):
    im = Image.new("RGB", size, bg)
    try:
        font = ImageFont.load_default(size=56)
    except TypeError:  # older Pillow: bitmap font, enlarge instead
        font = ImageFont.load_default()
    ImageDraw.Draw(im).text((20, 30), text, fill=fg, font=font)
    return im


@unittest.skipUnless(Image, "needs pillow and numpy")
class Prepare(unittest.TestCase):
    """Deterministic tests of the preprocessing (no tesseract needed)."""

    def out(self, im, polarity="auto"):
        import numpy as np
        return np.asarray(ocr_frames.prepare_for_ocr(im, polarity))

    def test_light_text_on_dark_is_inverted_to_dark_on_light(self):
        self.assertGreater(self.out(render("HELLO WORLD", (255, 255, 255), (0, 0, 0))).mean(), 128)

    def test_dark_text_on_light_is_left_alone(self):
        self.assertGreater(self.out(render("HELLO WORLD", (0, 0, 0), (255, 255, 255))).mean(), 128)

    def test_low_contrast_is_stretched_to_full_range(self):
        out = self.out(render("HELLO WORLD", (200, 200, 200), (45, 48, 54)))
        self.assertEqual(int(out.min()), 0)

    def test_flat_image_gives_none(self):
        self.assertIsNone(ocr_frames.prepare_for_ocr(Image.new("RGB", (200, 80), (0, 0, 0))))


@unittest.skipUnless(Image and shutil.which("tesseract"), "needs pillow and tesseract (eng)")
class OcrPolarity(unittest.TestCase):
    """Regression tests for the lessons in references/lessons.md (light-on-dark text, low contrast)."""

    def read(self, im):
        return ocr_frames.ocr_image(im, "eng", "6", "auto").upper()

    def test_dark_text_on_light_background(self):
        self.assertIn("HELLO", self.read(render("HELLO WORLD", (0, 0, 0), (255, 255, 255))))

    def test_white_text_on_black(self):
        self.assertIn("HELLO", self.read(render("HELLO WORLD", (255, 255, 255), (0, 0, 0))))

    def test_grey_text_on_dark_bubble_needs_autocontrast(self):
        self.assertIn("HELLO", self.read(render("HELLO WORLD", (200, 200, 200), (45, 48, 54))))

    def test_flat_image_returns_empty(self):
        self.assertEqual(ocr_frames.ocr_image(Image.new("RGB", (200, 80), (0, 0, 0)), "eng", "6", "auto"), "")


if __name__ == "__main__":
    unittest.main()
