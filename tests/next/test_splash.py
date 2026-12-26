import unittest

from PIL import Image, ImageDraw
from splash import is_splash


class FrameTests(unittest.TestCase):
    def test_incomplete_frames(self):
        for width, height in [(1280, 800), (1024, 768), (1920, 1080)]:
            with self.subTest(width=width, height=height):
                frame = Image.new("RGB", (width, height))
                self.assertFalse(is_splash(frame))
                draw = ImageDraw.Draw(frame)
                draw.rectangle((0, 0, width, height), fill=(8, 10, 15))
                self.assertFalse(is_splash(frame))
                for x, y in [(0.46, 0.24), (0.46, 0.48), (0.85, 0.93)]:
                    self.assertFalse(is_splash(frame))
                    draw.rectangle((width*x, height*y, width*(x+.08), height*(y+.03)),
                                   fill="white")
                self.assertTrue(is_splash(frame))
                draw.text((10, 10), "Booting...", fill="white")
                self.assertFalse(is_splash(frame))


if __name__ == "__main__":
    unittest.main()
