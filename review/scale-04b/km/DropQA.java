package qa;
import java.util.*;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.entity.*;
import org.bukkit.inventory.ItemStack;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.java.JavaPlugin;
import com.ashenrealms.rpg.AshenRPG;

public final class DropQA extends JavaPlugin implements Listener {
    private final UUID owner=UUID.fromString("597b8668-c570-3381-8404-90fc22d4c220");
    private final Map<String,Integer> before=new TreeMap<>();
    private final Set<String> picked=new HashSet<>();
    private AshenRPG core;
    private boolean keep,done;
    private int clock,stage,start,events;
    private Location origin;
    void check(boolean ok,String msg){if(!ok)throw new IllegalStateException(msg);}
    void log(String s){getLogger().info("JT "+Bukkit.getCurrentTick()+" "+s);}
    public void onEnable(){
        String path=getDataFolder().getAbsolutePath().replace('\\','/');
        keep=path.endsWith("/m3_km_hold/server/plugins/DropQA");
        check(keep||path.endsWith("/m3_km_return/server/plugins/DropQA"),"sandbox");
        core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        check(core.isEnabled()&&Bukkit.getIp().equals("127.0.0.1")&&Bukkit.getPort()==25719,"guard");
        Bukkit.getPluginManager().registerEvents(this,this);
        Bukkit.getScheduler().runTaskTimer(this,()->{
            var p=Bukkit.getPlayer(owner);
            if(p==null||done)return;
            try{step(p);}catch(Exception ex){done=true;log("ABORT "+ex);p.sendMessage("JT_ABORT");}
        },1,1);
    }
    String read(ItemStack i,Map<String,Integer> found){
        if(i==null||!i.hasItemMeta())return null;
        var tags=i.getItemMeta().getPersistentDataContainer();
        var id=tags.get(new NamespacedKey(core,"item_instance_id"),PersistentDataType.STRING);
        if(id==null)return null;
        var rev=tags.get(new NamespacedKey(core,"item_revision"),PersistentDataType.INTEGER);
        check(i.getAmount()==1&&owner.toString().equals(tags.get(new NamespacedKey(core,"item_owner"),PersistentDataType.STRING))
                &&Long.valueOf(1).equals(tags.get(new NamespacedKey(core,"character_generation"),PersistentDataType.LONG))
                &&rev!=null&&found.put(id,rev)==null,"custody "+id);
        return id;
    }
    Map<String,Integer> bag(Player p){
        Map<String,Integer> m=new TreeMap<>();
        for(var i:p.getInventory().getContents())read(i,m);
        return m;
    }
    @EventHandler(priority=EventPriority.MONITOR,ignoreCancelled=true)
    public void died(PlayerDeathEvent e){
        if(!e.getEntity().getUniqueId().equals(owner))return;
        events++;
        var drops=new TreeMap<String,Integer>();
        for(var i:e.getDrops())read(i,drops);
        log("EVENT keep="+e.getKeepInventory()+" drops="+drops);
        if(e.getKeepInventory()!=keep||(!keep&&!drops.equals(before)))events=-100;
    }
    @EventHandler(priority=EventPriority.MONITOR,ignoreCancelled=true)
    public void pickup(EntityPickupItemEvent e){
        if(!e.getEntity().getUniqueId().equals(owner))return;
        var id=read(e.getItem().getItemStack(),new TreeMap<>());
        if(id!=null){
            log("PICK "+id+" entity="+e.getItem().getUniqueId());
            if(!picked.add(id))events=-100;
        }
    }
    void step(Player p){
        check(++clock<840,"timeout");
        if(clock<80)return;
        var gear=core.getEquipmentManager().getEffectiveLoadout(owner);
        if(stage==0){
            check(!p.isDead()&&p.getWorld().getName().equals("floor_01_valthera")&&gear.slots().size()==7,"initial");
            before.putAll(bag(p));
            check(gear.weapon().orElseThrow().instanceId().toString().equals(read(p.getInventory().getItem(0),new TreeMap<>())),"pin");
            check(before.size()==9&&p.getWorld().setGameRule(GameRule.KEEP_INVENTORY,keep),"setup");
            origin=p.getLocation();
            log("BEFORE "+before);
            start=clock;stage=1;p.setHealth(0);return;
        }
        if(clock-start<14)return;
        check(events==1,"death count "+events);
        if(stage==1){
            check(p.isDead(),"death");
            var map=new TreeMap<String,Integer>();
            for(var drop:origin.getWorld().getEntitiesByClass(Item.class)){
                var id=read(drop.getItemStack(),map);
                if(id!=null)log("GROUND "+id+" entity="+drop.getUniqueId());
            }
            log("GROUND_PDC "+map);
            check(keep?map.isEmpty():map.equals(before),"ground");
            stage=2;start=clock;p.spigot().respawn();return;
        }
        if(p.isDead())return;
        var current=bag(p);
        if(!keep&&current.size()<9){
            if((clock-start)%10!=0)return;
            for(var drop:origin.getWorld().getEntitiesByClass(Item.class)){
                var id=read(drop.getItemStack(),new TreeMap<>());
                if(id!=null&&before.containsKey(id)){
                    check(!current.containsKey(id),"duplicate");p.teleport(drop.getLocation());return;
                }
            }
            return;
        }
        check(current.keySet().equals(before.keySet()),"missing");
        if(stage==2){
            check(keep?picked.isEmpty():picked.equals(before.keySet()),"pickup events");
            log("RECOVERED "+current+" slots="+gear.slots().keySet());
            stage=3;start=clock;return;
        }
        if(stage==3&&clock-start>48){
            log("STABLE "+current+" slots="+gear.slots().keySet());
            p.sendMessage(keep?"JT_KEEP":"JT_RETURN");stage=4;
        }
        if(stage==4&&gear.slots().size()==7&&clock-start>80){
            for(int i=0;i<36;i++){
                String iid=read(p.getInventory().getItem(i),new TreeMap<>());
                if(iid!=null)log("LOCATION "+i+" "+iid);
            }
            log("RESTORED "+current+" stats="+core.getStatManager().getStats(owner).orElseThrow().getFinalStats());
            p.sendMessage("JT_DONE");done=true;
        }
    }
}