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
public final class PriceProbe extends JavaPlugin {
    @Override public void onEnable() {
        Bukkit.getScheduler().runTask(this, () -> {
            try { check(); }
            catch (Exception | AssertionError e) {
                getLogger().log(java.util.logging.Level.SEVERE, "JD failed", e);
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
        var start=BlacksmithGui.SessionState.class.getDeclaredMethod("startPriceRead");
        var finish=BlacksmithGui.SessionState.class.getDeclaredMethod("finishPriceRead",Object.class,CraftingBalances.class);
        var refresh=BlacksmithGui.class.getDeclaredMethod("renderCraftAction",Inventory.class,
                BlacksmithGui.SessionState.class,PlayerClass.class);
        start.setAccessible(true);
        finish.setAccessible(true);
        refresh.setAccessible(true);
        int checked=0;
        for (boolean styled : new boolean[]{false,true}) {
            var panel=Bukkit.createInventory(null,54);
            for(var recipe : recipes.values()) {
                var state=new BlacksmithGui.SessionState();
                state.setSelectedRecipeId(recipe.id());
                craft.invoke(smith,panel,state,styled,PlayerClass.RANGER);
                var before=panel.getContents();
                for(int i=0;i<before.length;i++) if(before[i]!=null) before[i]=before[i].clone();
                if (!lines(panel,40).contains("Đang kiểm tra số dư…")) throw new AssertionError("initial");
                for(int mode=0;mode<3;mode++){
                    state.setSelectedRecipeId(recipe.id());
                    var snapshot=switch(mode){
                        case 0 -> new CraftingBalances(0,0,0);
                        case 1 -> new CraftingBalances(recipe.goldCost(),recipe.materialAAmount(),recipe.materialBAmount());
                        default -> null;
                    };
                    var ticket=start.invoke(state);
                    if(ticket==null || !(Boolean)finish.invoke(state,ticket,snapshot)) throw new AssertionError("version");
                    refresh.invoke(smith,panel,state,PlayerClass.RANGER);
                    var lore=lines(panel,40);
                    long shortage=lore.stream().filter(x->x.contains(" • thiếu ")).count();
                    long enough=lore.stream().filter(x->x.endsWith(" • đủ")).count();
                    if (shortage!=(mode==0?3:0) || enough!=(mode==1?3:0)
                            || lore.contains("Chưa đọc được số dư. Chọn lại mẫu.")!=(mode==2)
                            || lore.contains("Nhấn để rèn một lần.")!=(mode==1)) throw new AssertionError(lore.toString());
                    for(int i=0;i<before.length;i++)
                        if(i!=40 && !java.util.Objects.equals(panel.getItem(i),before[i])) throw new AssertionError("slot "+i);
                    if (!styled && "wpn_vanguard_greatsword".equals(recipe.templateId()))
                        getLogger().info("JD mode="+mode+" "+lore);
                    checked++;
                }
            }
        }
        if (checked!=108) throw new AssertionError("coverage");
        getLogger().info("JD PASS "+checked);
    }
}
