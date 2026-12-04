#!/usr/bin/env python3
"""The World in One Day -- Friday 4 December 2026.

Draws a one-page newspaper front page summing up six world news stories
of Friday 4 December 2026 as a 1024x1024 PNG.

Pure standard library only: no Pillow, no system fonts. Text is drawn with
a hand-built 5x7 bitmap font and the PNG is encoded by hand (zlib + CRC).
The program is fully deterministic: same bytes on every run, no network,
no clock, no randomness.
"""

import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------------------
# 5x7 bitmap font. Each glyph is 7 rows; each row is a 5-bit integer,
# most significant bit = leftmost pixel.
# ---------------------------------------------------------------------------
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
    ".": (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    ",": (0x00, 0x00, 0x00, 0x00, 0x0C, 0x04, 0x08),
    "-": (0x00, 0x00, 0x00, 0x0E, 0x00, 0x00, 0x00),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    "/": (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "%": (0x19, 0x1A, 0x02, 0x04, 0x08, 0x0B, 0x13),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "+": (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    "=": (0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00),
    '"': (0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00, 0x00),
    ";": (0x00, 0x0C, 0x00, 0x0C, 0x04, 0x08, 0x00),
    ":": (0x00, 0x0C, 0x00, 0x00, 0x0C, 0x00, 0x00),
}

_NORMALIZE = {
    "\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"',
    "\u2014": "-", "\u2013": "-", "\u00e9": "E", "\u00e7": "C",
    "\u00fc": "U", "\u00f6": "O", "\u00e4": "A",
}


def normalize(text):
    out = []
    for ch in text.upper():
        ch = _NORMALIZE.get(ch, ch)
        out.append(ch if ch in FONT else " ")
    return "".join(out)


# ---------------------------------------------------------------------------
# Canvas
# ---------------------------------------------------------------------------
W, H = 1024, 1024
PAPER = (248, 244, 233)
INK = (20, 20, 20)
RED = (163, 31, 31)
GREY = (110, 105, 92)


class Canvas:
    def __init__(self):
        self.px = bytearray(PAPER * W * H)

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def text(self, x, y, s, scale, color):
        s = normalize(s)
        cx = x
        for ch in s:
            glyph = FONT[ch]
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        for dy in range(scale):
                            for dx in range(scale):
                                self.set(cx + col * scale + dx,
                                         y + row * scale + dy, color)
            cx += 6 * scale
        return cx

    def text_width(self, s, scale):
        return len(normalize(s)) * 6 * scale - scale

    def text_centered(self, y, s, scale, color, cx=W // 2):
        w = self.text_width(s, scale)
        return self.text(cx - w // 2, y, s, scale, color)

    def wrap(self, s, scale, max_w):
        """Word-wrap normalized text to lines fitting max_w pixels."""
        words = normalize(s).split(" ")
        lines, cur = [], ""
        for word in words:
            trial = (cur + " " + word).strip()
            if self.text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def paragraph(self, x, y, s, scale, max_w, color, leading=None):
        lh = leading if leading is not None else 7 * scale + 4
        for line in self.wrap(s, scale, max_w):
            self.text(x, y, line, scale, color)
            y += lh
        return y


# ---------------------------------------------------------------------------
# PNG encoder (hand-written, deterministic)
# ---------------------------------------------------------------------------
def png_bytes(canvas):
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += canvas.px[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


# ---------------------------------------------------------------------------
# The day's news -- Friday 4 December 2026
# ---------------------------------------------------------------------------
STORIES = [
    {
        "num": "01", "kicker": "INDIA",
        "headline": "PARLIAMENT PASSES WOMEN'S RESERVATION AND DELIMITATION BILLS",
        "body": ("Both houses pass three bills paving the way for reserved seats "
                 "for women in legislatures, redraw constituency boundaries and "
                 "update union territory laws. The house adjourns sine die after "
                 "a special session."),
    },
    {
        "num": "02", "kicker": "UNITED STATES",
        "headline": "NVIDIA CHIEF GRILLED IN SENATE OVER AI CHIPS REACHING CHINA",
        "body": ("Jensen Huang faces a bruising public hearing as senators press "
                 "him on reports that advanced AI chips were smuggled into China "
                 "despite export controls."),
    },
    {
        "num": "03", "kicker": "CLIMATE",
        "headline": "STRONGEST EL NINO ON RECORD SET TO PEAK",
        "body": ("The United Nations warns the most powerful El Nino ever recorded "
                 "will peak in December and January, threatening floods, drought "
                 "and food shortages worldwide."),
    },
    {
        "num": "04", "kicker": "TURKEY",
        "headline": "MAGNITUDE 5.5 QUAKE SHAKES CENTRAL TURKEY",
        "body": ("A magnitude 5.5 earthquake strikes Corum province, rattling "
                 "homes across the region. Disaster officials begin damage checks."),
    },
    {
        "num": "05", "kicker": "CANADA",
        "headline": "CARNEY ABANDONS 2030 CLIMATE TARGET",
        "body": ("Prime Minister Mark Carney drops Canada's 2030 emissions target "
                 "as his major projects bill advances, a sharp turn in the "
                 "country's climate policy."),
    },
    {
        "num": "06", "kicker": "AFRICA",
        "headline": "UN SEEKS $2.8BN AS FAMINE RISK GROWS",
        "body": ("The United Nations appeals for $2.8 billion to fight hunger in "
                 "the Horn of Africa, where the Secretary-General warns famine "
                 "and malnutrition are spreading."),
    },
]


def draw_story(cv, x, y, w, story, head_scale, body_scale):
    """Draw one story block; returns the y just below it."""
    # red number badge
    cv.rect(x, y, 40, 40, RED)
    cv.text(x + 40 // 2 - cv.text_width(story["num"], 2) // 2, y + 13,
            story["num"], 2, PAPER)
    # kicker
    cv.text(x + 52, y + 4, story["kicker"], 2, RED)
    cv.hline(x + 52, y + 26, w - 52, RED, 2)
    y += 52
    # headline
    y = cv.paragraph(x, y, story["headline"], head_scale, w, INK,
                     leading=7 * head_scale + 5)
    y += 6
    # body
    y = cv.paragraph(x, y, story["body"], body_scale, w, INK,
                     leading=7 * body_scale + 5)
    return y


def main():
    cv = Canvas()
    M = 36                      # margin
    CW = W - 2 * M              # content width = 952

    # --- masthead ------------------------------------------------------
    y = 34
    cv.text_centered(y, "THE WORLD IN ONE DAY", 5, INK)
    y += 7 * 5 + 12
    cv.hline(M, y, CW, RED, 4)
    y += 14
    cv.text_centered(y, "FRIDAY, 4 DECEMBER 2026", 2, RED)
    y += 7 * 2 + 8
    cv.text_centered(y, "SIX STORIES THAT DEFINED THE DAY", 2, GREY)
    y += 7 * 2 + 12
    cv.hline(M, y, CW, INK, 2)
    y += 16

    # --- lead story, full width ----------------------------------------
    y = draw_story(cv, M, y, CW, STORIES[0], head_scale=3, body_scale=2)
    y += 14
    cv.hline(M, y, CW, INK, 2)
    y += 18

    # --- row of two ------------------------------------------------------
    gap = 24
    col_w = (CW - gap) // 2
    y2 = y
    end1 = draw_story(cv, M, y, col_w, STORIES[1], 2, 2)
    end2 = draw_story(cv, M + col_w + gap, y, col_w, STORIES[2], 2, 2)
    y = max(end1, end2) + 14
    cv.hline(M, y, CW, INK, 2)
    y += 18

    # --- row of three ------------------------------------------------------
    gap3 = 24
    col3 = (CW - 2 * gap3) // 3
    ends = []
    for i, story in enumerate(STORIES[3:]):
        ends.append(draw_story(cv, M + i * (col3 + gap3), y, col3,
                               story, 2, 2))
    y = max(ends) + 16
    cv.hline(M, y, CW, INK, 2)
    y += 16
    # --- the day in numbers: fill the page foot with story-derived stats --
    cv.text(M, y, "THE DAY IN NUMBERS", 2, RED)
    y += 7 * 2 + 10
    stats = [
        ("5.5", "MAGNITUDE OF THE QUAKE IN CENTRAL TURKEY"),
        ("$2.8BN", "UN APPEAL TO FIGHT HUNGER IN THE HORN OF AFRICA"),
        ("2030", "CANADA DROPS ITS 2030 CLIMATE TARGET"),
    ]
    for i, (num, cap) in enumerate(stats):
        sx = M + i * (col3 + gap3)
        cv.text(sx, y, num, 3, RED)
        cv.paragraph(sx, y + 7 * 3 + 6, cap, 2, col3, INK,
                     leading=7 * 2 + 5)
    y += 7 * 3 + 6 + 2 * (7 * 2 + 5)
    y += 16
    cv.hline(M, y, CW, INK, 2)
    y += 12
    cv.text_centered(y, "SIX STORIES FROM FRIDAY 4 DECEMBER 2026", 2, GREY)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes(cv))
    print("wrote", path)


if __name__ == "__main__":
    main()
