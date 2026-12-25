# TaxSMP Resource Pack

The server resource pack for TaxSMP (Java Edition 1.20 – 26.x).

**Download link** (what Velocity sends to players):

```
https://raw.githubusercontent.com/jonathankristiansen63-byte/taxsmp-pack-/main/dist/TaxSMP-Pack.zip
```

## What's in it

| Feature | How it works |
|---|---|
| TaxSMP logo at the top of the **tab list** | Font character `` draws the logo. Put it in the TAB header (see below). |
| **Pause menu** (Esc): logo right above "Back to Game", yellow "ᴄᴏᴍᴇ ʙᴀᴄᴋ ꜱᴏᴏɴ...." Disconnect button, banner under it | Drawn with font characters inside the button labels. Made by `tools/pause_menu.py`, see below. Preview: `preview/pause-menu.png` |
| Pack icon | `pack/pack.png` |

## Folder layout

```
pack/                     <- the actual resource pack (edit files here)
  pack.mcmeta
  pack.png                <- icon shown in the pack list
  assets/minecraft/font/default.json   <- logo characters (size + position)
  assets/minecraft/lang/en_us.json     <- text overrides (copied to all languages on build)
  assets/taxsmp/textures/font/logo.png <- the logo image (max 256x256)
build.py                  <- builds dist/TaxSMP-Pack.zip
dist/                     <- built zip + its SHA-1 (don't edit by hand)
src/                      <- full-size original artwork
server-plugin/            <- TaxSMP backend plugin source (shop, auction, orders, economy)
dist/TaxSMP.jar            <- built backend plugin for Paper / Folia 1.21.11
```

## Shop and orders menus

The backend plugin uses the `taxsmp:gui` font for gray menu panels, inset item slots,
button strips and centered title plates. The shop quantity controls use red minus
and green plus icons. Orders use matching navigation, search, sort, filter, refresh,
confirm and cancel icons; the existing new-order slot uses a green plus.
Auction and orders use a centered 7x3 item grid with a full empty spacer row
above the controls. Shop, sell and sell-multiplier retain their internal layouts.
All these Java menus have matching silver bevels and a highlighted gray toolbar.
Bedrock keeps
the normal chest window; install the separate Bedrock button pack below for its
custom item icons. Menu title artwork and scoreboard pictures remain Java-only.
The Java ping line uses a compass item icon.

Build the backend with `mvn -f server-plugin/pom.xml package` (JDK 21 or newer).
Install `dist/TaxSMP.jar` in the backend server's `plugins/` directory and restart.
Keep the existing `plugins/TaxSMP/config.yml`; the public default config contains
example database settings, with MySQL disabled until configured.

To regenerate GUI assets, run `python tools/gui.py "path/to/client.jar"` with a
Minecraft client jar containing the vanilla `generic_54.png` texture, then `python build.py`.
The approved pixel sprites for **plus, minus, yes, no, search, sort, back, refresh,
next, previous, mine, filter and information** are stored in
`src/gui-buttons-pixel/`. These PNGs have real alpha transparency, including the
cut corners; their black outlines and colored icon shadows are part of the buttons.
They are centered on a transparent 16x16 canvas and exported at 32x32 using
nearest-neighbor sizing, preserving the exact colors and hard pixel edges.
No background rectangle, glow or white smudges are included.

To rebuild these sprites, run `python tools/gui.py --pixel-buttons-only`,
then `python build.py` and `python tools/bedrock_buttons.py`.
The full GUI generator also uses these source sprites, so future rebuilds retain them.

### Alternate menu buttons

Use these item models on the indicated materials for Geyser compatibility.
The raised 14x16 sprites use the same 32x32 export as the original buttons.
Search, filter, info, next, prev, yes, no and plus also use this artwork under
their standard IDs. The dollar and chest appear as `taxsmp:b/sell` (gold ingot)
and `taxsmp:b/amount` (chest). Chart, edit, power and scroll are available
under the alternate IDs only.

| Item model | Material |
|---|---|
| `taxsmp:b/alt_info` | book, lime_stained_glass_pane, gray_stained_glass_pane |
| `taxsmp:b/alt_plus` | lime_stained_glass_pane |
| `taxsmp:b/alt_power` | red_dye |
| `taxsmp:b/alt_scroll` | paper |
| `taxsmp:b/alt_search` | oak_sign |
| `taxsmp:b/alt_prev` | arrow |
| `taxsmp:b/alt_next` | arrow |
| `taxsmp:b/alt_yes` | lime_stained_glass_pane, green_stained_glass_pane, lime_dye |
| `taxsmp:b/alt_no` | red_stained_glass_pane, red_dye, red_terracotta |
| `taxsmp:b/alt_chest` | chest |
| `taxsmp:b/alt_chart` | map |
| `taxsmp:b/alt_filter` | hopper |
| `taxsmp:b/alt_edit` | writable_book |
| `taxsmp:b/alt_dollar` | gold_ingot |

The red exit door uses `taxsmp:b/exit` and `taxsmp:b/back_red`. The blue back arrow
uses `taxsmp:b/back`. For Geyser, use a red stained glass pane for all three and
`taxsmp:b/drop` on a dropper.

## Bedrock pack for Geyser-Velocity

The separate `dist/TaxSMP-Bedrock-Buttons.mcpack` contains 32 button icons
and five RTP artwork icons, including the generated green plus and red minus.
Copy it into each proxy's
`plugins/Geyser-Velocity/packs/` folder, and copy `dist/taxsmp-buttons-geyser.json`
into `plugins/Geyser-Velocity/custom_mappings/`. Enable custom content and restart
the proxies. Version 1.1.0 also contains the ban mace, red/black panes, shaking
floor pieces, mute chains and padlock, plus ban audio. Moderation effects require
the matching backend plugin and TaxSMP Bedrock FX proxy/Geyser bridge; see
[the Bedrock install guide](bedrock/README.md) for requirements.

Build with `python tools/bedrock_buttons.py`. Bedrock scoreboard text does not
depend on a custom font pack. The Java Velocity PackLoader remains separate.

## RTP artwork menus

`dist/FoliaRTP.jar` adds three dimension cards and a two-region map to the uploaded
FoliaRTP plugin. Overworld and Nether offer EU Central and NA East; End's map offers
only EU Central. Bedrock uses working native inventory buttons with matching
artwork icons. See [installation and build instructions](rtp-ui/README.md).

## Chicken tools

The Chicken Sell Axe, Tree Chopper, Drill and Shovel have animated 32x32 textures
(gold shine, spinning drill bit, running chainsaw chain) and thicker 3D models in the
hand. Preview: `preview/chicken-tools.png`. They are drawn by `tools/chicken_tools.py`
from the ChatGPT references in `src/chicken/` (prompts in `src/chicken/PROMPTS.md`);
run it, then `python build.py` and `python tools/bedrock_buttons.py`.

The four plugins (source in `chicken-plugins/`, build with
`mvn -f chicken-plugins/pom.xml package`) set the item look when a tool is made, give
silently, and the Tree Chopper only cuts the one tree it hits, with that tree's own leaves.
`dist/TaxSMP.jar` gives tools made by the old plugins the same look.

Install order on a live network:
1. Push this pack first and let the proxies pick it up (or `/taxpack reload`).
2. Then put `dist/TaxSMP.jar` and the four chicken jars (`ChickenSellAxe.jar`,
   `chickenaxe-plugin-1.0-SNAPSHOT.jar`, `chicken-pickaxe-1.0.0.jar`,
   `ChickenShovel-1.0.0.jar`, same names as the old ones) on the backend and restart.
   Before the pack is out, players would see a missing texture on new tools.
3. For Bedrock, update the Geyser pack and mappings as described above.

## Velocity plugin (TaxSMP PackLoader)

`velocity-plugin/TaxSMP-PackLoader.jar` sends this pack to players **once**, when they join.
Switching between NA and EU doesn't send it again, so there's no reload.

- Put the jar in `plugins/` on **both** proxies and restart them. Needs Velocity 4.2+ (Java 25).
- Players stay on the joining screen until the pack has loaded, so they can't play without it.
  If they decline, or don't answer within 2 minutes, they get kicked (`accept-timeout-seconds`, `kick-message`).
  Bedrock players are skipped if Floodgate is installed.
- It reads the newest pack from this repo by itself, checking every 10 minutes.
  Run `/taxpack reload` to grab a new version right away. `/taxpack` shows the version in use.
  Both commands need the `taxsmp.packloader.admin` permission.
- Settings: `plugins/taxsmp-packloader/config.yml`.
- Source code: `velocity-plugin/`. Build it with `mvn package` (JDK 25).

The NA and EU servers must **not** send a pack themselves: leave `resource-pack=` empty in their `server.properties`.

## Making changes

1. Edit or add files in `pack/`.
2. Push to `main`. GitHub Actions runs `build.py` and commits the new `dist/TaxSMP-Pack.zip` for you.
   (Or run `python build.py` yourself and commit `dist/` too.)
3. Within 10 minutes both proxies pick up the new version for new joins (or run `/taxpack reload`).

Rules the build checks for you:
- Each font image must be **256x256 or smaller**.
- In `default.json`, `ascent` can't be bigger than `height`.

## Tab list (TAB plugin)

The logo is 56 px tall, so it needs **6 empty lines** under it or the player list covers it.
Keep the `&f` in front of the character; any other color tints the logo.
The character has to be in **double quotes** so YAML turns `` into the real character.

```yaml
header-footer:
  enabled: true
  designs:
    default:
      header:
      - "&f"
      - ''
      - ''
      - ''
      - ''
      - ''
      - ''
```

To make the logo bigger or smaller, change `height` for `` in
`pack/assets/minecraft/font/default.json` and add or remove empty lines (one line = 9 px).

## Pause menu

A server pack can't add things to the pause menu, so the pictures are font characters inside
the button labels (`menu.returnToGame` and `menu.disconnect` in the lang file). Space characters
move them to exact spots relative to their button, so they stay in place on any screen size.
The "Game Menu" title is hidden.

Don't edit those lang lines or `font/default.json` by hand. Change the settings at the top of
`tools/pause_menu.py` (sizes, colors, button text) or the artwork in `src/`, then run it.
It needs a Minecraft 26.3 client jar to measure the text exactly:

```
python tools/pause_menu.py "path/to/26.3.jar"
python build.py
```

It also draws `preview/pause-menu.png` so you can check the result before pushing.
