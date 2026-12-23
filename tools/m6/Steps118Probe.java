package qa;

import com.ashenrealms.rpg.gui.*;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.character.CharacterGender;
import org.bukkit.*;
import org.bukkit.inventory.Inventory;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;

public final class Steps118Probe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{verify();}catch(Throwable failure){
                getLogger().log(java.util.logging.Level.SEVERE,"Steps probe failed",failure);
            }
        },60L);
    }
    private void verify()throws Exception{
        if(!Bukkit.getOnlinePlayers().isEmpty())throw new IllegalStateException("Not isolated");
        var key=new NamespacedKey("qa","option");
        var steps=Class.forName("com.ashenrealms.rpg.gui.OriginSteps",true,ClassSelectionGui.class.getClassLoader());
        var gender=steps.getDeclaredMethod("genders",NamespacedKey.class,Race.class,CharacterGender.class,boolean.class);
        var role=ClassSelectionGui.class.getDeclaredMethod("create",NamespacedKey.class,BlacksmithGui.class,long.class,Race.class,boolean.class);
        gender.setAccessible(true);
        role.setAccessible(true);
        if(Race.values().length!=7)throw new IllegalStateException("Race count");
        for(var race:Race.values())for(boolean styled:List.of(true,false)){
            check((Inventory)gender.invoke(null,key,race,null,styled),key,styled,
                    styled?".111.222.".repeat(4):"...........1...2","MALE","FEMALE");
            check((Inventory)role.invoke(null,key,null,0L,race,styled),key,styled,
                    styled?"1122.3344".repeat(4):"..........1.2.3.4","vanguard","arcanist","ranger","warden");
        }
        getLogger().info("Steps118 verified 1512 gender and class slots across 7 races");
    }
    private void check(Inventory inv,NamespacedKey key,boolean styled,String layout,String... ids){
        if(inv.getSize()!=54 || inv.getItem(49).getType()!=Material.GRAY_DYE)throw new IllegalStateException("Layout");
        for(int i=0;i<54;i++){
            var item=inv.getItem(i);
            var meta=item==null?null:item.getItemMeta();
            var actual=meta==null?null:meta.getPersistentDataContainer().get(key,PersistentDataType.STRING);
            int n=i>=layout.length()?-1:layout.charAt(i)-'1';
            if(!Objects.equals(actual,n<0?null:ids[n]))throw new IllegalStateException("Slot "+i+" actual "+actual);
            if(n>=0 && styled && !"ashen:origin_slot".equals(String.valueOf(meta.getItemModel())))
                throw new IllegalStateException("Invisible target "+i);
        }
    }
}
