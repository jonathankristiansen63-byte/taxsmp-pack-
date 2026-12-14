"""Royal Vault approved screens (Dec 2026): confirm / new order / sell / kits / kit editor chest art.

Source: src/gui-art/approved/*.png (the approved native 176 px pictures). Each picture is the vault panel
(tools/gui_vault.py panel()) plus static art, live text and real items. This script keeps the static art and
removes everything that is live:

  * the ribbon title text (GuiSkin / TaxKits draw the plate and the real title on top),
  * item pixels in every slot that holds a real item (buttons, previews, deposits, kit bundles),
  * live text (summaries, totals, kit names and states) and the six kit cards (they depend on state).

Writes src/gui-art/<name>.png; tools/gui_vault.py turns those into taxsmp:gui glyphs E194-E198 (ART).
Also writes:

  * font taxsmp:vk  - kit cards (one per style and card row) and the Ready / time / Locked icons,
  * fonts taxsmp:vt<top> - the vanilla ascii glyphs moved so their top pixel row is window row <top>
    (live text inside chest menus; GuiSkin.Line / TaxKits use them).

Keep the numbers in sync with com.taxsmp.ui.GuiSkin, com.taxsmp.AuctionManager / OrderManager / SellManager and
net.taxsmp.kits.TaxKits.

    python tools/vault_screens.py      (then tools/gui_vault.py and build.py)
"""
import json
from collections import Counter
from pathlib import Path

from PIL import Image

import gui_vault as gv

ROOT = Path(__file__).absolute().parent.parent
SRC = ROOT / "src/gui-art/approved"
OUT = ROOT / "src/gui-art"
ASSETS = ROOT / "pack/assets/taxsmp"
TEX = ASSETS / "textures/v"
FONTS = ASSETS / "font"

INK = (8, 16, 34, 255)
NAVY = (23, 40, 74, 255)
NAVY_L = (42, 68, 120, 255)
NAVY_D = (13, 24, 48, 255)
GOLD = (244, 196, 48, 255)
TITLE_INK = (62, 38, 12, 255)

# Text tops used by live text (window rows). GuiSkin / TaxKits pick taxsmp:vt<top>.
TEXT_TOPS = (22, 58, 94, 23, 59, 95, 39, 75, 111)

# Kit cards: the card picture box starts one px above / left of the anchor slot (rows 0, 2, 4).
CARD_TOPS = (18, 54, 90)
KIT_STYLES = {                    # name colour per kit (the approved picture)
    "member": (215, 224, 242), "taxer": (255, 119, 119), "taxer+": (150, 244, 117),
    "taxer++": (215, 149, 255), "taxer+++": (255, 179, 56), "media": (255, 151, 204),
}
ASCII_ROWS = [
    "\u0000" * 16, "\u0000" * 16, "\u0000!\"#$%&'()*+,-./", "0123456789:;<=>?", "@ABCDEFGHIJKLMNO",
    "PQRSTUVWXYZ[\\]^_", "`abcdefghijklmno", "pqrstuvwxyz{|}~\u0000",
] + ["\u0000" * 16] * 8


def load(name):
    return Image.open(SRC / f"{name}.png").convert("RGBA")


def slot_origin(slot):
    return 8 + 18 * (slot % 9), 18 + 18 * (slot // 9)


def restore_panel(img, panel, x0, y0, x1, y1):
    px, pp = img.load(), panel.load()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px[x, y] = pp[x, y]


def fill(img, x0, y0, x1, y1, c):
    px = img.load()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px[x, y] = c


def clear_item(img, slot, mode="socket", panel=None):
    """Remove the item drawn in a slot: socket = the socket's own fill (most common corner colour)."""
    ox, oy = slot_origin(slot)
    if mode == "panel":
        restore_panel(img, panel, ox, oy, ox + 15, oy + 15)
        return
    px = img.load()
    if isinstance(mode, tuple):
        c = mode
    else:
        c = Counter([px[ox, oy], px[ox + 15, oy], px[ox, oy + 15], px[ox + 15, oy + 15]]).most_common(1)[0][0]
    fill(img, ox, oy, ox + 15, oy + 15, c)


def clean_label(img, rows):
    """The client draws "Inventory" itself; the picture's copy of the word goes (the plate stays)."""
    top = 17 + rows * 18
    restore_panel(img, gv.panel(rows), 6, top + 1, 58, top + 12)


def clean_counts(img, slots, dy):
    """Stack counts spill one or two px past the slot (digits + shadow). Those pixels take the colour of the
    same spot in a clean slot row dy px away."""
    px = img.load()
    for slot in slots:
        ox, oy = slot_origin(slot)
        for y in range(oy - 1, oy + 18):
            for x in range(ox - 1, ox + 18):
                if px[x, y][:3] in ((255, 255, 255), (63, 63, 63)):
                    px[x, y] = px[x, y + dy]


def clean_ribbon(img):
    """The plate stays (GuiSkin draws the same plate over it), only the title letters go."""
    px = img.load()
    for y in range(2, 18):
        for x in range(img.width):
            if px[x, y] == TITLE_INK:
                px[x, y] = GOLD


def confirm_from(name):
    """B3 / B5 / B6: 27 slots. Cancel 11 (red frame), preview 13 (gold frame), Confirm 15 (green frame)."""
    img, panel = load(name), gv.panel(3)
    clean_ribbon(img)
    clean_label(img, 3)
    restore_panel(img, panel, 4, 19, 171, 31)            # summary line (live)
    fill(img, 80, 36, 97, 52, NAVY_D)                   # preview + its stack count
    clear_item(img, 11, (76, 39, 55, 255))
    clear_item(img, 15, (26, 75, 58, 255))
    return img


def confirm():
    return confirm_from("B3-Listing")


def new_order():
    """B4: Cancel 10, item 12, amount 13, price 14, Confirm 16; the Total box is live inside."""
    img, panel = load("B4-New-order"), gv.panel(3)
    clean_ribbon(img)
    clean_label(img, 3)
    restore_panel(img, panel, 4, 19, 171, 31)
    for s in (10, 12, 13, 14, 16):
        clear_item(img, s, "panel", panel)
    fill(img, 43, 56, 132, 67, NAVY_D)
    return img


def sell():
    """C4: deposits 0-35, Total (static label) + live amount, green Sell area with the info button in 44."""
    img = load("C4-Sell")
    clean_ribbon(img)
    clean_label(img, 5)
    clean_counts(img, range(18), 36)          # rows 2-3 of the picture are empty
    for s in range(36):
        clear_item(img, s)
    px = img.load()
    mint = (124, 248, 188)
    row_bg = Counter(px[x, 97] for x in range(40, 110) if px[x, 97][:3] != mint).most_common(1)[0][0]
    for y in range(92, 104):
        for x in range(44, 112):
            if px[x, y][:3] == mint:
                px[x, y] = row_bg
    # Sell area under the info button: the area is symmetric (x 115..168), the "Sell" label ends at x 142.
    for y in range(90, 106):
        for x in range(152, 168):
            px[x, y] = px[150, y] if x <= 157 else px[283 - x, y]
    return img


def kits():
    """D1: the six cards are drawn live (taxsmp:vk), the Custom bundle (slot 22) is a real item."""
    img, panel = load("D1-Kits"), gv.panel(6)
    clean_ribbon(img)
    clean_label(img, 6)
    for top in CARD_TOPS:
        restore_panel(img, panel, 7, top, 78, top + 33)
        restore_panel(img, panel, 97, top, 168, top + 33)
    fill(img, 80, 54, 94, 69, INK)
    return img


def kit_editor():
    """D4: armor + off hand 0-4, Info 6, Reset 7, Back 8, storage 18-44, hotbar 45-53 (all real items)."""
    img, panel = load("D4-Kit-editor"), gv.panel(6)
    # The live title ("Kit Editor >> <kit>") is often shorter than the picture's "Taxer+", so the picture's own
    # plate would peek out past the drawn one. Rows 2-16 equal D1's outside the plate, and D1's plate ("Kits")
    # is narrower than any kit-editor title, so take the band from there.
    img.paste(load("D1-Kits").crop((0, 2, 176, 17)), (0, 2))
    clean_ribbon(img)
    clean_label(img, 6)
    clean_counts(img, range(36, 54), -36)     # rows 2-3 of the picture (totems) have no counts
    for s in list(range(5)) + list(range(18, 54)):
        clear_item(img, s)
    for s in (6, 7, 8):
        clear_item(img, s, "panel", panel)
    return img


def mix(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)


def card(border, top_fill, bottom=NAVY_D):
    """72x34 card (window x 7..78, rows top..top+33), measured from the approved picture."""
    img = Image.new("RGBA", (72, 34), (0, 0, 0, 0))
    px = img.load()

    def h(x0, x1, y, c):
        for x in range(x0, x1 + 1):
            px[x, y] = c

    h(2, 69, 0, INK)
    h(1, 2, 1, INK), h(3, 68, 1, border), h(69, 70, 1, INK)
    h(0, 1, 2, INK), h(2, 69, 2, top_fill), h(70, 71, 2, INK)
    for y in range(3, 31):
        px[0, y] = INK
        px[1, y] = border
        h(2, 69, y, top_fill if y < 16 else INK if y == 16 else bottom)
        px[70, y] = border
        px[71, y] = INK
    px[1, 31] = INK
    px[2, 31] = border
    h(3, 68, 31, bottom)
    px[69, 31] = border
    h(70, 71, 31, INK)
    h(1, 2, 32, INK), h(3, 68, 32, border), h(69, 70, 32, INK)
    h(2, 69, 33, INK)
    return img


def icon(src, x0, y0, x1, y1, colours):
    out = Image.new("RGBA", (x1 - x0 + 1, y1 - y0 + 1), (0, 0, 0, 0))
    sp, op = src.load(), out.load()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if sp[x, y][:3] in colours:
                op[x - x0, y - y0] = sp[x, y]
    return out


def text_font(top):
    return {"providers": [
        {"type": "space", "advances": {" ": 4}},
        {"type": "bitmap", "file": "minecraft:font/ascii.png", "ascent": 13 - top, "height": 8, "chars": ASCII_ROWS},
    ]}


def main():
    for name, make in (("confirm", confirm), ("new_order", new_order), ("sell", sell), ("kits", kits),
                       ("kit_editor", kit_editor)):
        make().save(OUT / f"{name}.png")
    base = confirm().load()
    for other in ("B5-Purchase", "B6-Delivery"):       # B5 / B6 must share B3's static art
        img = confirm_from(other)
        a = img.load()
        diff = sum(1 for y in range(18, img.height) for x in range(img.width) if a[x, y] != base[x, y])
        print(f"{other}: {diff} px differ from B3 below the ribbon")

    # Kit cards + state icons (font taxsmp:vk): E000 + style * 3 + card row; icons E020 + icon * 3 + card row.
    TEX.mkdir(parents=True, exist_ok=True)
    pic = load("D1-Kits")
    providers = []
    for i, kit in enumerate(list(KIT_STYLES) + ["locked"]):
        if kit == "locked":
            border, top_fill = (61, 92, 152, 255), NAVY
        else:
            c = KIT_STYLES[kit]
            border, top_fill = mix(NAVY, c, 0.7), mix(NAVY_L, c, 0.085)
        file = f"card_{kit.replace('+', 'p')}"
        card(border, top_fill).save(TEX / f"{file}.png")
        for r, top in enumerate(CARD_TOPS):
            providers.append({"type": "bitmap", "file": f"taxsmp:v/{file}.png", "ascent": 13 - top, "height": 34,
                              "chars": [chr(0xE000 + i * 3 + r)]})
    icons = (("ready", icon(pic, 11, 39, 17, 45, {(124, 248, 188)}), 21),
             ("time", icon(pic, 13, 75, 19, 81, {(244, 196, 48)}), 21),
             ("lock", icon(pic, 103, 38, 109, 45, {(183, 201, 232), (8, 16, 34)}), 20))
    for i, (name, img, dy) in enumerate(icons):
        img.save(TEX / f"state_{name}.png")
        for r, top in enumerate(CARD_TOPS):
            providers.append({"type": "bitmap", "file": f"taxsmp:v/state_{name}.png", "ascent": 13 - (top + dy),
                              "height": img.height, "chars": [chr(0xE020 + i * 3 + r)]})
    # E030: the plate's side tab (4 x 9, rows 6-14 of the title band). The Kit Editor title changes length with
    # the kit, so TaxKits draws both tabs next to its plate instead of the art carrying them.
    tab = Image.new("RGBA", (4, 9), (168, 116, 14, 255))
    tab.save(TEX / "plate_tab.png")
    providers.append({"type": "bitmap", "file": "taxsmp:v/plate_tab.png", "ascent": 13 - 6, "height": 9,
                      "chars": [""]})
    (FONTS / "vk.json").write_text(json.dumps({"providers": providers}, indent=2, ensure_ascii=False), encoding="utf-8")

    for top in sorted(set(TEXT_TOPS)):
        (FONTS / f"vt{top}.json").write_text(json.dumps(text_font(top), indent=2, ensure_ascii=False), encoding="utf-8")
    print("vault screens: art x5, vk", len(providers), "glyphs, text fonts",
          ", ".join(f"vt{t}" for t in sorted(set(TEXT_TOPS))))


if __name__ == "__main__":
    main()
