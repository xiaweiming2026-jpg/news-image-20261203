#!/usr/bin/env python3
"""Sum up 3 December 2026's world news in one image.

Pure Python 3 standard library only. A hand-drawn 5x7 bitmap font and a
hand-rolled PNG encoder (zlib) render a 1024x1024 infographic of the
day's six biggest stories. No network, no external files, no Pillow.
Running the program twice writes byte-identical output.

Run:  python3 main.py
Writes: /output/entry.png
"""

import hashlib
import struct
import zlib
from pathlib import Path

W = 1024
H = 1024
OUT = Path("/output/entry.png")

# ------------------------------------------------------------------ font --
# Each glyph is 7 rows of 5 cells; '#' is ink, '.' is empty. Every glyph
# below was drawn by hand for this program. Advance is 6 cells per char.
FONT = {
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
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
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
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", "..#..", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    "&": (".###.", "#...#", "#...#", ".#.#.", "#..#.", "#.#..", ".##.#"),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    "=": (".....", ".....", ".###.", ".....", ".###.", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
}

# The font is uppercase only; anything unlisted renders as a blank.
for _ch, _g in FONT.items():
    assert len(_g) == 7 and all(len(_r) == 5 for _r in _g), _ch

# --------------------------------------------------------------- palette --
NAVY = (12, 20, 36)        # title bar and headline ink
NAVY_SOFT = (20, 33, 61)   # headline ink
SLATE = (51, 65, 85)       # summary ink
CREAM = (246, 241, 231)    # card background
GOLD = (217, 164, 65)      # date, rules, number badges
GOLD_LINE = (217, 164, 65)
WHITE = (255, 255, 255)
MIST = (148, 163, 184)     # subtitle
FOG = (203, 213, 225)      # sources footer

# ---------------------------------------------------------------- canvas --
def new_canvas():
    return bytearray(W * H * 3)


def fill(buf, x, y, w, h, rgb):
    """Fill an axis-aligned rectangle (clipped to the canvas)."""
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(rgb) * (x1 - x0)
    for yy in range(y0, y1):
        s = (yy * W + x0) * 3
        buf[s:s + len(row)] = row


def dot(buf, x, y, rgb):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = rgb


def disc(buf, cx, cy, r, rgb):
    """Filled circle, used for the story number badges."""
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                dot(buf, xx, yy, rgb)


# ------------------------------------------------------------------ text --
def text_w(text, scale):
    """Pixel width of text at a scale (trailing gap dropped)."""
    if not text:
        return 0
    return len(text) * 6 * scale - scale


def draw_text(buf, x, y, text, scale, rgb):
    """Draw text left-aligned; letters are upper-cased (font is caps)."""
    cx = x
    for ch in text:
        glyph = FONT.get(ch.upper(), FONT[" "])
        for r in range(7):
            row = glyph[r]
            for c in range(5):
                if row[c] == "#":
                    fill(buf, cx + c * scale, y + r * scale, scale, scale, rgb)
        cx += 6 * scale


def draw_centred(buf, cx, y, text, scale, rgb):
    draw_text(buf, cx - text_w(text, scale) // 2, y, text, scale, rgb)


def wrap(text, scale, max_w):
    """Greedy word wrap; returns a list of lines fitting max_w pixels."""
    lines = []
    cur = ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# --------------------------------------------------------------- stories --
# Facts as reported on 3 December 2026; wording is my own summary.
STORIES = [
    {
        "tag": "UKRAINE",
        "accent": (179, 39, 30),
        "headline": "RUSSIA STRIKES KYIV MALL, FOUR KILLED",
        "body": "A missile hit a shopping centre in Kyiv's Obolon district, "
                "injuring seven. It followed two days of heavier strikes "
                "across Ukraine.",
    },
    {
        "tag": "UNITED STATES",
        "accent": (29, 78, 216),
        "headline": "CONGRESS PASSES EPSTEIN FILES BILL",
        "body": "The Senate passed the bill unanimously and the House voted "
                "419-4. It orders the Justice Department to release the "
                "files within 30 days.",
    },
    {
        "tag": "SAUDI ARABIA",
        "accent": (15, 118, 110),
        "headline": "HOUTHI MISSILE DEBRIS HITS RIYADH",
        "body": "Four people were injured when debris from an intercepted "
                "Houthi missile fell on an office tower in Riyadh.",
    },
    {
        "tag": "WEST BANK",
        "accent": (126, 34, 206),
        "headline": "POPE CONDEMNS CHURCH ATTACKS",
        "body": "Pope Leo XIV called attacks on Christian sites racist and "
                "anti-Christian, after arson at a church in Taybeh and an "
                "attempted burning in Aboud.",
    },
    {
        "tag": "TECHNOLOGY",
        "accent": (194, 65, 12),
        "headline": "NVIDIA CHIEF FACES SENATE OVER CHINA CHIPS",
        "body": "Jensen Huang faced the Senate Banking Committee over claims "
                "that advanced AI chips reached China. He denies knowing of "
                "any diversion.",
    },
    {
        "tag": "SPACE",
        "accent": (21, 128, 61),
        "headline": "EUROPA CLIPPER SWINGS PAST EARTH",
        "body": "NASA's probe flew by at 20:14 UTC, about 2,000 miles up "
                "west of Africa, using Earth's gravity to speed toward "
                "Jupiter's moon Europa.",
    },
]

# --------------------------------------------------------------- layout --
TITLE_H = 176
GRID_TOP = 192
CARD_W = 472
CARD_H = 237
COL_GAP = 24
ROW_GAP = 18
MARGIN = 28


def draw_title_bar(buf):
    fill(buf, 0, 0, W, TITLE_H, NAVY)
    draw_centred(buf, W // 2, 26, "THE WORLD IN ONE DAY", 6, WHITE)
    draw_centred(buf, W // 2, 84, "THURSDAY, 3 DECEMBER 2026", 3, GOLD)
    draw_centred(buf, W // 2, 126, "SIX STORIES THAT MATTERED MOST", 2, MIST)
    fill(buf, 0, TITLE_H - 4, W, 4, GOLD_LINE)


def draw_card(buf, x, y, story, number):
    accent = story["accent"]
    fill(buf, x, y, CARD_W, CARD_H, CREAM)
    fill(buf, x, y, CARD_W, 6, accent)

    # Category tag, top left.
    tag = story["tag"]
    tag_w = text_w(tag, 2) + 24
    fill(buf, x + 18, y + 16, tag_w, 26, accent)
    draw_text(buf, x + 18 + 12, y + 16 + 6, tag, 2, WHITE)

    # Number badge, top right.
    bx, by = x + CARD_W - 32, y + 29
    disc(buf, bx, by, 15, GOLD)
    num = str(number)
    draw_text(buf, bx - text_w(num, 2) // 2, by - 7, num, 2, NAVY)

    # Headline, up to two lines.
    head_lines = wrap(story["headline"], 3, CARD_W - 36)
    hy = y + 56
    for i, line in enumerate(head_lines[:2]):
        draw_text(buf, x + 18, hy + i * 27, line, 3, NAVY_SOFT)

    # Short accent rule under the headline.
    ry = hy + len(head_lines[:2]) * 27 + 10
    fill(buf, x + 18, ry, 46, 4, accent)

    # Summary, up to five lines.
    body_lines = wrap(story["body"], 2, CARD_W - 36)
    byy = ry + 12
    for i, line in enumerate(body_lines[:5]):
        draw_text(buf, x + 18, byy + i * 19, line, 2, SLATE)


def draw_footer(buf):
    draw_centred(
        buf, W // 2, 966,
        "SOURCES: REUTERS - AP - BBC - AL JAZEERA - ARAB NEWS - NASA",
        2, FOG,
    )
    draw_centred(
        buf, W // 2, 992,
        "ALL STORIES FROM THE NEWS OF 3 DECEMBER 2026",
        2, GOLD,
    )


def render():
    buf = new_canvas()
    fill(buf, 0, 0, W, H, NAVY)
    draw_title_bar(buf)
    for idx, story in enumerate(STORIES):
        col = idx % 2
        row = idx // 2
        x = MARGIN + col * (CARD_W + COL_GAP)
        y = GRID_TOP + row * (CARD_H + ROW_GAP)
        draw_card(buf, x, y, story, idx + 1)
    draw_footer(buf)
    return buf


# ------------------------------------------------------------ png encode --
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(buf):
    raw = bytearray()
    for yy in range(H):
        raw.append(0)  # filter type 0 (none) for every scanline
        raw += buf[yy * W * 3:(yy + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    return png


def main():
    first = encode_png(render())
    second = encode_png(render())
    assert first == second, "render is not deterministic"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(first)
    print(f"Wrote {OUT} ({W}x{H}, {len(first)} bytes)")
    print(f"sha256: {hashlib.sha256(first).hexdigest()}")
    print("deterministic: True")


if __name__ == "__main__":
    main()
