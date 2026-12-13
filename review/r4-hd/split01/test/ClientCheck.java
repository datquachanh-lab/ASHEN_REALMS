import java.util.UUID;
import net.minecraft.client.util.DefaultSkinHelper;
public class ClientCheck {
 public static void main(String[] args) {
  String[] names={"alex","ari","efe","kai","makena","noor","steve","sunny","zuri"};
  for(int i=0;i<18;i++) {
    var textures=DefaultSkinHelper.getSkinTextures(new UUID(0,i));
    String path=textures.texture().getPath();
    if(!path.equals("textures/entity/player/"+(i<9?"slim":"wide")+"/"+names[i%9]+".png"))throw new AssertionError(path);
    if(i==14 || i==15)System.out.println(i+" "+path);
  }
  System.out.println("18/18 client paths OK");
 }
}
