"""Royal Vault menu look (Dec 2026): repaints the taxsmp:gui pictures that GuiSkin puts in menu titles.

Navy steel panel with a gold rim and rivets, locker-style slots, a gold ribbon title plate.  The panel also
covers the player inventory part of the chest window, so the menu never shows vanilla grey.

Same file names and characters as tools/gui.py (p1-p6, s, b, tl/tm16/tm1/tr); only the pictures and the
panel heights change.  Run after tools/gui.py:

    python tools/gui_vault.py
"""
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).absolute().parent.parent
ASSETS = ROOT / "pack/assets/taxsmp"
TEX = ASSETS / "textures/g"
FONT = ASSETS / "font/gui.json"

CLEAR = (0, 0, 0, 0)
INK = (8, 16, 34, 255)
NAVY = (23, 40, 74, 255)
NAVY_D = (13, 24, 48, 255)
NAVY_L = (42, 68, 120, 255)
SOCKET = (10, 19, 40, 255)
GOLD = (244, 196, 48, 255)
GOLD_L = (255, 240, 160, 255)
GOLD_D = (168, 116, 14, 255)
LABEL = (226, 196, 120, 255)


def rect(px, x0, y0, x1, y1, c):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            px[x, y] = c


def blend(px, x, y, c, a):
    r, g, b, al = px[x, y]
    px[x, y] = (round(r + (c[0] - r) * a), round(g + (c[1] - g) * a), round(b + (c[2] - b) * a), al)


def bevel(px, x0, y0, x1, y1, light, dark):
    rect(px, x0, y0, x1 - 1, y0, light)
    rect(px, x0, y0, x0, y1 - 1, light)
    rect(px, x0 + 1, y1, x1, y1, dark)
    rect(px, x1, y0 + 1, x1, y1, dark)


def rivet(px, x, y):
    rect(px, x, y, x + 2, y + 2, GOLD_D)
    px[x, y] = GOLD_L
    px[x + 1, y] = GOLD
    px[x, y + 1] = GOLD


def socket(px, x, y):
    """18x18 locker socket with its top-left at x, y (the slot's item sits at x+1, y+1)."""
    rect(px, x, y, x + 17, y + 17, SOCKET)
    rect(px, x, y, x + 16, y, INK)
    rect(px, x, y, x, y + 16, INK)
    rect(px, x + 1, y + 17, x + 17, y + 17, NAVY_L)
    rect(px, x + 17, y + 1, x + 17, y + 17, NAVY_L)
    for cx, cy in ((x, y), (x + 17, y), (x, y + 17), (x + 17, y + 17)):
        px[cx, cy] = GOLD_D


def panel(rows):
    top = 17 + rows * 18          # first pixel row of the player inventory part
    h = top + 97
    img = Image.new("RGBA", (176, h), NAVY)
    px = img.load()
    rect(px, 0, 0, 175, h - 1, INK)
    rect(px, 1, 1, 174, h - 2, GOLD)
    bevel(px, 1, 1, 174, h - 2, GOLD_L, GOLD_D)
    rect(px, 2, 2, 173, h - 3, GOLD)
    rect(px, 3, 3, 172, h - 4, INK)
    rect(px, 4, 4, 171, h - 5, NAVY)
    for x in range(4, 172):           # brushed steel
        for y in range(4, h - 4):
            if (x + y) % 7 == 0:
                blend(px, x, y, (255, 255, 255), 0.04)
            if (x - y) % 11 == 0:
                blend(px, x, y, (0, 0, 0), 0.09)
    for x in range(10, 166, 22):
        rivet(px, x, h - 8)
    for y in range(22, h - 8, 22):
        rivet(px, 4, y)
        rivet(px, 169, y)
    # divider between the menu and the player inventory, with a plate behind the "Inventory" label
    rect(px, 4, top - 1, 171, top - 1, GOLD_D)
    rect(px, 4, top, 171, top, INK)
    rect(px, 6, top + 1, 58, top + 12, INK)
    rect(px, 7, top + 2, 57, top + 11, LABEL)
    bevel(px, 7, top + 2, 57, top + 11, GOLD_L, GOLD_D)
    for r in range(3):
        for c in range(9):
            socket(px, 7 + 18 * c, top + 14 + 18 * r)
    for c in range(9):
        socket(px, 7 + 18 * c, top + 72)
    for x, y in ((0, 0), (175, 0), (0, h - 1), (175, h - 1)):
        px[x, y] = CLEAR
    return img


def slot():
    img = Image.new("RGBA", (18, 18), CLEAR)
    socket(img.load(), 0, 0)
    return img


def bar():
    img = Image.new("RGBA", (162, 18), NAVY_D)
    px = img.load()
    rect(px, 0, 0, 161, 17, INK)
    rect(px, 1, 1, 160, 16, NAVY_D)
    rect(px, 1, 0, 160, 0, GOLD_D)
    rect(px, 1, 17, 160, 17, GOLD_D)
    for x in range(1, 161, 2):
        px[x, 1] = NAVY_L
    return img


PLATE_H = 16
# GuiSkin.ART uses the same characters.
ART = {"market": 0xE190, "shop_front": 0xE191, "shop_all": 0xE192, "shop_buy": 0xE193,
       # approved screens (tools/vault_screens.py)
       "confirm": 0xE194, "new_order": 0xE195, "sell": 0xE196, "kits": 0xE197, "kit_editor": 0xE198}


def plate_piece(kind):
    """Gold ribbon plate, 16 px tall (window rows 2-17); the title text sits on rows 4-11."""
    w = {"l": 4, "m16": 16, "m1": 1, "r": 4}[kind]
    img = Image.new("RGBA", (w, PLATE_H), GOLD)
    px = img.load()
    column = [INK, GOLD_L, GOLD_L] + [GOLD] * 10 + [GOLD_D, GOLD_D, INK]
    for x in range(w):
        for y, c in enumerate(column):
            px[x, y] = c
    if kind in ("l", "r"):
        edge, inner, mid = (0, 1, 2) if kind == "l" else (3, 2, 1)
        for y in range(PLATE_H):
            px[edge, y] = INK
        for y in range(1, PLATE_H - 1):
            px[inner, y] = GOLD_L if (kind == "l") == (y < PLATE_H // 2) else GOLD_D
        for y in (6, 7, 8, 9):
            px[mid, y] = GOLD_D
        px[mid, 7] = GOLD_L
        px[edge, 0] = px[edge, PLATE_H - 1] = CLEAR
    return img


def main():
    TEX.mkdir(parents=True, exist_ok=True)
    for rows in range(1, 7):
        panel(rows).save(TEX / f"p{rows}.png")
    slot().save(TEX / "s.png")
    bar().save(TEX / "b.png")
    for kind in ("l", "m16", "m1", "r"):
        plate_piece(kind).save(TEX / f"t{kind}.png")
    font = json.loads(FONT.read_text(encoding="utf-8"))
    for p in font["providers"]:
        f = p.get("file", "")
        if f.startswith("taxsmp:g/p") and f[10:-4].isdigit():
            p["height"] = 17 + int(f[10:-4]) * 18 + 97
    # Whole-menu pictures (src/gui-art, drawn by the mockup scripts): GuiSkin uses one instead of panel + slots.
    font["providers"] = [p for p in font["providers"] if not p.get("file", "").startswith("taxsmp:g/art_")]
    for name, code in ART.items():
        art = Image.open(ROOT / "src/gui-art" / f"{name}.png").convert("RGBA")
        art.save(TEX / f"art_{name}.png")
        font["providers"].append({"type": "bitmap", "file": f"taxsmp:g/art_{name}.png", "height": art.height, "ascent": 13,
                                  "chars": [chr(code)]})
    # RTP menus (FoliaRTP titles use E170-E172): vault rows + vault doors replace the old posters.
    for name in ("rtp", "regions", "regions_end"):
        src = ROOT / "src/gui-art" / f"{name}.png"
        if src.exists():
            art = Image.open(src).convert("RGBA")
            art.save(TEX / f"{name}.png")
            for p in font["providers"]:
                if p.get("file") == f"taxsmp:g/{name}.png":
                    p["height"] = art.height
    FONT.write_text(json.dumps(font, indent=2, ensure_ascii=False), encoding="utf-8")
    print("royal vault gui pictures written")


if __name__ == "__main__":
    main()
