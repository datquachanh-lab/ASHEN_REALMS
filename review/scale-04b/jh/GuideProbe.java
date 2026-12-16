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
import com.ashenrealms.rpg.database.CraftingBalances;

/** Sandbox only. Renders actual Paper ItemStacks without clicking, spending or issuing items. */
public final class GuideProbe extends JavaPlugin {
    @Override public void onEnable() {
        Bukkit.getScheduler().runTask(this, () -> {
            try { check(); }
            catch (Exception | AssertionError e) {
                getLogger().log(java.util.logging.Level.SEVERE, "JH failed", e);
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

        int[] layout=(int[])slots.get(smith);
        var key=new org.bukkit.NamespacedKey(Bukkit.getPluginManager().getPlugin("AshenRPG"),"blacksmith_action");
        var roles=new java.util.ArrayList<>(List.of(PlayerClass.values()));
        roles.add(null);
        int menus=0, cards=0;
        for (boolean styled : new boolean[]{false,true}) for (var role : roles) {
            String suggested=role==null ? null : "recipe_wpn_"+switch(role) {
                case RANGER -> "ranger_longbow";
                case ARCANIST -> "arcanist_staff";
                case WARDEN -> "warden_tower_mace";
                case VANGUARD -> "vanguard_greatsword";
            };
            var panel=Bukkit.createInventory(null,54);
            var state=new BlacksmithGui.SessionState();
            var choices=new java.util.ArrayList<>(recipes.keySet());
            choices.addFirst(null);
            for(var choice : choices) {
                state.setSelectedRecipeId(choice);
                craft.invoke(smith,panel,state,styled,role);
                if (!java.util.Objects.equals(choice,state.selectedRecipeId())) throw new AssertionError("implicit choice");
                int i=0;
                for(var recipe : recipes.values()) {
                    int slot=layout[i++];
                    var meta=panel.getItem(slot).getItemMeta();
                    var lore=lines(panel,slot);
                    var action=meta.getPersistentDataContainer().get(key,org.bukkit.persistence.PersistentDataType.STRING);
                    if (!("recipe:"+recipe.id()).equals(action)) throw new AssertionError("wrong selection "+action);
                    boolean glow=meta.hasEnchantmentGlintOverride() && meta.getEnchantmentGlintOverride();
                    if(glow!=recipe.id().equals(choice==null?suggested:choice)) throw new AssertionError("glint "+recipe.id());
                    if (meta.hasItemModel()!=styled || styled && !meta.getItemModel().toString().equals("ashen:smith/"+recipe.templateId()))
                        throw new AssertionError("model "+recipe.id());
                    if(lore.stream().filter(x->x.contains("(Tầng ")).count()!=2 ||
                        lore.getFirst().startsWith("★")!=recipe.id().equals(suggested) ||
                        lore.getLast().startsWith("Đã chọn")!=recipe.id().equals(choice))
                        throw new AssertionError(lore.toString());
                    if(choice==null && recipe.id().equals(suggested)) {
                        if(lines(panel,40).stream().noneMatch(x->x.startsWith("★ ") && x.endsWith(recipe.goldCost()+" vàng")))
                            throw new AssertionError("missing price");
                        if(!styled) getLogger().info("JH "+role+" "+slot+" "+lore);
                    }
                    cards++;
                }
                menus++;
            }
        }
        if(menus!=190 || cards!=3420) throw new AssertionError("coverage");
        getLogger().info("JH PASS menus="+menus+" cards="+cards);
    }
}
