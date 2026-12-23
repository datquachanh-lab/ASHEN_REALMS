package qa;

import fr.xephi.authme.message.MessageKey;
import fr.xephi.authme.message.Messages;
import org.bukkit.Bukkit;
import org.bukkit.entity.Player;
import org.bukkit.plugin.java.JavaPlugin;
import java.lang.reflect.Proxy;
import java.util.Locale;
import java.nio.file.*;
import java.util.*;

public final class Auth105Probe extends JavaPlugin {
    @Override public void onEnable(){
        try{
            var auth=Objects.requireNonNull(Bukkit.getPluginManager().getPlugin("AuthMe"));
            var injector=auth.getClass().getDeclaredField("injector");
            injector.setAccessible(true);
            var container=injector.get(auth);
            var messages=(Messages)injector.getType().getMethod("getIfAvailable",Class.class).invoke(container,Messages.class);
            var keys=Files.readAllLines(Path.of("../keys.txt"));
            List<String> output=new ArrayList<>();
            for(String locale:List.of("vi_VN","en_US")){
                var viewer=(Player)Proxy.newProxyInstance(Player.class.getClassLoader(),new Class<?>[]{Player.class},
                        (o,m,a)->switch(m.getName()){
                            case "getLocale" -> locale;
                            case "locale" -> Locale.forLanguageTag(locale.replace('_','-'));
                            case "getName","getDisplayName" -> "Probe105";
                            case "isOnline" -> true;
                            default -> throw new IllegalStateException(m.getName());
                        });
                for(String key:keys){
                    var field=Arrays.stream(MessageKey.values()).filter(k->key.equals(k.getKey())).findFirst().orElseThrow(()->new IllegalStateException(key));
                    var lines=messages.retrieve(field,viewer);
                    output.add(locale+"\t"+key+"\t"+String.join("%nl%",lines));
                }
            }
            Files.write(Path.of("../rendered.txt"),output,StandardOpenOption.CREATE_NEW);
            getLogger().info("Auth105 resolved "+output.size());
        }catch(Exception e){throw new IllegalStateException(e);}
    }
}
