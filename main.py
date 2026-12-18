#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard (handwritten dec18 fix).

A stdlib-only PNG painter.  The scene is a close-up comedy beat that
must read at thumbnail size:

* a big monitor glowing with the gibberish the cat just typed;
* a chunky keyboard filling the bottom of the frame;
* a large orange cat sitting on the keys, one paw still planted on
  them, wearing the widest innocent "wasn't me" face we can draw:
  huge round eyes looking up and away, raised brows, tiny o mouth.

Pixels live in one bytearray of RGB triples.  Shapes are filled by
scanline helpers (rect, ellipse, thick line, triangle) so there is
no per-pixel Python loop over the whole 1024x1024 canvas except
inside shape bounding boxes.  The PNG is written by hand with zlib:
signature, IHDR, one IDAT of filter-0 scanlines, IEND.
"""
import os
import struct
import zlib
from pathlib import Path

W = 1024
H = 1024

# Palette: warm room, teal screen glow, orange cat.
WALL = (38, 34, 58)
WALL_LIGHT = (54, 48, 82)
DESK = (84, 56, 44)
DESK_EDGE = (64, 40, 32)
SCREEN = (16, 42, 52)
SCREEN_GLOW = (24, 74, 88)
GIBBERISH = (140, 255, 210)
GIBBERISH_DIM = (70, 190, 160)
MONITOR = (22, 22, 30)
KEYBOARD = (30, 30, 42)
KEY = (58, 58, 78)
KEY_TOP = (84, 84, 108)
KEY_HIT = (255, 196, 64)
FUR = (240, 140, 52)
FUR_DARK = (206, 104, 34)
FUR_LIGHT = (252, 196, 128)
CREAM = (255, 238, 214)
PINK = (244, 130, 150)
EYE_WHITE = (255, 255, 255)
PUPIL = (24, 20, 28)
NOSE = (214, 84, 104)
MOUTH = (120, 52, 60)
WHISKER = (255, 244, 224)


class Canvas:
    """A tiny RGB framebuffer with filled-shape helpers."""

    def __init__(self, width, height, background):
        self.width = width
        self.height = height
        self.pixels = bytearray(background * (width * height))

    def put(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i:i + 3] = bytes(colour)

    def rect(self, x0, y0, x1, y1, colour):
        """Filled axis-aligned rectangle, inclusive bounds."""
        x0 = max(0, x0)
        x1 = min(self.width - 1, x1)
        y0 = max(0, y0)
        y1 = min(self.height - 1, y1)
        if x1 < x0 or y1 < y0:
            return
        row = bytes(colour) * (x1 - x0 + 1)
        for y in range(y0, y1 + 1):
            i = (y * self.width + x0) * 3
            self.pixels[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, colour):
        """Filled ellipse by scanlines."""
        for dy in range(-ry, ry + 1):
            y = cy + dy
            if y < 0 or y >= self.height:
                continue
            span = int(rx * (1.0 - (dy / ry) ** 2) ** 0.5) if ry else rx
            self.rect(cx - span, y, cx + span, y, colour)

    def circle(self, cx, cy, radius, colour):
        self.ellipse(cx, cy, radius, radius, colour)

    def triangle(self, ax, ay, bx, by, cx, cy, colour):
        """Filled triangle via barycentric scan of its bounding box."""
        min_x = max(0, min(ax, bx, cx))
        max_x = min(self.width - 1, max(ax, bx, cx))
        min_y = max(0, min(ay, by, cy))
        max_y = min(self.height - 1, max(ay, by, cy))
        denom = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if denom == 0:
            return
        for y in range(min_y, max_y + 1):
            for x in range(min_x, max_x + 1):
                w1 = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / denom
                w2 = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / denom
                w3 = 1.0 - w1 - w2
                if w1 >= 0 and w2 >= 0 and w3 >= 0:
                    self.put(x, y, colour)

    def thick_line(self, x0, y0, x1, y1, thickness, colour):
        """A line drawn as overlapping discs along its length."""
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        radius = max(1, thickness // 2)
        for i in range(steps + 1):
            x = x0 + (x1 - x0) * i // steps
            y = y0 + (y1 - y0) * i // steps
            self.circle(x, y, radius, colour)

    def ring(self, cx, cy, radius, thickness, colour):
        """Circle outline: outer disc minus inner disc colour trick
        is avoided; draw discs along the circumference instead."""
        steps = max(24, radius * 6)
        for i in range(steps):
            angle = 6.283185307 * i / steps
            x = int(cx + radius * _cos(angle))
            y = int(cy + radius * _sin(angle))
            self.circle(x, y, max(1, thickness // 2), colour)


def _sin(angle):
    # Taylor-free small helper: use math via import inside to keep
    # the top of the file tidy.  (math is stdlib, always present.)
    import math
    return math.sin(angle)


def _cos(angle):
    import math
    return math.cos(angle)


def draw_room(canvas):
    canvas.rect(0, 0, W - 1, H - 1, WALL)
    # Soft light pool behind the monitor.
    canvas.ellipse(512, 330, 470, 300, WALL_LIGHT)
    # Desk surface across the bottom third.
    canvas.rect(0, 700, W - 1, H - 1, DESK)
    canvas.rect(0, 700, W - 1, 724, DESK_EDGE)


def draw_monitor(canvas):
    # Bezel and glowing screen.
    canvas.rect(120, 70, 904, 560, MONITOR)
    canvas.rect(148, 98, 876, 532, SCREEN)
    canvas.rect(148, 98, 876, 300, SCREEN_GLOW)
    # Stand.
    canvas.rect(462, 560, 562, 660, MONITOR)
    canvas.rect(360, 660, 664, 692, MONITOR)
    # Gibberish the cat typed: rows of glowing squiggle bars with
    # varying lengths, like a document of pure keyboard mash.
    rows = [
        (190, 150, 640), (190, 196, 520), (190, 242, 700),
        (190, 288, 430), (190, 334, 660), (190, 380, 560),
        (190, 426, 720), (190, 472, 380),
    ]
    for index, (x, y, length) in enumerate(rows):
        colour = GIBBERISH if index % 2 == 0 else GIBBERISH_DIM
        cursor = x
        end = min(x + length, 848)  # never spill past the screen
        segment = 0
        while cursor < end:
            seg_len = 26 + ((index * 37 + segment * 53) % 46)
            canvas.rect(cursor, y, min(end, cursor + seg_len), y + 16, colour)
            cursor += seg_len + 18
            segment += 1
    # A blinking cursor block after the last row.
    canvas.rect(592, 466, 622, 494, GIBBERISH)


def draw_keyboard(canvas):
    # Keyboard slab, slightly trapezoidal feel via layered rects.
    canvas.rect(60, 742, 964, 990, KEYBOARD)
    canvas.rect(60, 742, 964, 766, KEY_TOP)
    # Four rows of chunky keys.
    for row in range(4):
        y = 786 + row * 50
        offset = 18 if row % 2 else 0
        for col in range(13):
            x = 92 + offset + col * 66
            if x + 52 > 950:
                continue
            canvas.rect(x, y, x + 52, y + 36, KEY)
            canvas.rect(x, y, x + 52, y + 8, KEY_TOP)
    # Space bar.
    canvas.rect(330, 946, 700, 982, KEY)
    canvas.rect(330, 946, 700, 954, KEY_TOP)
    # The one key being pressed right now glows amber.
    canvas.rect(620, 836, 672, 872, KEY_HIT)


def draw_cat(canvas):
    # Tail curling up on the left, striped.
    canvas.thick_line(300, 860, 210, 700, 54, FUR)
    canvas.thick_line(232, 760, 196, 716, 56, FUR_DARK)
    canvas.thick_line(268, 812, 228, 772, 56, FUR_DARK)
    # Body: a big loaf sitting on the keyboard.
    canvas.ellipse(500, 790, 265, 190, FUR)
    canvas.ellipse(500, 830, 190, 130, FUR_LIGHT)
    # Haunch stripes.
    for i, y in enumerate((700, 748, 796)):
        canvas.thick_line(272, y, 340, y + 26, 20, FUR_DARK)
        canvas.thick_line(728, y, 660, y + 26, 20, FUR_DARK)
    # Ears behind the head.
    canvas.triangle(330, 470, 380, 300, 480, 420, FUR)
    canvas.triangle(670, 470, 620, 300, 520, 420, FUR)
    canvas.triangle(362, 440, 392, 348, 452, 414, PINK)
    canvas.triangle(638, 440, 608, 348, 548, 414, PINK)
    # Head: the star of the gag, big and round.
    canvas.ellipse(500, 540, 235, 205, FUR)
    canvas.ellipse(500, 610, 150, 105, CREAM)
    # Forehead stripes.
    for x in (440, 500, 560):
        canvas.thick_line(x, 356, x, 404, 18, FUR_DARK)
    # Raised innocent brows, high above the eyes.
    canvas.thick_line(352, 452, 442, 430, 16, FUR_DARK)
    canvas.thick_line(648, 452, 558, 430, 16, FUR_DARK)
    # Huge round eyes looking up and to the side: caught, denying.
    for cx in (408, 592):
        canvas.circle(cx, 528, 62, EYE_WHITE)
        canvas.circle(cx + 20, 504, 30, PUPIL)
        canvas.circle(cx + 30, 492, 11, EYE_WHITE)
    # Tiny nose and a small round "o" mouth.
    canvas.triangle(478, 596, 522, 596, 500, 622, NOSE)
    canvas.ring(500, 656, 24, 10, MOUTH)
    # Whiskers fanning out.
    for dy, tilt in ((-26, -34), (0, 0), (26, 34)):
        canvas.thick_line(368, 606 + dy, 196, 606 + dy + tilt, 7, WHISKER)
        canvas.thick_line(632, 606 + dy, 804, 606 + dy + tilt, 7, WHISKER)
    # Left paw tucked on the desk keys, right paw planted on the
    # glowing key: still mid-crime.
    canvas.ellipse(330, 930, 86, 52, FUR)
    canvas.ellipse(646, 892, 92, 58, FUR)
    for dx in (-44, 0, 44):
        canvas.thick_line(646 + dx, 856, 646 + dx, 884, 9, FUR_DARK)
        canvas.thick_line(330 + dx, 898, 330 + dx, 924, 9, FUR_DARK)
    canvas.ellipse(646, 916, 52, 26, PINK)


def render():
    canvas = Canvas(W, H, WALL)
    draw_room(canvas)
    draw_monitor(canvas)
    draw_keyboard(canvas)
    draw_cat(canvas)
    return canvas


def png_bytes(canvas):
    """Encode the framebuffer as a PNG with filter-0 scanlines."""
    raw = bytearray()
    stride = canvas.width * 3
    for y in range(canvas.height):
        raw.append(0)
        start = y * stride
        raw += canvas.pixels[start:start + stride]

    def chunk(kind, payload):
        body = kind + payload
        return (struct.pack(">I", len(payload)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    header = struct.pack(">IIBBBBB", canvas.width, canvas.height,
                         8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    data = png_bytes(render())
    if len(data) > 1024 * 1024:
        raise SystemExit(f"PNG too large: {len(data)} bytes")
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    target.write_bytes(data)
    print(f"wrote {target} ({len(data)} bytes, {W}x{H})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
