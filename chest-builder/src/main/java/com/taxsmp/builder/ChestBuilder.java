package com.taxsmp.builder;

import java.util.*;
import net.kyori.adventure.key.Key;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.*;
import org.bukkit.*;
import org.bukkit.command.*;
import org.bukkit.entity.Player;
import org.bukkit.event.*;
import org.bukkit.event.inventory.*;
import org.bukkit.inventory.*;
import org.bukkit.plugin.java.JavaPlugin;

public class ChestBuilder extends JavaPlugin implements Listener {
    private final Properties materials = new Properties();
    private final List<String> palette = new ArrayList<>();
    private static final String EDIT = "chestbuilder.edit";
    private static final String ROOT = "menus.";
    private static final String[] COLORS = {"gray","light_gray","black","white"};

    private static final class Screen implements InventoryHolder {
        final String menu;
        final int page, target;
        final boolean editing;
        Inventory inv;
        Screen(String menu, int page, boolean editing, int target) {
            this.menu = menu;
            this.page = page;
            this.editing = editing;
            this.target = target;
        }
        public Inventory getInventory() { return inv; }
        String path(int slot) { return ROOT + menu + ".pages." + page + "." + slot; }
    }

    @Override public void onEnable() {
        try (var in = getResource("buttons.properties")) {
            materials.load(Objects.requireNonNull(in));
        } catch (Exception e) { throw new IllegalStateException(e); }
        materials.stringPropertyNames().stream().sorted()
            .filter(k -> !k.startsWith("alt_") || !materials.containsKey(k.substring(4)))
            .filter(k -> !Set.of("alt_chest","alt_dollar","back_red").contains(k))
            .forEach(palette::add);
        for (String color : COLORS) palette.add(color + "_stained_glass_pane");
        getServer().getPluginManager().registerEvents(this, this);
    }

    private static Component glyph(String value) {
        return Component.text(value, NamedTextColor.WHITE).font(Key.key("taxsmp:builder"))
            .shadowColor(ShadowColor.none());
    }
    private static Component left(int pixels) {
        StringBuilder buf = new StringBuilder();
        for (int bit = 0; pixels > 0; bit++, pixels >>= 1)
            if ((pixels & 1) != 0) buf.append((char)(0xE140 + bit));
        return glyph(buf.toString());
    }
    private static Component header(String title, int page, int count) {
        // Draw from x=5, then print the right counter first so title width can vary.
        String counter = page + " / " + count;
        int width = counter.length() * 6 - 4;
        return left(3).append(glyph("\uE001")).append(left(5 + width))
            .append(Component.text(counter, NamedTextColor.WHITE))
            .append(left(157)).append(Component.text(title, NamedTextColor.WHITE));
    }
    private ItemStack icon(String id) {
        ItemStack item = new ItemStack(Material.valueOf(materials.getProperty(id,id).toUpperCase(Locale.ROOT)));
        item.editMeta(meta -> {
            if (materials.containsKey(id)) meta.setItemModel(new NamespacedKey("taxsmp","b/" + id));
            meta.displayName(label(id.replace("alt_","").replace('_',' ')));
        });
        return item;
    }
    private static Component label(String text) {
        return Component.text(text, NamedTextColor.WHITE).decoration(TextDecoration.ITALIC, false);
    }

    private synchronized void show(Player player, Screen s) {
        String root = ROOT + s.menu;
        int pages = getConfig().getInt(root + ".count");
        if (s.page < 1 || s.page > pages) return;
        boolean picking = s.target >= 0;
        String title = picking ? "Choose a button" : getConfig().getString(root + ".title", s.menu);
        int size = picking ? 36 : 9 * getConfig().getInt(root + ".rows");
        s.inv = Bukkit.createInventory(s, size, header(title,s.page,pages));
        if (picking) {
            for (int i=0; i<palette.size(); i++) s.inv.setItem(i,icon(palette.get(i)));
            ItemStack cancel = icon("back");
            cancel.editMeta(m -> m.displayName(label("Return without changes")));
            s.inv.setItem(35,cancel);
        } else {
            for (int i=0; i<size; i++) {
                String path = s.path(i);
                String id = getConfig().getString(path + ".icon");
                ItemStack item = id == null ? getConfig().getItemStack(path + ".item") : icon(id);
                if (item == null) continue;
                String name = getConfig().getString(path + ".label");
                if (name != null) {
                    item = item.clone();
                    item.editMeta(m -> m.displayName(label(name)));
                }
                s.inv.setItem(i,item);
            }
        }
        player.openInventory(s.inv);
        if (s.editing) player.sendActionBar(Component.text(picking
            ? "Pick an icon or copy an item from your inventory"
            : "Left: choose   Right: clear   Shift + left: test   Shift + right: slot number"));
    }

    @EventHandler public void drag(InventoryDragEvent e) {
        if (e.getView().getTopInventory().getHolder() instanceof Screen) e.setCancelled(true);
    }
    @EventHandler public void click(InventoryClickEvent e) {
        if (!(e.getView().getTopInventory().getHolder() instanceof Screen s)) return;
        e.setCancelled(true);
        if (!(e.getWhoClicked() instanceof Player p) || e.getRawSlot()<0) return;
        if (!e.isLeftClick() && !e.isRightClick()) return;
        int slot = e.getRawSlot();
        boolean right = e.isRightClick(), shift = e.isShiftClick();
        ItemStack copy = e.getCurrentItem() == null ? null : e.getCurrentItem().clone();
        p.getScheduler().run(this, task -> {
            if (p.getOpenInventory().getTopInventory().getHolder() == s)
                handle(p,s,slot,right,shift,copy);
        },null);
    }
    private synchronized void handle(Player p, Screen s, int slot, boolean right, boolean shift, ItemStack copy) {
        boolean admin = p.hasPermission(EDIT);
        if (s.editing && !admin) return;
        if (!admin && !p.hasPermission("chestbuilder.view")) return;
        String base = ROOT + s.menu;
        if (!admin && !getConfig().getBoolean(base+".public")) return;
        if (s.target >= 0) {
            String path = s.path(s.target);
            if (slot < palette.size()) {
                getConfig().set(path,null);
                getConfig().set(path+".icon",palette.get(slot));
            } else if (slot >= s.inv.getSize() && copy != null && !copy.getType().isAir()) {
                getConfig().set(path,null);
                getConfig().set(path+".item",copy);
            } else if (slot != 35) return;
            saveConfig();
            show(p,new Screen(s.menu,s.page,true,-1));
            return;
        }
        if (slot >= s.inv.getSize()) return;
        String path = s.path(slot);
        if (s.editing && shift && right) {
            p.sendMessage("Page "+s.page+", slot "+slot+" | /chestui label "+s.menu+" "+s.page+" "+slot+" Text");
        } else if (s.editing && !shift) {
            if (right) {
                getConfig().set(path,null);
                saveConfig();
                s.inv.clear(slot);
            } else show(p,new Screen(s.menu,s.page,true,slot));
        } else {
            String action = getConfig().getString(path+".action",getConfig().getString(path+".icon",""));
            switch (action) {
                case "exit","back_red","no","alt_power" -> p.closeInventory();
                case "next","prev","back" -> {
                    int page = s.page + (action.equals("next") ? 1 : -1);
                    if (page < 1 && action.equals("back")) p.closeInventory();
                    else show(p,new Screen(s.menu,page,s.editing,-1));
                }
                default -> {
                    if (action.startsWith("cmd ")) {
                        p.closeInventory();
                        p.performCommand(action.substring(4));
                    }
                }
            }
        }
    }

    private static int number(String[] args,int index,int fallback) {
        if (index >= args.length) return fallback;
        try { return Integer.parseInt(args[index]); }
        catch (NumberFormatException e) { return -1; }
    }
    private static boolean reply(Player p,String text) { p.sendMessage(text); return true; }

    @Override public synchronized boolean onCommand(CommandSender sender,Command command,String alias,String[] args) {
        if (!(sender instanceof Player p)) { sender.sendMessage("Run in game."); return true; }
        boolean admin = p.hasPermission(EDIT);
        if (args.length < 2) {
            if (admin) p.sendMessage("""
                /chestui create <id> <rows 1-6> <pages 1-99> <title>
                /chestui edit <id> [page]    |    /chestui title <id> <title>
                /chestui label <id> <page> <slot> <text>
                /chestui action <id> <page> <slot> <next|prev|exit|back|none|cmd command>
                /chestui public <id> <on|off>""");
            return reply(p,"/chestui open <id> [page]");
        }
        String op=args[0], id=args[1];
        if (!id.matches("[a-z0-9_-]{1,32}")) return reply(p,"Use a short lowercase menu ID.");
        String root=ROOT+id;
        if (!admin && !(op.equals("open") && p.hasPermission("chestbuilder.view")
            && getConfig().getBoolean(root+".public"))) return reply(p,"Menu unavailable.");
        if (op.equals("create") || op.equals("title")) {
            boolean create=op.equals("create");
            if (getConfig().contains(root)==create) return reply(p,create ? "ID already in use." : "Unknown ID.");
            int start=create?4:2;
            if (args.length<=start) return reply(p,"Add a title.");
            String title=String.join(" ",Arrays.copyOfRange(args,start,args.length));
            if (!title.matches("[ -~]{1,19}")) return reply(p,"Use 1-19 plain ASCII characters.");
            if (create) {
                int rows=number(args,2,0), pages=number(args,3,0);
                if (rows<1 || rows>6 || pages<1 || pages>99) return reply(p,"Choose 1-6 rows and 1-99 pages.");
                getConfig().set(root+".rows",rows);
                getConfig().set(root+".count",pages);
            }
            getConfig().set(root+".title",title);
            saveConfig();
            show(p,new Screen(id,1,true,-1));
            return true;
        }
        if (!getConfig().contains(root)) return reply(p,"Unknown ID.");
        if (op.equals("public") && args.length==3 && Set.of("on","off").contains(args[2])) {
            getConfig().set(root+".public",args[2].equals("on"));
            saveConfig();
            return reply(p,"Public access "+args[2]);
        }
        int page=number(args,2,1);
        if (page<1 || page>getConfig().getInt(root+".count")) return reply(p,"Invalid page.");
        Screen s=new Screen(id,page,!op.equals("open"),-1);
        if (op.equals("edit") || op.equals("open")) {
            show(p,s);
            return true;
        }
        if (args.length>=5 && (op.equals("label") || op.equals("action"))) {
            int slot=number(args,3,-1);
            if (!getConfig().contains(s.path(slot))) return reply(p,"Choose a populated slot (zero-based).");
            String value=String.join(" ",Arrays.copyOfRange(args,4,args.length));
            if (op.equals("action") && !Set.of("next","prev","exit","back","none").contains(value)
                && !value.matches("cmd [^/ ].*")) return reply(p,"Use next, prev, exit, back, none or cmd followed by a player command without slash.");
            getConfig().set(s.path(slot)+"."+op,value);
            saveConfig();
            return reply(p,"Saved.");
        }
        return reply(p,"Run /chestui for help.");
    }
}
