#!/usr/bin/env python3
"""Render the entry image for the make.fun bounty
"Sum up 4 December's world news in one image" (news-image-20261204).

Paints a 1024x1024 newspaper-style front page for Friday 4 December
2026. Eight verified stories, one per region or field, each shown as a
numbered row with a section label, a headline and a single faithful
summary line. All lettering is set with PIL from system fonts, so the
text is exact and stays legible at small sizes.

Run from the repository root:  python3 tools/build_image.py
Writes:  assets/news-20261204.png  (PNG, 1024x1024, under 1 MiB)
"""

import os
from collections import namedtuple
from PIL import Image, ImageDraw, ImageFont

Story = namedtuple("Story", "section headline summary colour")

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TARGET = os.path.join(REPO, "assets", "news-20261204.png")

CANVAS_W, CANVAS_H = 1024, 1024
BAND_H = 168
ROW_H = 100

PALETTE = {
    "navy": (14, 42, 71),
    "gold": (232, 184, 75),
    "paper": (255, 255, 255),
    "ink": (17, 24, 33),
    "grey": (70, 80, 92),
    "zebra": (241, 244, 248),
    "rule": (214, 220, 228),
    "foot": (110, 120, 132),
    "mist": (178, 196, 216),
}

# The day's news, all first reported on 4 December 2026.
STORIES = [
    Story("MIDDLE EAST",
          "Three tankers hit in Strait of Hormuz",
          "Three tankers hit by blasts after striking mines; fires aboard.",
          (179, 64, 42)),
    Story("MIDDLE EAST",
          "Houthi missile intercepted over Riyadh",
          "Saudi defences destroy a cruise missile; a base strike killed Syria's navy chief.",
          (30, 122, 76)),
    Story("RUSSIA-EUROPE",
          "Kremlin airs disputed Macron-Burnham call",
          "Paris and London call the transcript a fake; Lavrov claims it is real.",
          (36, 86, 166)),
    Story("UKRAINE WAR",
          "Russian strikes kill eight in Kyiv",
          "Shopping centre hit, eight killed; Berlin summons envoy over embassy strike.",
          (106, 63, 160)),
    Story("AMERICAS",
          "Gonz\u00e1lez returns to Venezuela",
          "Exiled leader lands home after Maduro's removal; crowds demand elections.",
          (14, 124, 123)),
    Story("EUROPE",
          "Serbia's ruling party boycotts election",
          "The ruling party pulls out of the 27 Dec vote; Student List nominee leads.",
          (194, 112, 14)),
    Story("ECONOMY",
          "OECD lifts 2026 growth forecast to 3.2%",
          "Paris-based group raises its 2026 outlook from 2.9% to 3.2%.",
          (30, 90, 60)),
    Story("TECH",
          "Nvidia chief grilled in US Senate",
          "Huang faces Senate questions on China espionage claims and chip sales.",
          (90, 90, 110)),
]

def load_font(weight, size):
    """Liberation Sans first, DejaVu as a fallback, else PIL's default."""
    bold = weight == "bold"
    candidates = [
        "/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf"
        % ("Bold" if bold else "Regular"),
        "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"
        % ("-Bold" if bold else ""),
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def paint_header(pen, fonts):
    """Navy band with the kicker, the date and the day line."""
    pen.rectangle([0, 0, CANVAS_W, BAND_H], fill=PALETTE["navy"])
    pen.text((36, 24), "THE WORLD IN ONE IMAGE",
             font=fonts["kicker"], fill=PALETTE["gold"])
    pen.text((34, 54), "4 DECEMBER 2026",
             font=fonts["date"], fill=PALETTE["paper"])
    pen.text((36, 132), "FRIDAY  \u00b7  EIGHT STORIES FROM AROUND THE WORLD",
             font=fonts["sub"], fill=PALETTE["mist"])
    pen.rectangle([0, BAND_H, CANVAS_W, BAND_H + 4], fill=PALETTE["gold"])


def paint_row(pen, fonts, index, story):
    """One numbered story row: badge, section, headline, summary."""
    top = BAND_H + 4 + index * ROW_H
    if index % 2 == 1:
        pen.rectangle([0, top, CANVAS_W, top + ROW_H], fill=PALETTE["zebra"])
    pen.rounded_rectangle([28, top + 21, 84, top + 77], radius=10,
                          fill=story.colour)
    label = str(index + 1)
    box = pen.textbbox((0, 0), label, font=fonts["number"])
    pen.text((56 - (box[2] - box[0]) / 2,
              top + 21 + (56 - (box[3] - box[1])) / 2 - 2),
             label, font=fonts["number"], fill=PALETTE["paper"])
    pen.text((106, top + 13), story.section,
             font=fonts["tag"], fill=story.colour)
    pen.text((104, top + 36), story.headline,
             font=fonts["headline"], fill=PALETTE["ink"])
    pen.text((104, top + 68), story.summary,
             font=fonts["summary"], fill=PALETTE["grey"])
    if index < len(STORIES) - 1:
        pen.line([(28, top + ROW_H), (CANVAS_W - 28, top + ROW_H)],
                 fill=PALETTE["rule"], width=1)


def paint_footer(pen, fonts):
    """Centred source line under the last row."""
    line = ("Sources: Just Security \u00b7 Gulf News \u00b7 Reuters \u00b7 "
            "AP News \u00b7 BBC \u00b7 Euronews \u2014 all events reported "
            "on 4 Dec 2026")
    box = pen.textbbox((0, 0), line, font=fonts["foot"])
    pen.text(((CANVAS_W - (box[2] - box[0])) / 2,
              BAND_H + 4 + len(STORIES) * ROW_H + 14),
             line, font=fonts["foot"], fill=PALETTE["foot"])


def build():
    """Compose the front page and return the PIL image."""
    page = Image.new("RGB", (CANVAS_W, CANVAS_H), PALETTE["paper"])
    pen = ImageDraw.Draw(page)
    fonts = {
        "kicker": load_font("bold", 23),
        "date": load_font("bold", 66),
        "sub": load_font("regular", 24),
        "tag": load_font("bold", 17),
        "headline": load_font("bold", 27),
        "summary": load_font("regular", 19),
        "number": load_font("bold", 28),
        "foot": load_font("regular", 17),
    }
    paint_header(pen, fonts)
    for index, story in enumerate(STORIES):
        paint_row(pen, fonts, index, story)
    paint_footer(pen, fonts)
    return page


def main():
    page = build()
    os.makedirs(os.path.dirname(TARGET), exist_ok=True)
    page.save(TARGET, format="PNG", optimize=True)
    size = os.path.getsize(TARGET)
    print("wrote %s (%dx%d, %d bytes)" % (TARGET, CANVAS_W, CANVAS_H, size))
    assert size <= 1024 * 1024, "image over 1 MiB!"


if __name__ == "__main__":
    main()
