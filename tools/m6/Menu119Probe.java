package qa;

import com.ashenrealms.rpg.character.SelectionResult;
import com.ashenrealms.rpg.commands.AshenCommand;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.serializer.gson.GsonComponentSerializer;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;

public final class Menu119Probe extends JavaPlugin {
    public void onEnable() {
        Bukkit.getScheduler().runTaskLater(this,()->{
            try { verify(); } catch (Throwable t) {
                getLogger().log(java.util.logging.Level.SEVERE,"Navigation check failed",t);
            }
        },60L);
    }
    private void verify() throws Exception {
        if(!Bukkit.getOnlinePlayers().isEmpty())throw new IllegalStateException("Isolation");
        var command=Objects.requireNonNull(Bukkit.getPluginCommand("ashen"));
        if(!command.getPlugin().getName().equals("AshenRPG"))throw new IllegalStateException("Wrong command");
        var loader=AshenCommand.class.getClassLoader();
        var view=Class.forName("com.ashenrealms.rpg.commands.AdventureMenu",true,loader);
        var access=Class.forName(view.getName()+"$Access",true,loader);
        var ctor=access.getDeclaredConstructor(boolean.class,boolean.class,boolean.class,boolean.class,boolean.class);
        ctor.setAccessible(true);
        var render=view.getDeclaredMethod("render",access,SelectionResult.class,boolean.class,boolean.class);
        render.setAccessible(true);
        var json=GsonComponentSerializer.gson();
        var plain=PlainTextComponentSerializer.plainText();
        int count=0;
        for(var state:List.of(SelectionResult.CHARACTER_NOT_LOADED,SelectionResult.RACE_REQUIRED,
                SelectionResult.SUCCESS,SelectionResult.LEVEL_TOO_LOW,SelectionResult.TUTORIAL_NOT_COMPLETED,
                SelectionResult.ALREADY_SELECTED)){
            for(int m=0;m<32;m++){
                var permissions=ctor.newInstance((m&1)!=0,(m&2)!=0,(m&4)!=0,(m&8)!=0,(m&16)!=0);
                for(boolean nexus:List.of(true,false))for(boolean missing:List.of(true,false)){
                    var original=(Component)render.invoke(null,permissions,state,missing,nexus);
                    var restored=json.deserialize(json.serialize(original));
                    String text=plain.serialize(restored);
                    if(!text.equals(plain.serialize(original)) || text.contains("�") || !text.startsWith("✦ ASHEN REALMS"))
                        throw new IllegalStateException("Text mismatch");
                    var links=restored.children().stream().filter(c->c.clickEvent()!=null).toList();
                    if(!links.equals(original.children().stream().filter(c->c.clickEvent()!=null).toList()))
                        throw new IllegalStateException("Button mismatch");
                    if(m==31 && state==SelectionResult.ALREADY_SELECTED && !missing){
                        String expected=nexus?"/ashen tower next":"/ashen quest guide";
                        if(!expected.equals(links.getFirst().clickEvent().value()))throw new IllegalStateException("Route");
                        getLogger().info("Example "+text.replace('\n','|'));
                    }
                    count++;
                }
            }
        }
        getLogger().info("Menu119 round trips "+count);
    }
}
