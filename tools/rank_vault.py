"""
/rank dialogs in the approved Royal Vault look (Codex brief: E1 Ranks, E4 Perks, E5 Withdraw).

Reads src/gui-art/approved/E1-Ranks.png, E4-Perks.png, E5-Withdraw.png and cuts them into one tile per dialog button,
with every live part (rank icons, names, status, time, counts, bars, featured perk, perk lines, page label) removed.
TaxRanks (RankDialog) draws the tiles as zero-width button labels and puts the live text on top.

Writes
  * textures/rv/*.png + font taxsmp:rv
      E1 tile (col c, row r, v 0 = normal / 1 = current tier):  U+E000 + (r * 4 + c) * 2 + v
      E4 tile (col c, row r):                                   U+E040 + r * 2 + c
      E5 tile (row r, half h):                                  U+E060 + r * 2 + h
      bar segment (3 x 4, white, tinted by the text colour):    U+E080
  * fonts taxsmp:rt<t> - vanilla ascii glyphs whose top row sits t px below the button's top edge
      (uses textures/font/ascii_rt.png: ascii_dt.png re-padded to 16 px cells, so the ascent may reach 12)

Layout: dialog buttons are 20 px tall with 2 px gaps. The picture's frame is 8 px wide, its top edge is 22 px tall
(row 0 tiles reach 22 px above their button: the dialog adds a blank body line so that strip is not clipped) and the
dialog clips everything under the last button, so the last row keeps the frame's two gold bottom lines inside its 20 px.

    python tools/rank_vault.py      (then build.py)
"""
import json
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).absolute().parent.parent
SRC = ROOT / "src/gui-art/approved"
ASSETS = ROOT / "pack/assets/taxsmp"
TEX = ASSETS / "textures/rv"
FONTS = ASSETS / "font"

ROW = 22
TOP = 22          # frame strip above the first row
EDGE = 8          # frame width left / right
TEXT_TOPS = (1, 3, 6, 11)

E1_TIER = [(203, 220, 242), (255, 211, 89), (101, 233, 238), (220, 163, 255)]
ASCII_ROWS = [
    "\u0000" * 16, "\u0000" * 16, "\u0000!\"#$%&'()*+,-./", "0123456789:;<=>?", "@ABCDEFGHIJKLMNO",
    "PQRSTUVWXYZ[\\]^_", "`abcdefghijklmno", "pqrstuvwxyz{|}~\u0000",
] + ["\u0000" * 16] * 8


def load(name):
    return Image.open(SRC / f"{name}.png").convert("RGBA")


def mode(img, y, x0, x1):
    return Counter(img.getpixel((x, y))[:3] for x in range(x0, x1 + 1)).most_common(1)[0][0]


def fill_run(img, scan_y, x0, x1, y0, y1, colour):
    """Fill rows y0..y1 over the run of `colour` found on scan_y between x0 and x1 (the panel behind the text)."""
    px = img.load()
    c = colour + (255,)
    xs = [x for x in range(x0, x1 + 1) if px[x, scan_y] == c]
    if not xs:
        raise SystemExit(f"no {colour} on row {scan_y} between {x0} and {x1}")
    for y in range(y0, y1 + 1):
        for x in range(xs[0], xs[-1] + 1):
            px[x, y] = c


def recolour(img, frm, to):
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            if px[x, y][:3] == frm:
                px[x, y] = to + (255,)


def rows_of(img, r, rows):
    """The picture rows a tile for button row r covers (last row: 18 px of button + the frame's 2 gold lines)."""
    top = TOP + r * ROW
    if r == 0:
        return list(range(0, top + ROW))
    if r == rows - 1:
        return list(range(top, top + 18)) + [img.height - 3, img.height - 2]
    return list(range(top, top + ROW))


def cut(img, x0, x1, ys):
    out = Image.new("RGBA", (x1 - x0 + 1, len(ys)))
    for i, y in enumerate(ys):
        out.paste(img.crop((x0, y, x1 + 1, y + 1)), (0, i))
    return out


def ranks():
    img = load("E1-Ranks")
    for c in range(4):
        bx = EDGE + c * 102
        hdr = (42, 68, 120)
        fill_run(img, 25, bx + 1, bx + 98, 25, 38, hdr)                        # icon + name
        fill_run(img, 52, bx + 1, bx + 98, 44, 62, mode(img, 52, bx + 2, bx + 97))  # status lines
        fill_run(img, 78, bx + 1, bx + 98, 68, 85, (23, 40, 74))               # homes text + bar
        fill_run(img, 100, bx + 1, bx + 98, 90, 107, (23, 40, 74))             # vaults text + bar
        fill_run(img, 113, bx + 1, bx + 98, 115, 123, (13, 24, 48))            # featured perk
        fill_run(img, 136, bx + 1, bx + 98, 137, 146, mode(img, 136, bx + 2, bx + 97))  # "N perks >"
    tiles = {}
    for r in range(7):
        ys = rows_of(img, r, 7)
        for c in range(4):
            bx = EDGE + c * 102
            x0 = 0 if c == 0 else bx
            x1 = img.width - 1 if c == 3 else bx + 101
            for v in (0, 1):
                tile = cut(img, x0, x1, ys)
                # v 0 = normal look (column 1 borrows column 0's), v 1 = current tier (everyone borrows column 1's)
                donor = None if r == 6 else (1 if v == 1 else (0 if c == 1 else None))
                if donor is not None and donor != c:
                    dx = EDGE + donor * 102
                    inner = [y for y in ys if y >= TOP]
                    strip = cut(img, dx, dx + 99, inner)
                    recolour(strip, E1_TIER[donor], E1_TIER[c])
                    tile.paste(strip, (bx - x0, len(ys) - len(inner)))
                tiles[(c, r, v)] = (tile, -TOP if r == 0 else 0)
    return tiles


def perks():
    img = load("E4-Perks")
    w = 158
    for c in range(2):
        bx = EDGE + c * (w + 2)
        fill_run(img, 25, bx + 1, bx + w - 2, 25, 38, mode(img, 25, bx + 2, bx + w - 3))
        for k in range(4):
            y = 44 + k * ROW
            fill_run(img, y + 3, bx + 1, bx + w - 2, y + 5, y + 14, (13, 24, 48))
    fill_run(img, 136, EDGE + w + 3, EDGE + 2 * w, 137, 146, (42, 68, 120))     # page label
    tiles = {}
    for r in range(6):
        ys = rows_of(img, r, 6)
        for c in range(2):
            bx = EDGE + c * (w + 2)
            x0 = 0 if c == 0 else bx
            x1 = img.width - 1 if c == 1 else bx + w + 1
            tiles[(c, r)] = (cut(img, x0, x1, ys), -TOP if r == 0 else 0)
    return tiles


def withdraw():
    img = load("E5-Withdraw")
    fill_run(img, 25, EDGE + 1, EDGE + 242, 25, 38, (42, 68, 120))             # rank icon + "Withdraw X?"
    fill_run(img, 47, EDGE + 22, EDGE + 242, 49, 58, (13, 24, 48))             # time line (clock stays)
    tiles = {}
    half = img.width // 2
    for r in range(5):
        ys = rows_of(img, r, 5)
        tiles[(0, r)] = (cut(img, 0, half - 1, ys), -TOP if r == 0 else 0)
        tiles[(1, r)] = (cut(img, half, img.width - 1, ys), -TOP if r == 0 else 0)
    return tiles


def text_font(t):
    return {"providers": [
        {"type": "space", "advances": {" ": 4}},
        {"type": "bitmap", "file": "taxsmp:font/ascii_rt.png", "ascent": 13 - t, "height": 16, "chars": ASCII_ROWS},
    ]}


def main():
    TEX.mkdir(parents=True, exist_ok=True)
    for old in TEX.glob("*.png"):
        old.unlink()
    providers = []

    def add(name, char, tile, top):
        tile.save(TEX / f"{name}.png")
        providers.append({"type": "bitmap", "file": f"taxsmp:rv/{name}.png", "ascent": 13 - top,
                          "height": tile.height, "chars": [chr(char)]})

    for (c, r, v), (tile, top) in ranks().items():
        add(f"e1_c{c}_r{r}_{'cur' if v else 'n'}", 0xE000 + (r * 4 + c) * 2 + v, tile, top)
    for (c, r), (tile, top) in perks().items():
        add(f"e4_c{c}_r{r}", 0xE040 + r * 2 + c, tile, top)
    for (h, r), (tile, top) in withdraw().items():
        add(f"e5_h{h}_r{r}", 0xE060 + r * 2 + h, tile, top)
    add("bar", 0xE080, Image.new("RGBA", (3, 4), (255, 255, 255, 255)), 14)
    (FONTS / "rv.json").write_text(json.dumps({"providers": providers}, indent=2, ensure_ascii=False), encoding="utf-8")

    # ascii_dt.png has 9 px cells (8 glyph rows + 1 blank); re-pad to 16 px so the ascent can reach 12
    dt = Image.open(ASSETS / "textures/font/ascii_dt.png").convert("RGBA")
    rt = Image.new("RGBA", (dt.width, 16 * 16), (0, 0, 0, 0))
    for r in range(16):
        rt.alpha_composite(dt.crop((0, r * 9, dt.width, r * 9 + 8)), (0, r * 16))
    rt.save(ASSETS / "textures/font/ascii_rt.png")
    for t in TEXT_TOPS:
        (FONTS / f"rt{t}.json").write_text(json.dumps(text_font(t), indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"rank vault: {len(providers)} glyphs in taxsmp:rv, fonts rt{TEXT_TOPS}")


if __name__ == "__main__":
    main()
