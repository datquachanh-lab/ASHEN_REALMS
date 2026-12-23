package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.items.ItemRegistry;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.event.ClickEvent;
import net.kyori.adventure.text.serializer.gson.GsonComponentSerializer;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;

public final class Hunt122Probe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try { verify(); } catch(Throwable t) {
                getLogger().log(java.util.logging.Level.SEVERE,"Reward component failure",t);
            }
        },60L);
    }

    private void verify() throws Exception {
        if(!Bukkit.getOnlinePlayers().isEmpty())throw new IllegalStateException("Isolation");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var items=Objects.requireNonNull(core.getItemRegistry());
        var loader=core.getClass().getClassLoader();
        String path="com.ashenrealms.rpg.listeners.HuntMessages$";
        var total=Class.forName(path+"Total",true,loader);
        var award=Class.forName(path+"Award",true,loader);
        var init=total.getDeclaredConstructor(long.class,int.class);
        var sample=award.getDeclaredConstructor(UUID.class,long.class,long.class,long.class,long.class,Map.class);
        var add=total.getDeclaredMethod("add",award);
        var message=total.getDeclaredMethod("message",ItemRegistry.class);
        for(var member:List.<java.lang.reflect.AccessibleObject>of(init,sample,add,message))member.setAccessible(true);
        var gson=GsonComponentSerializer.gson();
        for(boolean shared:List.of(true,false)){
            var batch=init.newInstance(1L,0);
            var input=sample.newInstance(UUID.randomUUID(),1L,shared?0L:13L,shared?12L:0L,shared?0L:11L,
                    shared?Map.of():Map.of("mat_floor_02",1,"stone_t3",2));
            add.invoke(batch,input);
            add.invoke(batch,input);
            var original=(Component)message.invoke(batch,items);
            var restored=gson.deserialize(gson.serialize(original));
            if(!original.equals(restored))throw new IllegalStateException("Formatting changed");
            var expectedColor=shared?net.kyori.adventure.text.format.NamedTextColor.AQUA
                    :net.kyori.adventure.text.format.NamedTextColor.GOLD;
            if(restored.children().stream().noneMatch(c->expectedColor.equals(c.color()) &&
                    PlainTextComponentSerializer.plainText().serialize(c).contains(shared?"XP đội":"vàng")))
                throw new IllegalStateException("Missing reward color");
            String line=PlainTextComponentSerializer.plainText().serialize(restored);
            if(!line.contains("PHẦN THƯỞNG") || !ClickEvent.runCommand("/ashen hunt history").equals(
                    restored.children().getLast().clickEvent()))throw new IllegalStateException(line);
            if(shared){
                if(!line.contains("+12 XP đội") || line.contains("vàng") || line.contains("×"))throw new IllegalStateException(line);
            }else if(!line.contains("+13 XP") || !line.contains("+11 vàng") ||
                     !line.contains("Mossy Stone Core ×1") || !line.contains("Đá T3 ×2"))throw new IllegalStateException(line);
            getLogger().info("Synthetic "+line.replace('\n','|'));
        }
        getLogger().info("Hunt122 verified personal and shared components");
    }
}
