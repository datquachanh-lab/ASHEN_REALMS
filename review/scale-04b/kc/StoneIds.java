import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.Bootstrap;
import net.minecraft.SharedConstants;
public class StoneIds {
 public static void main(String[] args){
 SharedConstants.tryDetectVersion();
 Bootstrap.bootStrap();
 var reg=BuiltInRegistries.ITEM;
 for(String arg:args) Bootstrap.STDOUT.println(reg.getKey(reg.byId(Integer.parseInt(arg))));
 }
}