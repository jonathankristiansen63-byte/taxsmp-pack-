# Menu buttons

Each RGBA sprite has transparent corners, a raised lower edge and a
dark shadow behind the white symbol. Keep the matching alt_ and standard
sprites in sync (alt_dollar maps to sell and alt_chest maps to amount).
Chart, edit, power and scroll have only alt_ IDs.

32x32 and 256x256 sprites export directly. For Refresh and Sort, `tools/gui.py` adds one transparent pixel on either side and enlarges them by
exactly 2x with nearest-neighbor interpolation for Minecraft's 32x32 textures.
Java and Bedrock use identical exported pixels. Do not use smooth resizing.
