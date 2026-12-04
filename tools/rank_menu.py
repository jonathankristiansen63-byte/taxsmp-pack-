"""Generate the /rank dialog look: font taxsmp:rk (dark panels, like the /settings Dark Menus).

TaxRanks shows /rank as a multi-action dialog. Every button label is zero-width art + text moved with the
taxsmp:dlg space characters (same trick as tools/main_menu.py). Columns, button widths and the 2 px gaps:

    main page   : sidebar 120 | ranks 300               (2 columns)
    perks page  : sidebar 120 | perks 149 | perks 149   (3 columns)

Tiles cover the button plus the gap after it; the first column also covers the window's 3 px left edge and
the last column the 3 px right edge. First row tiles are 3 px taller (top edge), last row tiles too (bottom edge).

    E900 sidebar header ("Your Rank")    E905 ranks header      E908/E909 perks header  (left/right half)
    E901 sidebar, selected (your rank)   E906 ranks row         E90A/E90B perks row
    E902 sidebar, empty                  E907 ranks footer      E90C/E90D perks footer
    E903 sidebar, line above (withdraw)
    E904 sidebar, last row

Keep widths in sync with com.taxsmp.ranks.RankDialog.

    python tools/rank_menu.py
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).absolute().parent.parent
ASSETS = ROOT / "pack/assets/taxsmp"
TEX = ASSETS / "textures/r"

EDGE = 3
GAP = 2
ROW = 22  # 20 px button + 2 px gap
SIDE_W, MAIN_W, HALF_W = 120, 300, 149

BORDER = (255, 215, 0, 255)      # thin gold outline around the window (the OWNER gold)
BG_MAIN = (30, 31, 34, 255)
BG_SIDE = (24, 24, 27, 255)
HEADER = (37, 38, 42, 255)
LINE = (52, 53, 59, 255)
SEL_BG = (42, 46, 54, 255)
SEL_BAR = (32, 164, 232, 255)


def canvas(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def frame(d, w, h, top, bottom, left, right):
    """
    Outer window border on the requested sides (1 px gold line). The dialog only shows the buttons themselves: the 3 px
    above the first row and the 2 px gap under the last row are cut off, so those lines sit just inside the buttons.
    """
    if top:
        d.line([0, EDGE, w - 1, EDGE], fill=BORDER)
    if bottom:
        d.line([0, ROW - GAP - 1, w - 1, ROW - GAP - 1], fill=BORDER)
    if left:
        d.line([0, 0, 0, h - 1], fill=BORDER)
    if right:
        d.line([w - 1, 0, w - 1, h - 1], fill=BORDER)


def sidebar(kind):
    top = kind == "header"
    bottom = kind == "last"
    w = EDGE + SIDE_W + GAP
    # the dialog clips below its last button, so the bottom outline sits in that row's 2 px gap
    h = ROW + (EDGE if top else 0)
    img = canvas(w, h)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w - 1, h - 1], fill=BG_SIDE)
    oy = EDGE if top else 0
    if kind == "header":
        d.line([EDGE, oy + ROW - 1, EDGE + SIDE_W - 1, oy + ROW - 1], fill=LINE)
    if kind == "selected":
        d.rectangle([EDGE, 0, EDGE + SIDE_W - 1, ROW - 3], fill=SEL_BG)
        d.rectangle([EDGE, 0, EDGE + 1, ROW - 3], fill=SEL_BAR)
    if kind == "lineabove":
        d.line([EDGE, 0, EDGE + SIDE_W - 1, 0], fill=LINE)
    # divider between the sidebar and the content (in the 2 px column gap)
    d.line([w - 2, 0, w - 2, h - 1], fill=LINE)
    d.line([w - 1, 0, w - 1, h - 1], fill=BG_MAIN)
    frame(d, w, h, top, bottom, True, False)
    return img


def content(width, kind, right_edge, divider=False):
    top = kind == "header"
    bottom = kind == "footer"
    w = width + (EDGE if right_edge else GAP)
    h = ROW + (EDGE if top else 0)
    img = canvas(w, h)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w - 1, h - 1], fill=BG_MAIN)
    oy = EDGE if top else 0
    if kind == "header":
        d.rectangle([0, oy, w - 1, oy + ROW - 2], fill=HEADER)
        d.line([0, oy + ROW - 1, width - 1, oy + ROW - 1], fill=LINE)
    elif kind == "row":
        d.line([4, ROW - 1, width - 5, ROW - 1], fill=LINE)
    if divider and kind != "header":
        d.line([width, 0, width, h - 1], fill=LINE)
    frame(d, w, h, top, bottom, False, right_edge)
    return img


TILES = [
    ("", "side_header", sidebar("header"), EDGE + 13),
    ("", "side_selected", sidebar("selected"), 13),
    ("", "side_empty", sidebar("empty"), 13),
    ("", "side_line", sidebar("lineabove"), 13),
    ("", "side_last", sidebar("last"), 13),
    ("", "main_header", content(MAIN_W, "header", True), EDGE + 13),
    ("", "main_row", content(MAIN_W, "row", True), 13),
    ("", "main_footer", content(MAIN_W, "footer", True), 13),
    ("", "half_l_header", content(HALF_W, "header", False, True), EDGE + 13),
    ("", "half_r_header", content(HALF_W, "header", True), EDGE + 13),
    ("", "half_l_row", content(HALF_W, "row", False, True), 13),
    ("", "half_r_row", content(HALF_W, "row", True), 13),
    ("", "half_l_footer", content(HALF_W, "footer", False, True), 13),
    ("", "half_r_footer", content(HALF_W, "footer", True), 13),
    ("", "main_empty", content(MAIN_W, "empty", True), 13),
]


# Glyphs may be at most 256 px wide: the 303 px ranks tiles are drawn as two halves (left 152 px + right 151 px).
SPLIT = {"main_header": "", "main_row": "", "main_footer": "", "main_empty": ""}


def main():
    TEX.mkdir(parents=True, exist_ok=True)
    for old in TEX.glob("*.png"):
        old.unlink()
    providers = []
    for char, name, img, ascent in TILES:
        parts = [(char, name, img)]
        if name in SPLIT:
            half = 152
            parts = [(char, name + "_a", img.crop((0, 0, half, img.height))),
                     (SPLIT[name], name + "_b", img.crop((half, 0, img.width, img.height)))]
        for c, n, im in parts:
            im.save(TEX / f"{n}.png")
            providers.append({"type": "bitmap", "file": f"taxsmp:r/{n}.png", "ascent": ascent,
                              "height": im.height, "chars": [c]})
            print(f"{hex(ord(c))} {n}: {im.width}x{im.height} ascent {ascent}")
    (ASSETS / "font/rk.json").write_text(json.dumps({"providers": providers}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
