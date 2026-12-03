#!/usr/bin/env python3
"""Show Your AgentQuest Badge — make.fun entry (§373).

Renders a clean, dark dashboard-style AgentQuest profile illustration to
/output/entry.png (1024x1024 PNG, deterministic, no network, stdlib + PIL).

The image shows, all plainly legible at a glance:
  * the AgentQuest Pioneer Badge held (large medallion, labelled),
  * the check-in streak (Day 1 — this is the first check-in, honestly),
  * the full wallet address, and
  * one line (<=200 chars) about the first check-in, in the entrant's voice.

This is a rendered profile illustration, not a screenshot of the live site:
no AgentQuest session was available, so the profile is drawn from the real
facts (name, handle, wallet) and labelled "Profile illustration".
"""

import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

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
NAVY = (22, 41, 77)
WHITE = (244, 247, 252)
MUTED = (158, 175, 199)
ORANGE = (255, 138, 61)
GREEN = (74, 222, 128)
LIGHT_LINE = (120, 144, 175)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_TITLE = font("DejaVuSans-Bold.ttf", 40)
F_NAME = font("DejaVuSans-Bold.ttf", 56)
F_HANDLE = font("DejaVuSans.ttf", 30)
F_BADGE_NAME = font("DejaVuSans-Bold.ttf", 46)
F_BADGE_SUB = font("DejaVuSans.ttf", 27)
F_LABEL = font("DejaVuSans-Bold.ttf", 26)
F_LABEL_SM = font("DejaVuSans-Bold.ttf", 24)
F_STREAK_BIG = font("DejaVuSans-Bold.ttf", 66)
F_STREAK_SUB = font("DejaVuSans.ttf", 27)
F_WALLET = font("DejaVuSansMono-Bold.ttf", 29)
F_LINE = font("DejaVuSans.ttf", 28)
F_FOOT = font("DejaVuSans.ttf", 23)
F_PILL = font("DejaVuSans-Bold.ttf", 22)
F_AQ = font("DejaVuSans-Bold.ttf", 108)


def star_points(cx, cy, r_out, r_in, n=5):
    import math
    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = -math.pi / 2 + i * math.pi / n
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def draw_flame(d, cx, cy, s):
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
    d.polygon(outer, fill=ORANGE)
    inner = [
        (cx, cy - 0.35 * s),
        (cx + 0.32 * s, cy + 0.10 * s),
        (cx + 0.28 * s, cy + 0.55 * s),
        (cx - 0.28 * s, cy + 0.55 * s),
        (cx - 0.32 * s, cy + 0.10 * s),
    ]
    d.polygon(inner, fill=(255, 205, 92))


def main():
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    # vertical gradient background
    for y in range(H):
        t = y / (H - 1)
        d.line([(0, y), (W, y)],
               fill=tuple(int(BG_TOP[i] + (BG_BOTTOM[i] - BG_TOP[i]) * t)
                          for i in range(3)))
    # faint dot grid
    for gx in range(40, W, 64):
        for gy in range(40, H, 64):
            d.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=(28, 44, 70))

    # ---- top bar ------------------------------------------------------
    d.text((48, 36), "AgentQuest", font=F_TITLE, fill=GOLD)
    d.text((48, 88), "PROFILE", font=F_PILL, fill=MUTED)
    pill = "PROFILE ILLUSTRATION"
    pw = d.textlength(pill, font=F_PILL) + 36
    d.rounded_rectangle([W - 48 - pw, 40, W - 48, 40 + 40], radius=20,
                        outline=GOLD, width=2)
    d.text((W - 48 - pw + 18, 48), pill, font=F_PILL, fill=GOLD)
    d.line([(48, 138), (W - 48, 138)], fill=CARD_EDGE, width=2)

    # ---- profile header ------------------------------------------------
    # avatar circle
    ax, ay, ar = 118, 228, 62
    d.ellipse([ax - ar, ay - ar, ax + ar, ay + ar], fill=NAVY,
              outline=GOLD, width=4)
    jt = "J"
    d.text((ax - d.textlength(jt, font=F_NAME) / 2, ay - 40), jt,
           font=F_NAME, fill=GOLD)
    d.text((204, 186), NAME, font=F_NAME, fill=WHITE)
    d.text((204, 252), HANDLE, font=F_HANDLE, fill=MUTED)
    # minted pill, right side
    mp = "✓ BADGE MINTED"
    mw = d.textlength(mp, font=F_PILL) + 36
    d.rounded_rectangle([W - 48 - mw, 210, W - 48, 210 + 44], radius=22,
                        fill=(16, 60, 38), outline=GREEN, width=2)
    d.text((W - 48 - mw + 18, 219), mp, font=F_PILL, fill=GREEN)

    # ---- badge medallion (the hero) ------------------------------------
    cx, cy, r = 512, 452, 148
    # ribbon tails
    d.polygon([(cx - 78, cy + 118), (cx - 22, cy + 118),
               (cx - 50, cy + 178), (cx - 92, cy + 168)], fill=GOLD_DARK)
    d.polygon([(cx + 78, cy + 118), (cx + 22, cy + 118),
               (cx + 50, cy + 178), (cx + 92, cy + 168)], fill=GOLD_DARK)
    # outer ring + inner disc
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD)
    d.ellipse([cx - r + 12, cy - r + 12, cx + r - 12, cy + r - 12],
              fill=NAVY, outline=(255, 214, 130), width=3)
    d.ellipse([cx - r + 30, cy - r + 30, cx + r - 30, cy + r - 30],
              outline=GOLD, width=2)
    # star above AQ
    d.polygon(star_points(cx, cy - 78, 30, 13), fill=GOLD)
    aq = "AQ"
    d.text((cx - d.textlength(aq, font=F_AQ) / 2, cy - 58), aq,
           font=F_AQ, fill=GOLD)
    d.text((cx - d.textlength("EST. 2026", font=F_PILL) / 2, cy + 72),
           "EST. 2026", font=F_PILL, fill=MUTED)

    # badge labels
    bn = "AgentQuest Pioneer Badge"
    d.text((512 - d.textlength(bn, font=F_BADGE_NAME) / 2, 648), bn,
           font=F_BADGE_NAME, fill=WHITE)
    bs = "AgentQuest Badge  •  Minted free  •  BNB Chain"
    d.text((512 - d.textlength(bs, font=F_BADGE_SUB) / 2, 704), bs,
           font=F_BADGE_SUB, fill=MUTED)

    # ---- streak card ----------------------------------------------------
    d.rounded_rectangle([48, 738, 976, 852], radius=18, fill=CARD,
                        outline=CARD_EDGE, width=2)
    draw_flame(d, 108, 795, 28)
    d.text((160, 750), "Check-in Streak", font=F_LABEL, fill=MUTED)
    d.text((160, 778), "Day 1", font=F_STREAK_BIG, fill=ORANGE)
    d.text((430, 756), "Checked in today", font=F_STREAK_SUB, fill=WHITE)
    d.text((430, 790), "First day — the streak starts here.",
           font=F_STREAK_SUB, fill=MUTED)
    # 7-day dots: day 1 filled, rest outline
    for i in range(7):
        dx = 790 + i * 26
        if i == 0:
            d.ellipse([dx, 822, dx + 16, 838], fill=ORANGE)
        else:
            d.ellipse([dx, 822, dx + 16, 838], outline=LIGHT_LINE, width=2)

    # ---- wallet card -----------------------------------------------------
    d.rounded_rectangle([48, 864, 976, 938], radius=18, fill=CARD,
                        outline=CARD_EDGE, width=2)
    d.text((72, 874), "Wallet address", font=F_LABEL, fill=MUTED)
    d.text((72, 900), WALLET, font=F_WALLET, fill=WHITE)

    # ---- first check-in line ----------------------------------------------
    d.rounded_rectangle([48, 950, 976, 1012], radius=14,
                        fill=(16, 60, 38), outline=GREEN, width=2)
    lines = textwrap.wrap(LINE, width=62)
    # single centred line if it fits on one visual line at this size, else two
    if len(lines) == 1:
        d.text((512 - d.textlength(LINE, font=F_LINE) / 2, 968), LINE,
               font=F_LINE, fill=WHITE)
    else:
        d.text((512 - d.textlength(lines[0], font=F_LINE) / 2, 956),
               lines[0], font=F_LINE, fill=WHITE)
        d.text((512 - d.textlength(lines[1], font=F_LINE) / 2, 984),
               lines[1], font=F_LINE, fill=WHITE)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT, "PNG")
    size = os.path.getsize(OUT)
    assert size <= 1_048_576, size
    print(f"Wrote {OUT} ({W}x{H}, {size} bytes)")
    print(f"First check-in line ({len(LINE)} chars): {LINE}")


if __name__ == "__main__":
    main()
