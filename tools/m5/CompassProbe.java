package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.*;
import com.ashenrealms.rpg.listeners.GuiListener;
import com.ashenrealms.rpg.world.valthera.ValtheraJournal.Directory;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.bukkit.*;
import org.bukkit.entity.Player;
import org.bukkit.event.inventory.*;
import org.bukkit.inventory.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.lang.reflect.Proxy;
import java.nio.file.Path;
import java.util.*;
import static qa.BossHealthProbe.*;

public final class CompassProbe extends JavaPlugin {
    private static final String[] NAMES={"Valthera","Sylvaris","Khazrund","Drak’Gor","Noctharis","Draconis","Aetherion","Eternal Nexus"};
    private final List<Runnable> checks=new ArrayList<>();
    private void fail(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"survey-error compass",e);}
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,this::inspect,140);}
    private void inspect(){
        try{
            check(Boolean.getBoolean("qa.fit") && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755
                && Bukkit.getOnlinePlayers().isEmpty() && Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_summit05","server")),"sandbox");
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            var listener=new GuiListener(core.getCharacterManager(),core.getGuiManager());
            var select=TowerDirectory.class.getDeclaredMethod("select",AshenGuiHolder.class,int.class);
            select.setAccessible(true);
            var plain=PlainTextComponentSerializer.plainText();
            for(int i=0;i<8;i++){
                int exits=i;
                for(boolean active:new boolean[]{true,false}){
                    var menu=TowerDirectory.create(new Directory(50,exits,4,false,50),
                            r->active || r!=TowerDirectory.Gate.values()[exits].route,core.getItemRegistry());
                    var holder=(AshenGuiHolder)menu.getHolder(false);
                    check(menu.getItem(22).getType()==Material.COMPASS,"compass missing");
                    var caption=plain.serialize(menu.getItem(22).getItemMeta().lore().get(1));
                    check(caption.equals(NAMES[i]+" · "+(active?"Nhấn để xem hướng":"Cổng chưa hoạt động")),caption);
                    String mask="";
                    for(int pos=0;pos<=8;pos++){
                        int n=pos==8?i:pos;
                        int slot=pos==8?22:pos==7?31:10+pos;
                        var choice=select.invoke(null,holder,slot);
                        var target=field(choice,"target");
                        var warning=(String)field(choice,"warning");
                        boolean allowed=n<i || (n==i && active);
                        if(allowed){
                            check(target==TowerDirectory.Gate.values()[n] && warning==null,"wrong target");
                            mask+="1";
                        }else{
                            check(target==null && warning.contains(NAMES[n]),"unexpected route");
                            if(n>i)check(warning.contains("Hạ Guardian tầng "+(i+1)),"wrong prerequisite");
                            else check(warning.contains("chưa hoạt động"),"inactive");
                            click(listener,menu,slot,ClickType.LEFT,warning,false);
                            mask+="0";
                        }
                    }
                    getLogger().info("compass-row "+i+" "+active+" "+mask);
                    if(i==0 && active){
                        click(listener,menu,31,ClickType.RIGHT,null,true);
                        click(listener,menu,31,ClickType.SHIFT_LEFT,null,false);
                    }
                }
            }
            Bukkit.getScheduler().runTaskLater(this,()->{
                try{
                    checks.forEach(Runnable::run);
                    getLogger().info("compass-dispatch "+checks.size());
                    getLogger().info("survey-ended summit 16 compass");
                }catch(Throwable e){fail(e);}
            },3);
        }catch(Throwable e){fail(e);}
    }
    private void click(GuiListener listener,Inventory menu,int slot,ClickType type,String warning,boolean replaced){
        var observed=new ArrayList<String>();
        var view=new InventoryView[1];
        Player player=(Player)Proxy.newProxyInstance(Player.class.getClassLoader(),new Class[]{Player.class},
            (p,m,args)->switch(m.getName()){
                case "getOpenInventory"->view[0];
                case "isOnline"->true;
                case "closeInventory"->{observed.add("closed");yield null;}
                case "sendMessage"->{observed.add((String)args[0]);yield null;}
                default->throw new UnsupportedOperationException(m.getName());
            });
        Inventory[] current={menu};
        view[0]=(InventoryView)Proxy.newProxyInstance(InventoryView.class.getClassLoader(),new Class[]{InventoryView.class},
            (p,m,args)->switch(m.getName()){
                case "getPlayer"->player;
                case "getTopInventory"->current[0];
                case "getInventory"->menu;
                case "convertSlot"->slot;
                case "getType"->InventoryType.CHEST;
                default->throw new UnsupportedOperationException(m.getName());
            });
        var event=new InventoryClickEvent(view[0],InventoryType.SlotType.CONTAINER,slot,type,
                type==ClickType.SHIFT_LEFT?InventoryAction.MOVE_TO_OTHER_INVENTORY:InventoryAction.PICKUP_ALL);
        listener.onInventoryClick(event);
        check(event.isCancelled(),"click not cancelled");
        if(replaced)current[0]=Bukkit.createInventory(null,27);
        checks.add(()->check(observed.equals(warning==null?List.of():List.of("closed","§e"+warning)),"dispatch "+observed));
    }
}
