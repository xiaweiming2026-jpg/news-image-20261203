#!/usr/bin/env python3
"""Sum up 3 December 2026's world news in one image.

Pure Python 3 standard library only: no Pillow, no matplotlib, no
network access, no external files. Text is drawn with a small 5x7
bitmap font embedded below, and the PNG is encoded by hand with
zlib (deterministic: running the program twice produces identical
bytes). The program writes /output/entry.png (1024x1024, <= 1 MiB).

Run:  python3 main.py
"""

import hashlib
import struct
import zlib
from pathlib import Path

W = 1024
H = 1024
OUT = Path("/output/entry.png")

# ---------------------------------------------------------------- font --
# 5x7 bitmap font, one 5-character row per line, 7 lines per glyph.
# Only upper-case text is rendered, so only that set is needed.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
}

# ------------------------------------------------------------- stories --
# The six stories below are the news of Thursday 3 December 2026,
# summarised from Reuters, AP, BBC, Al Jazeera, Arab News and NASA
# reporting in that day's news cycle (see README.md for sources).
STORIES = [
    {
        "tag": "UKRAINE",
        "colour": (176, 38, 38),
        "title": "RUSSIA STRIKES KYIV MALL, FOUR KILLED",
        "body": "A MISSILE HIT A SHOPPING CENTRE IN KYIV'S OBOLON DISTRICT, INJURING SEVEN. IT FOLLOWED TWO DAYS OF HEAVIER STRIKES ACROSS UKRAINE.",
    },
    {
        "tag": "UNITED STATES",
        "colour": (30, 64, 175),
        "title": "CONGRESS PASSES EPSTEIN FILES BILL",
        "body": "THE SENATE PASSED THE BILL UNANIMOUSLY AND THE HOUSE VOTED 419-4. IT ORDERS THE JUSTICE DEPARTMENT TO RELEASE THE FILES WITHIN 30 DAYS.",
    },
    {
        "tag": "SAUDI ARABIA",
        "colour": (13, 110, 110),
        "title": "HOUTHI MISSILE DEBRIS HITS RIYADH",
        "body": "FOUR PEOPLE WERE INJURED WHEN DEBRIS FROM AN INTERCEPTED HOUTHI MISSILE FELL ON AN OFFICE TOWER IN RIYADH.",
    },
    {
        "tag": "WEST BANK",
        "colour": (109, 40, 217),
        "title": "POPE CONDEMNS CHURCH ATTACKS",
        "body": "POPE LEO XIV CALLED ATTACKS ON CHRISTIAN SITES RACIST AND ANTI-CHRISTIAN, AFTER ARSON AT A CHURCH IN TAYBEH AND AN ATTEMPTED BURNING IN ABOUD.",
    },
    {
        "tag": "TECHNOLOGY",
        "colour": (180, 83, 9),
        "title": "NVIDIA CHIEF FACES SENATE OVER CHINA CHIPS",
        "body": "JENSEN HUANG FACED THE SENATE BANKING COMMITTEE OVER CLAIMS THAT ADVANCED AI CHIPS REACHED CHINA. HE DENIES KNOWING OF ANY DIVERSION.",
    },
    {
        "tag": "SPACE",
        "colour": (21, 101, 52),
        "title": "EUROPA CLIPPER SWINGS PAST EARTH",
        "body": "NASA'S PROBE FLEW BY AT 20:14 UTC, ABOUT 2,000 MILES UP WEST OF AFRICA, USING EARTH'S GRAVITY TO SPEED TOWARD JUPITER'S MOON EUROPA.",
    },
]

# -------------------------------------------------------------- canvas --
BG = (11, 18, 32)
GOLD = (212, 175, 55)
CARD = (247, 245, 238)
INK = (17, 24, 39)
MUTED = (71, 85, 105)
LIGHT = (226, 232, 240)
WHITE = (255, 255, 255)


def new_canvas():
    return bytearray([BG[0], BG[1], BG[2]] * (W * H))


def rect(px, x, y, w, h, colour):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            px[i], px[i + 1], px[i + 2] = colour


def disc(px, cx, cy, r, colour):
    for dy in range(-r, r + 1):
        dx = int((r * r - dy * dy) ** 0.5)
        rect(px, cx - dx, cy + dy, 2 * dx + 1, 1, colour)


def text_width(text, scale):
    return len(text) * 6 * scale - scale if text else 0


def draw_text(px, x, y, text, scale, colour):
    text = text.upper()
    for ci, ch in enumerate(text):
        glyph = FONT.get(ch, FONT["?"])
        ox = x + ci * 6 * scale
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    rect(px, ox + col * scale, y + row * scale, scale, scale, colour)
    return text_width(text, scale)


def draw_centred(px, cx, y, text, scale, colour):
    draw_text(px, cx - text_width(text, scale) // 2, y, text, scale, colour)


def wrap(text, scale, max_w):
    lines, line = [], ""
    for word in text.split():
        trial = word if not line else line + " " + word
        if text_width(trial, scale) <= max_w:
            line = trial
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


# ----------------------------------------------------------------- png ---
def _chunk(kind, data):
    return (
        struct.pack(">I", len(data))
        + kind
        + data
        + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    )


def encode_png(px):
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none, on every scanline
        raw += px[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _chunk(b"IHDR", ihdr)
        + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + _chunk(b"IEND", b"")
    )


# --------------------------------------------------------------- image --
def build():
    px = new_canvas()
    # Header.
    rect(px, 0, 0, W, 196, BG)
    rect(px, 0, 196, W, 4, GOLD)
    draw_centred(px, W // 2, 34, "THE WORLD IN ONE DAY", 6, WHITE)
    draw_centred(px, W // 2, 100, "THURSDAY, 3 DECEMBER 2026", 3, GOLD)
    draw_centred(px, W // 2, 146, "SIX STORIES THAT MATTERED MOST", 2, LIGHT)
    # Cards: 2 columns x 3 rows.
    margin, gap = 28, 16
    top, bottom = 216, 950
    cw = (W - 2 * margin - gap) // 2
    ch = (bottom - top - 2 * gap) // 3
    for i, story in enumerate(STORIES):
        cx = margin + (i % 2) * (cw + gap)
        cy = top + (i // 2) * (ch + gap)
        rect(px, cx, cy, cw, ch, CARD)
        rect(px, cx, cy, cw, 6, story["colour"])
        # Tag chip.
        tag = story["tag"]
        tw = text_width(tag, 2) + 24
        rect(px, cx + 20, cy + 22, tw, 28, story["colour"])
        draw_text(px, cx + 32, cy + 30, tag, 2, WHITE)
        # Story number in a gold disc.
        disc(px, cx + cw - 44, cy + 36, 17, GOLD)
        draw_text(px, cx + cw - 50, cy + 29, str(i + 1), 2, INK)
        # Headline, up to 2 lines.
        title_lines = wrap(story["title"], 3, cw - 40)[:2]
        ty = cy + 66
        for line in title_lines:
            draw_text(px, cx + 20, ty, line, 3, INK)
            ty += 28
        rect(px, cx + 20, ty + 2, 56, 4, story["colour"])
        # Summary, up to 5 lines.
        body_lines = wrap(story["body"], 2, cw - 40)[:5]
        by = ty + 18
        for line in body_lines:
            draw_text(px, cx + 20, by, line, 2, MUTED)
            by += 19
    # Footer.
    draw_centred(px, W // 2, 968, "SOURCES: REUTERS - AP - BBC - AL JAZEERA - ARAB NEWS - NASA", 2, LIGHT)
    draw_centred(px, W // 2, 992, "ALL STORIES FROM THE NEWS OF 3 DECEMBER 2026", 2, GOLD)
    return encode_png(px)


def main():
    data = build()
    assert build() == data, "output must be deterministic"
    assert len(data) <= 1024 * 1024, "output must be at most 1 MiB"
    try:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_bytes(data)
        path = OUT
    except OSError:
        path = Path("entry.png")
        path.write_bytes(data)
    print(f"Wrote {path} ({W}x{H}, {len(data)} bytes)")
    print("sha256:", hashlib.sha256(data).hexdigest())
    print("deterministic: True")
    return path


if __name__ == "__main__":
    main()
