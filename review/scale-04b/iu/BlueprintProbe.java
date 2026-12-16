package com.ashenrealms.qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.BlacksmithGui;
import com.ashenrealms.rpg.crafting.CraftingRecipeRegistry;
import com.ashenrealms.rpg.classes.PlayerClass;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.bukkit.Bukkit;
import org.bukkit.inventory.Inventory;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.List;

/** Sandbox only. Renders actual Paper ItemStacks without clicking, spending or issuing items. */
public final class BlueprintProbe extends JavaPlugin {
    @Override public void onEnable() {
        Bukkit.getScheduler().runTask(this, () -> {
            try { check(); }
            catch (Exception | AssertionError e) {
                getLogger().log(java.util.logging.Level.SEVERE, "IU failed", e);
            }
        });
    }

    private static List<String> lines(Inventory inv, int slot) {
        return inv.getItem(slot).getItemMeta().lore().stream()
                .map(PlainTextComponentSerializer.plainText()::serialize).toList();
    }

    private void check() throws Exception {
        if (!"127.0.0.1".equals(Bukkit.getIp()) || Bukkit.getPort()!=25719
                || !Bukkit.getOnlinePlayers().isEmpty()) throw new AssertionError("isolation");
        var smith=((AshenRPG) Bukkit.getPluginManager().getPlugin("AshenRPG")).getBlacksmithGui();
        var craft=BlacksmithGui.class.getDeclaredMethod("renderCraftTab",Inventory.class,
                BlacksmithGui.SessionState.class,boolean.class,PlayerClass.class);
        var field=BlacksmithGui.class.getDeclaredField("recipeRegistry");
        var slots=BlacksmithGui.class.getDeclaredField("CONTENT_SLOTS");
        craft.setAccessible(true);
        field.setAccessible(true);
        slots.setAccessible(true);
        var recipes=((CraftingRecipeRegistry)field.get(smith)).getRecipes();
        if (recipes.size()!=18) throw new AssertionError("unexpected recipes");
        for (boolean styled : new boolean[]{false,true}) {
            var panel=Bukkit.createInventory(null,54);
            int i=0;
            for(var recipe : recipes.values()) {
                var state=new BlacksmithGui.SessionState();
                state.setSelectedRecipeId(recipe.id());
                craft.invoke(smith,panel,state,styled,PlayerClass.RANGER);
                var preview=lines(panel,((int[])slots.get(null))[i++]);
                var action=lines(panel,40);
                var stats=preview.stream().filter(s -> s.startsWith("Gốc: ") || s.startsWith("Sức mạnh")).toList();
                var cost="Chi phí: "+recipe.goldCost()+" vàng";
                if (stats.isEmpty() || !action.containsAll(stats) || !preview.contains(cost)
                        || !action.contains(cost) || !preview.getLast().startsWith("Đã chọn"))
                    throw new AssertionError(recipe.id()+" "+preview+" "+action);
                if (recipe.templateId().equals("armor_ashen_helmet") || recipe.templateId().equals("wpn_vanguard_greatsword"))
                    getLogger().info("IU styled="+styled+" "+action);
            }
            getLogger().info("IU checked="+i+" styled="+styled);
        }
        getLogger().info("IU PASS");
    }
}
