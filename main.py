"""News-image entry: Thursday 26 November 2026, drawn entirely by code.

A newspaper front page for one day's world news, rendered with the
Python standard library only. No network, no files read, no randomness:
every run writes the same PNG bytes to MAKEFUN_OUTPUT_DIR/entry.png.

Layout (1024 x 1024): navy masthead, lead story on the postponed 100th
Macy's Thanksgiving Day Parade with balloons, a second row (Cairo tanker
fire, US tariffs), a 3x4 grid of world stories, an "also today" ticker,
a chess-board strip for Gukesh-Sindarov Game 3 with a UTC timeline, and
a footer with a date check (26/11 Mumbai, 18 years on).
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 242, 231)
INK = (20, 20, 20)
NAVY = (20, 38, 76)
NAVY_LT = (38, 62, 110)
RED = (176, 30, 36)
GOLD = (201, 162, 39)
TEAL = (15, 107, 107)
GREY = (90, 90, 88)
LIGHT = (232, 226, 210)
WHITE = (255, 255, 255)
CREAM = (255, 251, 238)

# 5x7 bitmap font. Each glyph is 7 row-values; bit 4 is the left column.
# Uppercase, digits and punctuation only; anything else draws as a space.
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
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x15, 0x0A),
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
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ",": (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    ":": (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ";": (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x06, 0x04, 0, 0x04),
    "-": (0, 0, 0, 0x0E, 0, 0, 0),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    "/": (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "%": (0x19, 0x1A, 0x02, 0x04, 0x08, 0x0B, 0x13),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "+": (0, 0x04, 0x04, 0x0E, 0x04, 0x04, 0),
    "=": (0, 0, 0x1F, 0, 0x1F, 0, 0),
    "*": (0, 0x04, 0x15, 0x0E, 0x15, 0x04, 0),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    '"': (0x0A, 0x0A, 0, 0, 0, 0, 0),
    "#": (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    "[": (0x0E, 0x08, 0x08, 0x08, 0x08, 0x08, 0x0E),
    "]": (0x0E, 0x02, 0x02, 0x02, 0x02, 0x02, 0x0E),
    "<": (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02),
    ">": (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
    "_": (0, 0, 0, 0, 0, 0, 0x1F),
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for dy in range(-ry, ry + 1):
            span = int(rx * (1 - (dy / ry) ** 2) ** 0.5) if ry else 0
            for dx in range(-span, span + 1):
                self.set(cx + dx, cy + dy, c)

    def ring(self, cx, cy, rx, ry, c, t=2):
        for dy in range(-ry, ry + 1):
            outer = int(rx * (1 - (dy / ry) ** 2) ** 0.5) if ry else 0
            inner = int(max(0, rx - t) * (1 - (dy / max(1, ry - t)) ** 2) ** 0.5) if abs(dy) < ry - t else 0
            for dx in range(-outer, outer + 1):
                if abs(dx) > inner:
                    self.set(cx + dx, cy + dy, c)


def png_bytes(cv):
    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + chunk(b"IEND", b"")
    )


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(cv, x, y, s, color, scale=2):
    s = s.upper()
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    cv.rect(cx + col * scale, y + row * scale, scale, scale, color)
        cx += 6 * scale
    return cx


def draw_centered(cv, cx, y, s, color, scale=2):
    draw_text(cv, cx - text_w(s, scale) // 2, y, s, color, scale)


def wrap(s, max_chars):
    words = s.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(cv, x, y, max_w, s, color, scale=2, leading=None):
    """Draw wrapped text; returns the y just below the last line."""
    per_line = max(1, (max_w + scale) // (6 * scale))
    lh = leading if leading is not None else 9 * scale
    for line in wrap(s, per_line):
        draw_text(cv, x, y, line, color, scale)
        y += lh
    return y


def kicker(cv, x, y, s, color=RED, scale=2):
    draw_text(cv, x, y, s, color, scale)
    return y + 9 * scale


def rule(cv, x, y, w, color=INK, t=2):
    cv.hline(x, y, w, color, t)


def balloon(cv, cx, cy, rx, ry, body, band):
    cv.ellipse(cx, cy, rx, ry, body)
    cv.ellipse(cx, cy - ry // 3, rx * 2 // 3, ry // 3, band)
    cv.ellipse(cx, cy, 3, 3, band)
    cv.vline(cx, cy + ry, 26, INK, 1)
    cv.ellipse(cx, cy + ry + 28, 7, 5, band)


def flame(cv, x, y, s):
    # Simple teardrop flame made of stacked ellipses, s = height.
    cv.ellipse(x + s // 2, y + s * 2 // 3, s // 3, s // 3, (230, 126, 34))
    cv.ellipse(x + s // 2, y + s // 3, s // 4, s // 4, (240, 180, 40))
    cv.ellipse(x + s // 2, y + s * 3 // 4, s // 6, s // 6, (250, 220, 90))


def chess_board(cv, x, y, sq):
    """8x8 board, starting position, pieces as letters."""
    back = "RNBQKBNR"
    for r in range(8):
        for c in range(8):
            light = (r + c) % 2 == 0
            col = CREAM if light else (120, 90, 60)
            cv.rect(x + c * sq, y + r * sq, sq, sq, col)
    for c in range(8):
        draw_centered(cv, x + c * sq + sq // 2, y + sq - 2, back[c], INK, 1)
        draw_centered(cv, x + c * sq + sq // 2, y + 6 * sq + sq - 2, back[c], INK, 1)
        for r in range(8):
            if r == 1:
                draw_centered(cv, x + c * sq + sq // 2, y + sq + sq - 2, "P", INK, 1)
            if r == 6:
                draw_centered(cv, x + c * sq + sq // 2, y + 6 * sq, "P", INK, 1)
    cv.rect(x - 2, y - 2, 8 * sq + 4, 2, INK)
    cv.rect(x - 2, y + 8 * sq, 8 * sq + 4, 2, INK)
    cv.rect(x - 2, y - 2, 2, 8 * sq + 4, INK)
    cv.rect(x + 8 * sq, y - 2, 2, 8 * sq + 4, INK)


TILES = [
    ("KYIV - UKRAINE", "MISSILES HIT KYIV MALL",
     "7 WOUNDED, 113 DRONES"),
    ("UKRAINE FIGHTS BACK", "5 JETS DAMAGED AT RUSSIAN BASE",
     "5 KILLED IN ZAPORIZHIA"),
    ("NORTH KOREA", "KIM: WIDEN NUCLEAR DEPLOYMENT",
     "STATE MEDIA, KCNA"),
    ("BRUSSELS - EU", "LEADERS CLASH OVER UKRAINE LOAN",
     "AND THE 2028-2034 BUDGET"),
    ("BANGKOK", "OIL DEPOT BLAST INJURES 7",
     "4 CRITICALLY HURT"),
    ("BOGOR - INDONESIA", "MINE FLOOD: 13 DEAD, 13 TRAPPED",
     "100 M DOWN IN HEAVY RAIN"),
    ("GAZA", "STRIKES KILL 9 IN DEIR AL-BALAH",
     "3RD NIGHT OF CEASEFIRE"),
    ("STRAIT OF HORMUZ", "MINE HITS SUPERTANKER",
     "HOUTHIS HIT SAUDI PORTS"),
    ("LONDON - UK", "NET MIGRATION FALLS TO 77,000",
     "LOWEST SINCE 1997"),
    ("MUMBAI - INDIA", "18 YEARS SINCE 26/11",
     "CITY REMEMBERS 174 DEAD"),
    ("MADRID - SPAIN", "SPAIN HEADS TO SNAP VOTE",
     "ELECTION SUNDAY 29 NOV"),
    ("GENEVA - CHESS", "GUKESH 1-1 SINDAROV: GAME 3",
     "SINDAROV HAS WHITE"),
]


def draw_masthead(cv):
    cv.rect(0, 0, W, 96, NAVY)
    cv.rect(0, 96, W, 4, GOLD)
    draw_centered(cv, W // 2, 8, "THE WORLD IN ONE DAY", WHITE, 5)
    draw_centered(cv, W // 2, 48, "THURSDAY 26 NOVEMBER 2026", GOLD, 3)
    draw_centered(cv, W // 2, 74,
                  "21 STORIES - 6 REGIONS - ALL FIRST REPORTED 26 NOV 2026",
                  WHITE, 2)


def draw_lead(cv):
    y = 112
    y = kicker(cv, 16, y, "NEW YORK - THANKSGIVING")
    y = para(cv, 16, y + 6, 620,
             "100TH PARADE GROUNDED BY STORM", INK, 4, leading=36)
    y = para(cv, 16, y + 10, 620,
             "FIRST POSTPONEMENT IN 100 YEARS. A NOREASTER WITH GUSTS TO "
             "60 MPH KEEPS THE BALLOONS DOWN. THE CENTENARY MARCH MOVES "
             "TO SATURDAY 28 NOV, 8:30 AM ET.",
             INK, 2)
    for cx, body, band in ((730, RED, GOLD), (830, TEAL, WHITE),
                           (930, GOLD, RED)):
        balloon(cv, cx, 178, 42, 55, body, band)
    para(cv, 660, 262, 348,
         "100 BALLOONS - 100 YEARS - FIRST POSTPONEMENT EVER.",
         GREY, 2)


def draw_second_row(cv):
    y = 316
    flame(cv, 462, y + 2, 22)
    kicker(cv, 16, y, "EGYPT - CAIRO")
    para(cv, 16, y + 24, 484, "31 DEAD AS FUEL TANKER BURNS ON CAIRO RING ROAD",
         INK, 3, leading=27)
    para(cv, 16, y + 82, 484,
         "TANKER OVERTURNED AND CAUGHT FIRE. 21 HURT, 27 VEHICLES CHARRED.",
         INK, 2)
    cv.vline(512, 312, 140, GREY, 1)
    kicker(cv, 540, y, "USA - TRADE")
    para(cv, 540, y + 24, 468, "TRUMP TARIFFS HIT 14 ECONOMIES",
         INK, 3, leading=27)
    para(cv, 540, y + 82, 468,
         "CHINA CAPPED AT 20%. BRAZIL AND CHINA DENOUNCE THE PLAN. "
         "HEARING SET FOR 25 JAN.",
         INK, 2)


def draw_grid(cv):
    cols = (16, 356, 696)
    for i, (kick, head, deck) in enumerate(TILES):
        r, c = divmod(i, 3)
        x = cols[c]
        y = 468 + r * 87
        kicker(cv, x, y + 4, kick)
        para(cv, x, y + 26, 312, head, INK, 2, leading=18)
        para(cv, x, y + 62, 312, deck, GREY, 2, leading=18)
    for x in (344, 684):
        cv.vline(x, 468, 348, GREY, 1)
    for y in (555, 642, 729):
        cv.hline(16, y, 992, GREY, 1)


def draw_ticker(cv):
    cv.rect(0, 824, W, 76, NAVY)
    draw_text(cv, 16, 838, "ALSO TODAY", GOLD, 2)
    para(cv, 150, 838, 858,
         "SPACEX CLEARED FOR 1M SATELLITES - SOLOMON IS. SIGNS AUSTRALIA "
         "PACT - EUROSTAR HALTED - PUERTO RICO AXES LUMA - NY BANS AI "
         "TOYS - PACIFICA PIER FALLS",
         WHITE, 2)


def draw_bottom(cv):
    y = 908
    kicker(cv, 16, y, "THE DAY IN CHESS")
    chess_board(cv, 16, y + 18, 8)
    para(cv, 100, y + 22, 400, "GUKESH 1-1 SINDAROV", INK, 2)
    para(cv, 100, y + 44, 400, "GAME 3, GENEVA, 15:00 CET", INK, 2)
    para(cv, 100, y + 66, 400, "BERLIN: 1.E4 E5 2.NF3 NC6", INK, 2)
    cv.vline(540, 908, 76, GREY, 1)
    kicker(cv, 560, y, "THE DAY IN UTC")
    para(cv, 560, y + 22, 448, "00:54 CAIRO - 03:54 TARIFFS", INK, 2)
    para(cv, 560, y + 44, 448, "05:14 BOGOR - 07:40 UK-EU", INK, 2)
    para(cv, 560, y + 66, 448, "08:27 BANGKOK - 10:02 ZAPORIZHIA", INK, 2)


def draw_footer(cv):
    rule(cv, 16, 992, 992, INK, 2)
    draw_centered(cv, W // 2, 1000,
                  "DATE CHECK: TODAY IS THURSDAY 26 NOVEMBER 2026",
                  INK, 2)


def build():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_lead(cv)
    rule(cv, 16, 304, 992, INK, 2)
    draw_second_row(cv)
    rule(cv, 16, 460, 992, INK, 2)
    draw_grid(cv)
    draw_ticker(cv)
    draw_bottom(cv)
    draw_footer(cv)
    cv.rect(0, 0, W, 4, INK)
    cv.rect(0, H - 4, W, 4, INK)
    cv.rect(0, 0, 4, H, INK)
    cv.rect(W - 4, 0, 4, H, INK)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build())
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
