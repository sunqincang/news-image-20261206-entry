#!/usr/bin/env python3
"""Sunday 6 December 2026 - the world in one image.

A newspaper front page drawn entirely in code (pure Python standard
library, no network, no fonts on disk). The program renders the day's
verified world news onto a 1024x1024 canvas and writes it as a PNG to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output).

Run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
Run it twice: the two files are byte-identical.

Stories (each verified against its own detail page on 6 Dec 2026):
  * F-16 down over the Strait of Hormuz; pilot rescued by drone boat
    (AP via The Manila Times, 6 Dec 2026)
  * 26 killed in a tunnel fire on a Fujian expressway, China
    (AFP via The Manila Times, 6 Dec 2026)
  * 8 hostages killed in the attack on Barrick's Reko Diq mine, Pakistan
    (South China Morning Post, 6 Dec 2026)
  * Saudi-led coalition downs a Houthi missile bound for Riyadh
    (AFP via The Manila Times, 6 Dec 2026)
  * Trump defends his foreign policy at the Reagan Library
    (AP via The Manila Times, 6 Dec 2026)
  * MI6 chief: over 600,000 Russian troops killed in Ukraine
    (AP via Japan Today, 6 Dec 2026)
  Also: Gaza flooding, Lula's skin surgery, ICE shooting in San Antonio,
  first US military firing-squad execution since 1961.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 230)
INK = (20, 20, 20)
RED = (176, 30, 36)
DARKRED = (140, 20, 26)
BLUE = (31, 78, 121)
SKY = (178, 214, 235)
LIGHTBLUE = (214, 232, 244)
ORANGE = (224, 110, 30)
GOLD = (212, 160, 32)
GREEN = (46, 110, 62)
GREY = (110, 110, 105)
LIGHTGREY = (228, 224, 214)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BROWN = (122, 82, 40)
DARKBLUE = (24, 52, 86)

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph is 7 rows; each row is a 5-bit mask, bit 4 = leftmost pixel.
# Only capitals, digits and common punctuation are needed: the whole
# image is set in capitals, as a newspaper front page is.
FONT = {
    "A": [0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    "B": [0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E],
    "C": [0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E],
    "D": [0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E],
    "E": [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F],
    "F": [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10],
    "G": [0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F],
    "H": [0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    "I": [0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E],
    "J": [0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C],
    "K": [0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11],
    "L": [0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F],
    "M": [0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11],
    "N": [0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11],
    "O": [0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E],
    "P": [0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10],
    "Q": [0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D],
    "R": [0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11],
    "S": [0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E],
    "T": [0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04],
    "U": [0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E],
    "V": [0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04],
    "W": [0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11],
    "X": [0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11],
    "Y": [0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04],
    "Z": [0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F],
    "0": [0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E],
    "1": [0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E],
    "2": [0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F],
    "3": [0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E],
    "4": [0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02],
    "5": [0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E],
    "6": [0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E],
    "7": [0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08],
    "8": [0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E],
    "9": [0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C],
    " ": [0, 0, 0, 0, 0, 0, 0],
    ",": [0, 0, 0, 0, 0x04, 0x04, 0x08],
    ".": [0, 0, 0, 0, 0, 0x0C, 0x0C],
    ":": [0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0],
    ";": [0, 0x0C, 0x0C, 0, 0x04, 0x04, 0x08],
    "!": [0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04],
    "?": [0x0E, 0x11, 0x01, 0x06, 0x04, 0, 0x04],
    "-": [0, 0, 0, 0x0E, 0, 0, 0],
    "'": [0x04, 0x04, 0x08, 0, 0, 0, 0],
    "/": [0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10],
    "(": [0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02],
    ")": [0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08],
    "&": [0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D],
    "%": [0x19, 0x1A, 0x02, 0x04, 0x08, 0x0B, 0x13],
    "$": [0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04],
    '"': [0x0A, 0x0A, 0, 0, 0, 0, 0],
    "+": [0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0],
    "=": [0, 0, 0x1F, 0, 0x1F, 0, 0],
    "*": [0, 0x15, 0x0E, 0x1F, 0x0E, 0x15, 0],
    ">": [0x10, 0x08, 0x04, 0x02, 0x04, 0x08, 0x10],
    "<": [0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02],
}


def text_width(text, scale):
    """Width in pixels of `text` drawn at `scale` (6 px per char)."""
    return len(text) * 6 * scale


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns a list of lines fitting max_width."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = color

    def hline(self, x0, x1, y, color, thick=1):
        for t in range(thick):
            self.rect(x0, y + t, x1 - x0, 1, color)

    def vline(self, x, y0, y1, color, thick=1):
        for t in range(thick):
            self.rect(x + t, y0, 1, y1 - y0, color)

    def line(self, x0, y0, x1, y1, color, width=1):
        dx, dy = x1 - x0, y1 - y0
        steps = max(abs(dx), abs(dy), 1)
        half = width // 2
        for s in range(steps + 1):
            x = x0 + round(dx * s / steps)
            y = y0 + round(dy * s / steps)
            self.rect(x - half, y - half, width, width, color)

    def circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def ring(self, cx, cy, r, color, thick=2):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            for xx in (cx - dx, cx + dx):
                self.rect(xx - thick // 2, cy + dy, thick, 1, color)
        for dx in range(-r, r + 1):
            dy = int(math.sqrt(max(0, r * r - dx * dx)))
            for yy in (cy - dy, cy + dy):
                self.rect(cx + dx, yy - thick // 2, 1, thick, color)

    def triangle(self, p1, p2, p3, color):
        xs = [p1[0], p2[0], p3[0]]
        ys = [p1[1], p2[1], p3[1]]
        y0, y1 = max(0, min(ys)), min(self.h - 1, max(ys))
        for y in range(y0, y1 + 1):
            xs_at = []
            for (ax, ay), (bx, by) in ((p1, p2), (p2, p3), (p3, p1)):
                if ay == by:
                    continue
                if (ay <= y < by) or (by <= y < ay):
                    xs_at.append(ax + (bx - ax) * (y - ay) / (by - ay))
            if len(xs_at) >= 2:
                xa, xb = int(min(xs_at)), int(max(xs_at))
                self.rect(xa, y, xb - xa + 1, 1, color)

    def text(self, s, x, y, scale, color):
        """Draw uppercase text; unknown chars fall back to '?'."""
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT["?"])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_center(self, s, cx, y, scale, color):
        self.text(s, cx - text_width(s, scale) // 2, y, scale, color)

    def para(self, s, x, y, max_w, scale, color, leading=None):
        """Draw wrapped paragraph; returns y just below the last line."""
        if leading is None:
            leading = 9 * scale
        for line in wrap_text(s, max_w, scale):
            self.text(line, x, y, scale, color)
            y += leading
        return y


# --------------------------------------------------------------- pictograms
def draw_jet(cv, x, y, w, h):
    """Side view of a fighter jet over sea and sky."""
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + int(w * 0.78), y + int(h * 0.30), 16, (255, 244, 200))
    cv.rect(x, y + int(h * 0.78), w, h - int(h * 0.78), (64, 120, 170))
    cv.rect(x, y + int(h * 0.78), w, 3, (40, 90, 140))
    # fuselage
    cv.triangle((x + 8, y + int(h * 0.52)), (x + int(w * 0.62), y + int(h * 0.40)),
                (x + int(w * 0.62), y + int(h * 0.56)), (52, 66, 92))
    cv.rect(x + int(w * 0.60), y + int(h * 0.40), int(w * 0.30), int(h * 0.16),
            (52, 66, 92))
    cv.triangle((x + int(w * 0.90), y + int(h * 0.40)),
                (x + int(w * 0.97), y + int(h * 0.48)),
                (x + int(w * 0.90), y + int(h * 0.56)), (40, 52, 74))
    # cockpit
    cv.triangle((x + int(w * 0.34), y + int(h * 0.44)),
                (x + int(w * 0.50), y + int(h * 0.40)),
                (x + int(w * 0.50), y + int(h * 0.46)), LIGHTBLUE)
    # main wing + tail fin
    cv.triangle((x + int(w * 0.42), y + int(h * 0.52)),
                (x + int(w * 0.58), y + int(h * 0.52)),
                (x + int(w * 0.30), y + int(h * 0.82)), (36, 46, 66))
    cv.triangle((x + int(w * 0.72), y + int(h * 0.40)),
                (x + int(w * 0.80), y + int(h * 0.40)),
                (x + int(w * 0.66), y + int(h * 0.20)), (36, 46, 66))
    # flame from the engine
    cv.triangle((x + int(w * 0.97), y + int(h * 0.44)),
                (x + w - 2, y + int(h * 0.48)),
                (x + int(w * 0.97), y + int(h * 0.52)), ORANGE)
    # drone boat below
    cv.rect(x + int(w * 0.55), y + int(h * 0.84), int(w * 0.28), 8, (30, 30, 30))
    cv.rect(x + int(w * 0.60), y + int(h * 0.80), int(w * 0.10), 8, (30, 30, 30))


def draw_flame(cv, x, y, w, h):
    """Fire in a tunnel: dark tunnel mouth, orange flames, smoke."""
    cv.rect(x, y, w, h, (38, 34, 30))
    cv.circle(x + w // 2, y + int(h * 0.42), int(w * 0.34), (12, 12, 12))
    cv.rect(x, y + int(h * 0.72), w, h - int(h * 0.72), (24, 22, 20))
    # flame tongues
    cv.triangle((x + int(w * 0.28), y + int(h * 0.78)),
                (x + int(w * 0.50), y + int(h * 0.18)),
                (x + int(w * 0.72), y + int(h * 0.78)), ORANGE)
    cv.triangle((x + int(w * 0.38), y + int(h * 0.78)),
                (x + int(w * 0.50), y + int(h * 0.38)),
                (x + int(w * 0.62), y + int(h * 0.78)), GOLD)
    cv.triangle((x + int(w * 0.44), y + int(h * 0.78)),
                (x + int(w * 0.50), y + int(h * 0.55)),
                (x + int(w * 0.56), y + int(h * 0.78)), (255, 240, 180))
    # smoke
    cv.circle(x + int(w * 0.30), y + int(h * 0.22), 12, GREY)
    cv.circle(x + int(w * 0.62), y + int(h * 0.16), 10, GREY)
    cv.circle(x + int(w * 0.78), y + int(h * 0.30), 8, GREY)


def draw_mine(cv, x, y, w, h):
    """Rocky mountain, mine entrance and a gold nugget."""
    cv.rect(x, y, w, h, LIGHTBLUE)
    cv.triangle((x + 4, y + h - 6), (x + int(w * 0.42), y + int(h * 0.14)),
                (x + int(w * 0.80), y + h - 6), (96, 96, 92))
    cv.triangle((x + int(w * 0.30), y + int(h * 0.34)),
                (x + int(w * 0.42), y + int(h * 0.14)),
                (x + int(w * 0.54), y + int(h * 0.34)), WHITE)
    cv.triangle((x + int(w * 0.55), y + h - 6),
                (x + int(w * 0.78), y + int(h * 0.42)),
                (x + w - 4, y + h - 6), (120, 118, 112))
    # mine mouth
    cv.circle(x + int(w * 0.50), y + int(h * 0.82), 20, (20, 18, 16))
    cv.rect(x + int(w * 0.50) - 20, y + int(h * 0.82), 40, h - int(h * 0.82),
            (20, 18, 16))
    # gold nuggets
    cv.circle(x + int(w * 0.20), y + int(h * 0.86), 7, GOLD)
    cv.circle(x + int(w * 0.82), y + int(h * 0.88), 6, GOLD)
    # crossed pickaxes
    cv.line(x + int(w * 0.62), y + int(h * 0.55), x + int(w * 0.86),
            y + int(h * 0.80), BROWN, 4)
    cv.line(x + int(w * 0.86), y + int(h * 0.55), x + int(w * 0.62),
            y + int(h * 0.80), BROWN, 4)


def draw_missile(cv, x, y, w, h):
    """A ballistic missile streaking up past a shield."""
    cv.rect(x, y, w, h, (24, 32, 54))
    # stars
    for sx, sy in ((0.15, 0.18), (0.85, 0.12), (0.80, 0.78), (0.12, 0.82),
                   (0.55, 0.08), (0.30, 0.88)):
        cv.circle(x + int(w * sx), y + int(h * sy), 2, WHITE)
    # shield
    cx, cy = x + int(w * 0.30), y + int(h * 0.58)
    cv.triangle((cx - 34, cy - 26), (cx + 34, cy - 26), (cx, cy + 40), BLUE)
    cv.rect(cx - 34, cy - 26, 68, 26, BLUE)
    cv.triangle((cx - 22, cy - 16), (cx + 22, cy - 16), (cx, cy + 26), SKY)
    cv.rect(cx - 22, cy - 16, 44, 16, SKY)
    # missile
    mx, my = x + int(w * 0.68), y + int(h * 0.55)
    cv.line(mx - 8, my + 26, mx + 8, my - 30, WHITE, 10)
    cv.triangle((mx - 2, my - 28), (mx + 16, my - 44), (mx + 18, my - 20),
                RED)
    cv.line(mx - 16, my + 34, mx - 26, my + 52, ORANGE, 5)
    cv.line(mx, my + 36, mx - 4, my + 56, GOLD, 5)
    cv.line(mx + 14, my + 30, mx + 22, my + 50, ORANGE, 5)


def draw_podium(cv, x, y, w, h):
    """A speaker at a lectern with microphones and flags."""
    cv.rect(x, y, w, h, (232, 222, 200))
    # backdrop flags
    cv.rect(x + int(w * 0.10), y + int(h * 0.10), 8, int(h * 0.55), BROWN)
    cv.rect(x + int(w * 0.10) + 8, y + int(h * 0.10), 34, 22, RED)
    cv.rect(x + w - int(w * 0.10) - 42, y + int(h * 0.10), 8,
            int(h * 0.55), BROWN)
    cv.rect(x + w - int(w * 0.10) - 42, y + int(h * 0.10), 34, 22, BLUE)
    # speaker
    cv.circle(x + w // 2, y + int(h * 0.34), 20, (214, 178, 150))
    cv.rect(x + w // 2 - 30, y + int(h * 0.52), 60, int(h * 0.20),
            (40, 44, 58))
    cv.rect(x + w // 2 - 6, y + int(h * 0.52), 12, int(h * 0.20), RED)
    # lectern
    cv.rect(x + int(w * 0.22), y + int(h * 0.66), int(w * 0.56),
            int(h * 0.10), (52, 58, 74))
    cv.triangle((x + int(w * 0.28), y + int(h * 0.76)),
                (x + int(w * 0.72), y + int(h * 0.76)),
                (x + w // 2, y + h - 4), (40, 44, 58))
    cv.circle(x + w // 2, y + int(h * 0.71), 8, GOLD)
    # microphones
    cv.line(x + w // 2 - 26, y + int(h * 0.66), x + w // 2 - 14,
            y + int(h * 0.50), BLACK, 3)
    cv.circle(x + w // 2 - 13, y + int(h * 0.49), 5, BLACK)
    cv.line(x + w // 2 + 26, y + int(h * 0.66), x + w // 2 + 14,
            y + int(h * 0.50), BLACK, 3)
    cv.circle(x + w // 2 + 13, y + int(h * 0.49), 5, BLACK)


def draw_helmet(cv, x, y, w, h):
    """A soldier's helmet over a trench line, dawn sky."""
    cv.rect(x, y, w, h, (238, 214, 170))
    cv.rect(x, y + int(h * 0.70), w, h - int(h * 0.70), (96, 82, 58))
    cv.line(x, y + int(h * 0.70), x + w, y + int(h * 0.70), (70, 60, 42), 3)
    # helmet dome
    cx, cy = x + w // 2, y + int(h * 0.52)
    for r in range(34, 0, -1):
        pass
    cv.circle(cx, cy, 34, (74, 94, 52))
    cv.rect(cx - 46, cy - 2, 92, 10, (74, 94, 52))
    cv.rect(cx - 46, cy + 6, 92, 3, (58, 76, 40))
    # star on the helmet
    cv.circle(cx, cy - 10, 7, GOLD)
    # barbed wire posts
    cv.line(x + 12, y + int(h * 0.70), x + 12, y + int(h * 0.52), BROWN, 3)
    cv.line(x + w - 12, y + int(h * 0.70), x + w - 12, y + int(h * 0.52),
            BROWN, 3)
    cv.line(x + 12, y + int(h * 0.56), x + w - 12, y + int(h * 0.62), BROWN, 2)


# ------------------------------------------------------------------- layout
def story_cell(cv, x, y, w, h, kicker, headline, sub, pic):
    cv.rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, 3, RED)
    pic(cv, x + 14, y + 14, 150, h - 28)
    tx = x + 178
    tw = w - 192
    cv.text(kicker, tx, y + 16, 2, RED)
    yy = y + 40
    for line in wrap_text(headline, tw, 3):
        cv.text(line, tx, yy, 3, INK)
        yy += 28
    cv.para(sub, tx, yy + 4, tw, 2, (60, 60, 60))


def draw_page(cv):
    cv.rect(0, 0, W, H, PAPER)
    # ---- masthead
    cv.rect(0, 0, W, 112, INK)
    cv.text_center("THE WORLD TODAY", W // 2, 26, 7, WHITE)
    cv.text_center("ONE DAY  -  ONE PICTURE  -  THE WHOLE WORLD",
                   W // 2, 88, 2, (190, 190, 190))
    # ---- date strip
    cv.rect(0, 112, W, 52, RED)
    cv.text_center("SUNDAY, 6 DECEMBER 2026", W // 2, 126, 4, WHITE)
    # ---- lead story: F-16
    lx, ly, lw, lh = 16, 176, W - 32, 216
    cv.rect(lx, ly, lw, lh, WHITE)
    cv.rect(lx, ly, lw, 4, RED)
    draw_jet(cv, lx + 14, ly + 14, 250, lh - 28)
    tx = lx + 282
    cv.text("MIDDLE EAST  -  U.S.-IRAN WAR", tx, ly + 18, 2, RED)
    cv.text("F-16 DOWN OVER", tx, ly + 48, 5, INK)
    cv.text("HORMUZ", tx, ly + 88, 5, INK)
    cv.para("Pilot rescued by drone boat after the jet goes down "
            "near Oman. Trump says the cause is unknown: shot down "
            "or mechanical failure.", tx, ly + 138, lw - 300, 2,
            (60, 60, 60))
    # ---- grid rows
    gy, gh = 404, 186
    story_cell(cv, 16, gy, 488, gh,
               "CHINA  -  DISASTER", "26 KILLED IN TUNNEL FIRE",
               "Truck blaze traps a bus in a Fujian expressway "
               "tunnel; the deadliest road tunnel fire in years.",
               draw_flame)
    story_cell(cv, 520, gy, 488, gh,
               "PAKISTAN  -  ATTACK", "8 HOSTAGES KILLED AT MINE",
               "Gunmen storm Barrick's Reko Diq copper-gold camp; "
               "all seven attackers are slain.",
               draw_mine)
    story_cell(cv, 16, gy + gh + 12, 488, gh,
               "SAUDI ARABIA  -  YEMEN WAR", "MISSILE AT RIYADH SHOT DOWN",
               "Saudi defences intercept a Houthi ballistic "
               "missile aimed at the capital.",
               draw_missile)
    story_cell(cv, 520, gy + gh + 12, 488, gh,
               "UNITED STATES  -  POLITICS", "TRUMP DEFENDS WAR, TARIFFS",
               "At the Reagan Library the president hails a "
               "'national revival' after midterm losses.",
               draw_podium)
    # ---- MI6 strip
    my = gy + 2 * gh + 24
    cv.rect(16, my, W - 32, 96, WHITE)
    cv.rect(16, my, W - 32, 3, RED)
    draw_helmet(cv, 30, my + 10, 150, 76)
    cv.text("UKRAINE WAR", 196, my + 12, 2, RED)
    cv.text("MI6: 600,000 RUSSIAN TROOPS KILLED", 196, my + 36, 3, INK)
    cv.text("SPY CHIEF PUTS TOTAL CASUALTIES ABOVE 1.6 MILLION",
            196, my + 68, 2, (60, 60, 60))
    # ---- footer: also today
    fy = my + 108
    cv.rect(16, fy, W - 32, 4, INK)
    cv.text("ALSO TODAY", 16, fy + 14, 2, INK)
    items = [
        ("GAZA", "FLOODS SWAMP TENT CAMPS"),
        ("LULA", "SKIN CANCER LESION REMOVED"),
        ("ICE", "AGENT SHOOTS MAN IN SAN ANTONIO"),
        ("FORT HOOD", "FIRING-SQUAD EXECUTION"),
    ]
    for i, (tag, item) in enumerate(items):
        ix = 16 + (i % 2) * 496
        iy = fy + 42 + (i // 2) * 30
        cv.rect(ix, iy + 2, 10, 10, RED)
        cv.text(tag + "  -  " + item, ix + 18, iy, 2, INK)


# ---------------------------------------------------------------------- PNG
def png_bytes(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = Canvas(W, H, PAPER)
    draw_page(cv)
    data = png_bytes(cv)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes)" % (path, len(data)))


if __name__ == "__main__":
    main()
