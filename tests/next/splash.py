"""Recognize the existing Plymouth frame, independently of boot speed."""
from PIL import Image


def is_splash(image):
    # Only QEMU host-side tests depend on Pillow. Avoid a hash tied to one
    # framebuffer size, font rasterizer or antialiasing implementation.
    gray = image.convert("L")
    w, h = gray.size
    if w < 640 or h < 480:
        return False
    # Nearly uniform dark background, no firmware banner or console text.
    background = gray.getpixel((0, 0))
    if not 4 <= background <= 24:
        return False
    histogram = gray.histogram()
    if sum(histogram[background-3:background+4]) < w*h*0.93:
        return False
    ink = gray.point(lambda value: 255 if value >= 100 else 0)
    for rect, minimum in [
        ((0.32, 0.12, 0.68, 0.42), 0.0004),  # orbital logo
        ((0.29, 0.42, 0.71, 0.60), 0.001),   # centered title
        ((0.70, 0.88, 1.00, 1.00), 0.0001),  # CEZBYTE
    ]:
        left, top, right, bottom = rect
        box = (int(left*w), int(top*h), int(right*w), int(bottom*h))
        if ink.crop(box).histogram()[255] < w*h*minimum:
            return False
        ink.paste(0, box)
    return ink.getbbox() is None


def verify(path):
    with Image.open(path) as frame:
        return is_splash(frame)
