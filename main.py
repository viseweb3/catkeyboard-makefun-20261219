# SPDX-License-Identifier: MIT
"""Deny Everything: the cat on the keyboard.

One-frame gag, drawn with the standard library only: a huge orange
tabby sits squarely on the keyboard, one paw still planted on the
glowing ENTER key, eyes wide and sliding sideways in denial, while
the monitor behind it shows the gibberish it typed and a cheerful
"EMAIL SENT TO BOSS" toast. Everything reads at thumbnail size:
cat, keyboard, paw on Enter, sent email.
"""

import math
import os
import struct
import zlib

S = 1024
INK = (38, 34, 44)
WALL = (44, 62, 84)
WALL_LT = (58, 80, 104)
DESK = (122, 84, 56)
DESK_DK = (96, 64, 42)
SCREEN = (16, 26, 34)
GLOW = (120, 255, 170)
GLOW_DIM = (52, 140, 96)
FRAME = (24, 26, 34)
KEY = (226, 230, 238)
KEY_DK = (172, 180, 196)
BOARD = (52, 56, 72)
ENTER = (232, 64, 64)
FUR = (238, 150, 62)
FUR_DK = (206, 112, 40)
FUR_LT = (252, 206, 150)
CREAM = (255, 244, 224)
PINK = (240, 140, 150)
WHITE = (255, 255, 255)

px = bytearray(S * S * 3)


def row(y, x0, x1, c):
    if 0 <= y < S:
        x0, x1 = max(0, int(x0)), min(S - 1, int(x1))
        if x1 >= x0:
            i = (y * S + x0) * 3
            px[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, c):
    for y in range(int(y0), int(y1) + 1):
        row(y, x0, x1, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) <= 1:
            dx = rx * math.sqrt(1 - t * t)
            row(y, cx - dx, cx + dx, c)


def disc(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def ring(cx, cy, rx, ry, w, c):
    n = max(64, int(2 * math.pi * max(rx, ry)))
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        disc(cx + rx * math.cos(a), cy + ry * math.sin(a), w / 2, c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            row(y, xs[i], xs[i + 1], c)


def stroke(x0, y0, x1, y1, w, c):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2))
    for i in range(steps + 1):
        t = i / steps
        disc(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, c)


def arc(cx, cy, rx, ry, a0, a1, w, c):
    steps = max(24, int(abs(a1 - a0) * max(rx, ry)))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        disc(cx + rx * math.cos(a), cy + ry * math.sin(a), w / 2, c)


def rrect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        disc(cx, cy, r, c)


# 5x7 bitmap glyphs for the few words the gag needs.
FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "B": "11110 10001 10001 11110 10001 10001 11110",
    "D": "11100 10010 10001 10001 10001 10010 11100",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01110 10001 10000 10111 10001 10001 01111",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "01110 00100 00100 00100 00100 00100 01110",
    "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "W": "10001 10001 10001 10101 10101 11011 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100",
    ";": "00000 00100 00100 00000 00100 00100 01000",
    "?": "01110 10001 00001 00110 00100 00000 00100",
    "!": "00100 00100 00100 00100 00100 00000 00100",
    "C": "01110 10001 10000 10000 10000 10001 01110",
    "Q": "01110 10001 10001 10001 10101 10010 01101",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 10001 10001 01010 00100",
    "X": "10001 01010 00100 00100 00100 01010 10001",
    "Z": "11111 00001 00010 00100 01000 10000 11111",
    " ": "00000 00000 00000 00000 00000 00000 00000",
}


def text(x, y, s, scale, c):
    for ch in s:
        glyph = FONT[ch].split()
        for r in range(7):
            for col in range(5):
                if glyph[r][col] == "1":
                    rect(x + col * scale, y + r * scale,
                         x + (col + 1) * scale - 1, y + (r + 1) * scale - 1, c)
        x += 6 * scale
    return x


def scene():
    rect(0, 0, S - 1, 760, WALL)
    rect(0, 0, S - 1, 120, WALL_LT)
    rect(0, 760, S - 1, S - 1, DESK)
    for y in (820, 900, 980):
        stroke(0, y, S, y, 4, DESK_DK)


def monitor():
    # Stand and frame, upper half, wide enough to read at thumbnail.
    rect(472, 560, 552, 700, FRAME)
    ellipse(512, 712, 150, 26, FRAME)
    rrect(72, 56, 952, 584, 26, FRAME)
    rrect(100, 84, 924, 556, 14, SCREEN)
    # The gibberish the cat typed, glowing green, biggest line first,
    # kept right of the speech bubble and above the cat's head.
    text(420, 110, "ASDFGHJK;", 10, GLOW)
    text(420, 216, "QWERTYUIOP", 7, GLOW_DIM)
    text(130, 440, "ZXCVBNM", 7, GLOW_DIM)
    rect(130, 512, 330, 528, GLOW_DIM)
    # The toast that makes the crime undeniable, clear of the head.
    rrect(708, 272, 930, 404, 18, (255, 214, 84))
    stroke(726, 272, 912, 272, 6, INK)
    stroke(726, 404, 912, 404, 6, INK)
    stroke(708, 290, 708, 386, 6, INK)
    stroke(930, 290, 930, 386, 6, INK)
    text(724, 288, "EMAIL", 5, INK)
    text(724, 328, "SENT TO", 5, INK)
    text(724, 368, "BOSS!", 5, (196, 40, 40))


def keyboard():
    # Trapezoid board across the bottom, keys in perspective rows.
    poly([(60, 1024), (150, 730), (874, 730), (964, 1024)], BOARD)
    poly([(60, 1024), (150, 730), (874, 730), (964, 1024)], BOARD)
    stroke(150, 730, 874, 730, 8, INK)
    stroke(60, 1024, 150, 730, 8, INK)
    stroke(964, 1024, 874, 730, 8, INK)
    rows = [(748, 46, 168, 856), (806, 54, 140, 884),
            (872, 62, 110, 914), (948, 70, 78, 946)]
    for y, h, x0, x1 in rows:
        n = 11
        step = (x1 - x0) / n
        for i in range(n):
            kx = x0 + i * step
            rrect(kx + 4, y, kx + step - 4, y + h, 8, KEY)
            rect(kx + 4, y + h - 8, kx + step - 4, y + h, KEY_DK)
    # One enormous red ENTER key, bottom right, under the guilty paw.
    rrect(742, 872, 914, 1018, 16, ENTER)
    ring(828, 945, 86, 73, 6, INK)
    text(762, 978, "ENTER", 5, WHITE)


def cat():
    # Tail curling out left along the desk, striped tip flicking up.
    for i in range(46):
        t = i / 45
        x = 320 - 205 * t
        y = 950 - 230 * t * t
        disc(x, y, 27 - 8 * t, FUR_DK if int(t * 6) % 2 else FUR)
    # Body planted squarely on the keys.
    ellipse(512, 800, 235, 215, FUR)
    ring(512, 800, 235, 215, 8, INK)
    ellipse(512, 852, 140, 140, FUR_LT)
    for x in (400, 512, 624):  # back stripes peeking at the sides
        arc(x, 700, 44, 60, 0.15 * math.pi, 0.85 * math.pi, 12, FUR_DK)
    # Hind paws splayed on the space bar row.
    for cx in (330, 694):
        ellipse(cx, 972, 86, 44, FUR_LT)
        ring(cx, 972, 86, 44, 6, INK)
        for dx in (-34, 0, 34):
            stroke(cx + dx, 946, cx + dx, 976, 5, INK)
    # Left foreleg raised in a shrug: "wasn't me."
    stroke(360, 800, 228, 692, 70, FUR)
    ellipse(218, 672, 54, 62, FUR_LT)
    ring(218, 672, 54, 62, 6, INK)
    for dx in (-28, 0, 28):
        disc(218 + dx, 618, 16, PINK)
    disc(218, 672, 23, PINK)
    # Right foreleg stretched down, paw still ON the ENTER key,
    # high enough that the ENTER label stays readable below it.
    stroke(640, 800, 792, 900, 74, FUR)
    ellipse(806, 912, 66, 46, FUR_LT)
    ring(806, 912, 66, 46, 7, INK)
    for dx in (-36, -12, 12, 36):
        stroke(806 + dx, 884, 806 + dx, 916, 5, INK)
    # Motion ticks: the key is being pressed right now.
    for x0, y0, x1, y1 in ((716, 838, 690, 800), (828, 830, 828, 788),
                           (936, 838, 962, 800)):
        stroke(x0, y0, x1, y1, 9, (255, 214, 84))
    # Ears, one folded flat in embarrassment.
    poly([(348, 470), (330, 300), (486, 398)], FUR)
    poly([(348, 470), (330, 300), (486, 398)], FUR)
    stroke(348, 470, 330, 300, 8, INK)
    stroke(330, 300, 486, 398, 8, INK)
    poly([(374, 428), (366, 348), (448, 398)], PINK)
    poly([(676, 470), (806, 420), (640, 372)], FUR)  # folded ear
    stroke(676, 470, 806, 420, 8, INK)
    stroke(806, 420, 640, 372, 8, INK)
    poly([(664, 436), (748, 414), (644, 392)], PINK)
    # The enormous innocent head.
    ellipse(512, 512, 228, 196, FUR)
    ring(512, 512, 228, 196, 9, INK)
    ellipse(512, 428, 150, 84, (248, 178, 96))
    for x in (440, 512, 584):  # forehead stripes
        stroke(x, 348, x, 402, 13, FUR_DK)
    # Wide eyes, pupils slid hard left: caught, denying everything.
    for cx in (424, 600):
        ellipse(cx, 500, 62, 72, WHITE)
        ring(cx, 500, 62, 72, 7, INK)
        disc(cx - 30, 506, 27, INK)
        disc(cx - 39, 494, 9, WHITE)
    # Raised worried brows.
    arc(424, 424, 58, 34, 1.12 * math.pi, 1.88 * math.pi, 10, INK)
    arc(600, 424, 58, 34, 1.12 * math.pi, 1.88 * math.pi, 10, INK)
    # Muzzle, tiny triangle nose, small round "o" of denial.
    ellipse(512, 606, 104, 70, CREAM)
    poly([(486, 576), (538, 576), (512, 606)], PINK)
    stroke(486, 576, 538, 576, 5, INK)
    ring(512, 640, 24, 28, 8, INK)
    ellipse(398, 592, 34, 18, PINK)
    ellipse(626, 592, 34, 18, PINK)
    # Whiskers, stiff with outrage.
    for x0, y0, x1, y1 in ((392, 596, 252, 566), (392, 622, 256, 634),
                           (632, 596, 772, 566), (632, 622, 768, 634)):
        stroke(x0, y0, x1, y1, 6, INK)


def bubble():
    ellipse(204, 158, 192, 108, WHITE)
    ring(204, 158, 192, 108, 7, INK)
    poly([(322, 232), (392, 330), (366, 208)], WHITE)
    stroke(322, 232, 392, 330, 7, INK)
    stroke(392, 330, 366, 208, 7, INK)
    text(204 - 5 * 6 * 7 // 2, 86, "WHAT?", 7, INK)
    text(204 - 7 * 6 * 5 // 2, 148, "IT SENT", 5, INK)
    text(204 - 7 * 6 * 5 // 2, 190, "ITSELF!", 5, INK)


def png():
    raw = bytearray()
    for y in range(S):
        raw.append(0)
        raw += px[y * S * 3:(y + 1) * S * 3]

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", S, S, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
            + chunk(b"IEND", b""))


def main():
    scene()
    monitor()
    keyboard()
    cat()
    bubble()
    data = png()
    assert len(data) <= 1048576, len(data)
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "entry.png"), "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
