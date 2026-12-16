package qa;
import java.util.UUID;
import org.bukkit.*;
import org.bukkit.entity.Player;
import org.bukkit.plugin.java.JavaPlugin;
import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.items.EquipmentSlot;

public final class RubyQA extends JavaPlugin {
    final UUID owner=UUID.fromString("597b8668-c570-3381-8404-90fc22d4c220");
    final UUID weapon=UUID.fromString("ec2f42b0-501a-37a1-b133-1a2f3d568276");
    AshenRPG core;
    int count, revision;
    boolean funded, done;
    void check(boolean test,String message){if(!test)throw new IllegalStateException(message);}
    void log(String message){getLogger().info("JO "+Bukkit.getCurrentTick()+" "+message);}
    public void onEnable(){
        check(getDataFolder().toPath().toAbsolutePath().normalize().toString().replace('\\','/').endsWith("/m3_ruby/server/plugins/RubyQA"),"sandbox");
        core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        check(core.isEnabled()&&Bukkit.getIp().equals("127.0.0.1")&&Bukkit.getPort()==25719,"guard");
        Bukkit.getScheduler().runTaskTimer(this,()->{
            if(done)return;
            try{step();}catch(Exception ex){done=true;log("ABORT "+ex);var p=Bukkit.getPlayer(owner);if(p!=null)p.sendMessage("JO_ABORT");}
        },1,1);
        log("ARMED");
    }
    void step(){
        Player p=Bukkit.getPlayer(owner);
        if(p==null)return;
        if(++count>900)throw new IllegalStateException("timeout");
        if(count<40||p.isDead()||core.getResourceManager().isCustodyPending(owner))return;
        var data=core.getCharacterManager().getCached(owner).orElse(null);
        if(data==null||core.getStatManager().getStats(owner).isEmpty())return;
        check(data.generation()==1&&p.getWorld().getName().equals("floor_01_valthera"),"identity");
        var item=core.getEquipmentManager().getLoadout(owner).weapon().orElseThrow();
        check(item.instanceId().equals(weapon)&&item.generation()==1&&item.durability().current()==110,"weapon");
        if(!funded){
            check(data.getGold()==0&&item.revision()==5&&item.sockets().unlockedSockets()==0,"fixture");
            funded=true;
            core.getCharacterManager().creditGoldAsync(owner,550).thenAccept(x->log("CREDIT "+x));
            return;
        }
        if(revision==item.revision())return;
        check(item.revision()==(revision==0?5:revision+1),"revision");
        var stack=p.getInventory().getItem(9);
        var tags=stack.getItemMeta().getPersistentDataContainer();
        var rev=tags.get(new NamespacedKey(core,"item_revision"),org.bukkit.persistence.PersistentDataType.INTEGER);
        if(rev==null||rev!=item.revision())return;
        if(data.getGold()!=switch(rev){case 5->550;case 6->300;default->0;})return;
        revision=rev;
        log("OBSERVED rev="+rev+" gold="+data.getGold()+" pdc="+rev+" sockets="+item.sockets()+" stats="+core.getStatManager().getStats(owner).get().getFinalStats());
        p.sendMessage("JO_READY_"+rev);
        done=rev==7;
    }
}
