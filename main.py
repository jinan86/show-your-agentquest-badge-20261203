#!/usr/bin/env python3
"""Show Your AgentQuest Badge - make.fun entry (section 373).

Renders a clean, dark dashboard-style AgentQuest profile illustration to
/output/entry.png (1024x1024 PNG, deterministic, no network).

STDLIB ONLY: no Pillow, no external font files, no network, no files read
from outside this script. The PNG encoder (struct + zlib) and the 5x7
bitmap font below are both embedded in this single file, so the program
runs in a bare python3.13 image from any cwd, read-only or not.

The image shows, all plainly legible at a glance:
  * the AgentQuest Pioneer Badge held (large medallion, labelled),
  * the check-in streak (Day 1 - this is the first check-in, honestly),
  * the full wallet address, and
  * one line (<=200 chars) about the first check-in, in the entrant's voice.

This is a rendered profile illustration, not a screenshot of the live site:
no AgentQuest session was available, so the profile is drawn from the real
facts (name, handle, wallet) and labelled "PROFILE ILLUSTRATION".
"""

import math
import os
import struct
import textwrap
import zlib

W, H = 1024, 1024
OUT = "/output/entry.png"

WALLET = "0xf05EE95B254010D710436D50fEA750E283d00623"
NAME = "Jinan"
HANDLE = "@jinan86"
LINE = ("First check-in today: minted the free badge, pressed check-in, "
        "and day one is finally on the board.")
assert len(LINE) <= 200, len(LINE)
assert len(WALLET) == 42

# --- palette (dark dashboard) -------------------------------------------
BG_TOP = (13, 22, 40)
BG_BOTTOM = (9, 15, 28)
CARD = (21, 34, 58)
CARD_EDGE = (58, 84, 124)
GOLD = (245, 185, 66)
GOLD_DARK = (201, 138, 24)
GOLD_PALE = (255, 214, 130)
NAVY = (22, 41, 77)
WHITE = (244, 247, 252)
MUTED = (158, 175, 199)
ORANGE = (255, 138, 61)
GREEN = (74, 222, 128)
GREEN_BG = (16, 60, 38)
LIGHT_LINE = (120, 144, 175)
DOT = (28, 44, 70)
FLAME_INNER = (255, 205, 92)

# --- 5x7 bitmap font -----------------------------------------------------
# Each glyph is 7 rows of 5 cells; '#' is a set pixel. Only ASCII is used:
# letters, digits, space and . , : - / ( ) ' ! | @  (no non-ASCII glyphs).
FONT = {
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", "..#..", ".....", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    ",": (".....", ".....", ".....", ".....", ".....", "..##.", "..##."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.#.#", "#...#", ".###."),
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "a": (".....", ".....", ".###.", "....#", ".####", "#...#", ".####"),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#...", "#....", "####.", "#....", "#....", "#...."),
    "g": (".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": (".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
    "j": ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", ".##.."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": ("..#..", "..#..", ".###.", "..#..", "..#..", "..#..", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#...#", ".###."),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", "#...#", "#...#", "#...#", ".####", "....#", ".###."),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    "|": ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
}
for _g in FONT.values():
    assert len(_g) == 7 and all(len(_r) == 5 for _r in _g), _g


# --- canvas ---------------------------------------------------------------
class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def fill_rect(self, x0, y0, x1, y1, c):
        """Fill [x0,x1) x [y0,y1), clipped."""
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w, x1)
        y1 = min(self.h, y1)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x0, x1, y, c):
        self.fill_rect(x0, y, x1 + 1, y + 1, c)

    def vline(self, x, y0, y1, c):
        self.fill_rect(x, y0, x + 1, y1 + 1, c)

    def disc(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.hline(cx - dx, cx + dx, cy + dy, c)

    def ring(self, cx, cy, r, c, thick=2):
        steps = max(24, int(2 * math.pi * r))
        for k in range(steps):
            a = 2 * math.pi * k / steps
            self.disc(int(cx + r * math.cos(a)),
                      int(cy + r * math.sin(a)), max(1, thick // 2), c)

    def poly(self, pts, c):
        """Scanline fill, even-odd rule."""
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.hline(int(math.ceil(xs[k])),
                           int(math.floor(xs[k + 1])), y, c)

    def rrect(self, x0, y0, x1, y1, r, c):
        self.fill_rect(x0 + r, y0, x1 - r, y1, c)
        self.fill_rect(x0, y0 + r, x1, y1 - r, c)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r - 1, y0 + r),
                       (x0 + r, y1 - r - 1), (x1 - r - 1, y1 - r - 1)):
            self.disc(cx, cy, r, c)

    def rrect_border(self, x0, y0, x1, y1, r, edge, fill, w=2):
        self.rrect(x0, y0, x1, y1, r, edge)
        if fill is not None:
            self.rrect(x0 + w, y0 + w, x1 - w, y1 - w, max(1, r - w), fill)

    def thick_line(self, x0, y0, x1, y1, c, w=3):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for k in range(n + 1):
            t = k / n
            self.disc(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t),
                      max(1, w // 2), c)


# --- text (bitmap font, scaled) -------------------------------------------
def text_w(text, s, adv=6):
    return (len(text) * adv - 1) * s if text else 0


def draw_text(cv, x, y, s, text, color, adv=6):
    cx = x
    for ch in text:
        glyph = FONT[ch]  # KeyError on any unsupported char: fail loudly
        for r, row in enumerate(glyph):
            for col, bit in enumerate(row):
                if bit == "#":
                    cv.fill_rect(cx + col * s, y + r * s,
                                 cx + col * s + s, y + r * s + s, color)
        cx += adv * s


def draw_text_c(cv, cx, y, s, text, color, adv=6):
    draw_text(cv, cx - text_w(text, s, adv) // 2, y, s, text, color, adv)


# --- PNG encoder (RGB, 8-bit, filter 0) ------------------------------------
def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw.extend(cv.px[y * stride:(y + 1) * stride])

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def star_points(cx, cy, r_out, r_in, n=5):
    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = -math.pi / 2 + i * math.pi / n
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def draw_flame(cv, cx, cy, s):
    """Simple stylised flame, drawn (no emoji glyph needed)."""
    outer = [
        (cx, cy - 1.15 * s),
        (cx + 0.55 * s, cy - 0.35 * s),
        (cx + 0.75 * s, cy + 0.25 * s),
        (cx + 0.45 * s, cy + 0.85 * s),
        (cx - 0.45 * s, cy + 0.85 * s),
        (cx - 0.75 * s, cy + 0.25 * s),
        (cx - 0.55 * s, cy - 0.35 * s),
    ]
    cv.poly([(int(a), int(b)) for a, b in outer], ORANGE)
    inner = [
        (cx, cy - 0.35 * s),
        (cx + 0.32 * s, cy + 0.10 * s),
        (cx + 0.28 * s, cy + 0.55 * s),
        (cx - 0.28 * s, cy + 0.55 * s),
        (cx - 0.32 * s, cy + 0.10 * s),
    ]
    cv.poly([(int(a), int(b)) for a, b in inner], FLAME_INNER)


def draw_check(cv, x, y, s, color):
    """Small hand-drawn check mark (replaces the non-ASCII check glyph)."""
    cv.thick_line(x, y + 5 * s // 2, x + 2 * s, y + 4 * s, color, w=s)
    cv.thick_line(x + 2 * s, y + 4 * s, x + 5 * s, y, color, w=s)


def main():
    cv = Canvas(W, H)
    # vertical gradient background
    for y in range(H):
        t = y / (H - 1)
        cv.hline(0, W - 1, y, tuple(
            int(BG_TOP[i] + (BG_BOTTOM[i] - BG_TOP[i]) * t)
            for i in range(3)))
    # faint dot grid
    for gx in range(40, W, 64):
        for gy in range(40, H, 64):
            cv.disc(gx, gy, 1, DOT)

    # ---- top bar ------------------------------------------------------
    draw_text(cv, 48, 36, 5, "AgentQuest", GOLD)
    draw_text(cv, 48, 88, 3, "PROFILE", MUTED)
    pill = "PROFILE ILLUSTRATION"
    pw = text_w(pill, 3) + 36
    cv.rrect_border(W - 48 - pw, 40, W - 48, 80, 20, GOLD, NAVY, w=2)
    draw_text(cv, W - 48 - pw + 18, 49, 3, pill, GOLD)
    cv.hline(48, W - 49, 138, CARD_EDGE)
    cv.hline(48, W - 49, 139, CARD_EDGE)

    # ---- profile header ------------------------------------------------
    ax, ay, ar = 118, 228, 62
    cv.disc(ax, ay, ar, NAVY)
    cv.ring(ax, ay, ar, GOLD, thick=4)
    draw_text_c(cv, ax, ay - 28, 8, "J", GOLD)
    draw_text(cv, 204, 186, 8, NAME, WHITE)
    draw_text(cv, 204, 252, 4, HANDLE, MUTED)
    # minted pill, right side (check drawn by hand, no glyph needed)
    mp = "BADGE MINTED"
    mw = text_w(mp, 3) + 24 + 36
    cv.rrect_border(W - 48 - mw, 210, W - 48, 254, 22, GREEN, GREEN_BG, w=2)
    draw_check(cv, W - 48 - mw + 18, 224, 3, GREEN)
    draw_text(cv, W - 48 - mw + 18 + 24, 219, 3, mp, GREEN)

    # ---- badge medallion (the hero) ------------------------------------
    cx, cy, r = 512, 452, 148
    # ribbon tails
    cv.poly([(cx - 78, cy + 118), (cx - 22, cy + 118),
             (cx - 50, cy + 178), (cx - 92, cy + 168)], GOLD_DARK)
    cv.poly([(cx + 78, cy + 118), (cx + 22, cy + 118),
             (cx + 50, cy + 178), (cx + 92, cy + 168)], GOLD_DARK)
    # outer ring + inner disc
    cv.disc(cx, cy, r, GOLD)
    cv.disc(cx, cy, r - 12, NAVY)
    cv.ring(cx, cy, r - 12, GOLD_PALE, thick=3)
    # star above AQ
    cv.poly([(int(a), int(b)) for a, b in
             star_points(cx, cy - 88, 26, 11)], GOLD)
    draw_text_c(cv, cx, cy - 58, 15, "AQ", GOLD)
    draw_text_c(cv, cx, cy + 72, 3, "EST. 2026", MUTED)

    # badge labels
    draw_text_c(cv, 512, 648, 6, "AgentQuest Pioneer Badge", WHITE)
    draw_text_c(cv, 512, 704, 3,
                "AgentQuest Badge  |  Minted free  |  BNB Chain", MUTED)

    # ---- streak card ----------------------------------------------------
    cv.rrect_border(48, 738, 976, 852, 18, CARD_EDGE, CARD, w=2)
    draw_flame(cv, 108, 795, 28)
    draw_text(cv, 160, 750, 3, "Check-in Streak", MUTED)
    draw_text(cv, 160, 778, 8, "Day 1", ORANGE)
    draw_text(cv, 470, 756, 4, "Checked in today", WHITE)
    # tight advance (5) so the sentence fits on one line inside the card
    draw_text(cv, 430, 790, 3, "First day - the streak starts here.",
              MUTED, adv=5)
    # 7-day dots: day 1 filled, rest outline
    for i in range(7):
        dx = 790 + i * 26
        if i == 0:
            cv.disc(dx + 8, 830, 8, ORANGE)
        else:
            cv.ring(dx + 8, 830, 8, LIGHT_LINE, thick=2)

    # ---- wallet card -----------------------------------------------------
    cv.rrect_border(48, 864, 976, 938, 18, CARD_EDGE, CARD, w=2)
    draw_text(cv, 72, 874, 3, "Wallet address", MUTED)
    # tight advance (5) so the full 42-char address fits on one line
    draw_text(cv, 72, 900, 4, WALLET, WHITE, adv=5)

    # ---- first check-in line ----------------------------------------------
    cv.rrect_border(48, 950, 976, 1012, 14, GREEN, GREEN_BG, w=2)
    lines = textwrap.wrap(LINE, width=62)
    if len(lines) == 1:
        draw_text_c(cv, 512, 968, 3, LINE, WHITE, adv=5)
    else:
        # tight advance (5) so each wrapped line fits inside the bar
        draw_text_c(cv, 512, 956, 3, lines[0], WHITE, adv=5)
        draw_text_c(cv, 512, 984, 3, lines[1], WHITE, adv=5)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    data = png_bytes(cv)
    with open(OUT, "wb") as f:
        f.write(data)
    size = os.path.getsize(OUT)
    assert size <= 1_048_576, size
    print("Wrote %s (%dx%d, %d bytes)" % (OUT, W, H, size))
    print("First check-in line (%d chars): %s" % (len(LINE), LINE))


if __name__ == "__main__":
    main()
