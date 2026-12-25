# ChestBuilder

Install [ChestBuilder.jar](../dist/ChestBuilder.jar) in the backend plugins directory on Paper or Folia 1.21.11 and restart. Use the matching [Java resource pack](../dist/TaxSMP-Pack.zip) for the gray header and button models. Build with JDK 21 or newer and `mvn -f chest-builder/pom.xml package`. The editor is a standalone plugin and leaves existing menus alone.

## Make a menu in game

As an operator, run `/chestui create market 6 2 Auction House`. This creates a private six-row menu with two pages. Choose 1–6 rows and 1–99 pages at creation. Titles support up to 19 printable ASCII characters. Menu IDs use lowercase letters, numbers, hyphens and underscores.

- Left-click a slot. Pick a button or glass filler, or click an item in your inventory to copy it. The arrow in the bottom right of the picker cancels.
- Right-click a slot to clear it. Changes save immediately in `plugins/ChestBuilder/config.yml`.
- Shift-right-click for a slot number. The upper left is 0. Shift-left-click tests an action as yourself, including any command you assigned.
- Put Next in slot 53. Run `/chestui edit market 2` and place Previous in slot 45. Put Exit wherever you like.
- Run `/chestui open market` for a read-only preview. Use `/chestui edit market 1` to resume.
- Rename a menu with `/chestui title market Market` or a button with `/chestui label market 1 53 More listings`.

## Actions and access

Next and Previous change pages. Back returns to the previous page or closes page one. Exit, No and Power close the inventory. Other icons are decorative until assigned. This editor does not implement a trading system.

Use `/chestui action market 1 4 cmd spawn` to have the visitor run /spawn with their own permissions. Use a command without a leading slash. You can replace `cmd spawn` with `next`, `prev`, `back`, `exit` or `none`. Replacing a slot also clears its custom action and label.

Editors need `chestbuilder.edit` (operators by default). Use `/chestui public market on` to let players with `chestbuilder.view` (everyone by default) run `/chestui open market`. Use `off` to restrict access again. Only copy items you want visitors to see.
