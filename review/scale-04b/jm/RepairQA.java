package qa;
import java.util.UUID;
import org.bukkit.*;
import org.bukkit.entity.Player;
import org.bukkit.plugin.java.JavaPlugin;
import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.items.EquipmentSlot;

public final class RepairQA extends JavaPlugin {
    final UUID owner=UUID.fromString("597b8668-c570-3381-8404-90fc22d4c220");
    final UUID boots=UUID.fromString("6d4dabc0-9514-3daa-91cb-a15d2e26e1a6");
    AshenRPG core;
    int deaths, wait, count;
    boolean respawn, funded, checking, done;
    void check(boolean test,String message){if(!test)throw new IllegalStateException(message);}
    void log(String message){getLogger().info("JM "+Bukkit.getCurrentTick()+" "+message);}
    public void onEnable(){
        check(getDataFolder().toPath().toAbsolutePath().normalize().toString().replace('\\','/').endsWith("/m3_bootrepair/server/plugins/RepairQA"),"sandbox");
        core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        check(core.isEnabled()&&Bukkit.getIp().equals("127.0.0.1")&&Bukkit.getPort()==25719,"guard");
        Bukkit.getScheduler().runTaskTimer(this,()->{
            if(done)return;
            try{step();}catch(Exception ex){done=true;log("ABORT "+ex);var p=Bukkit.getPlayer(owner);if(p!=null)p.sendMessage("JM_ABORT");}
        },1,1);
        log("ARMED");
    }
    void step(){
        Player p=Bukkit.getPlayer(owner);
        if(p==null)return;
        if(++count>1700)throw new IllegalStateException("timeout");
        if(wait-->0)return;
        if(respawn){
            check(p.isDead(),"no death");
            p.spigot().respawn();
            respawn=false;wait=32;return;
        }
        if(p.isDead()||core.getResourceManager().isCustodyPending(owner))return;
        var data=core.getCharacterManager().getCached(owner).orElse(null);
        if(data==null||core.getStatManager().getStats(owner).isEmpty())return;
        check(data.generation()==1&&p.getWorld().getName().equals("floor_01_valthera"),"identity");
        var item=core.getEquipmentManager().getLoadout(owner).slots().get(EquipmentSlot.BOOTS);
        if(item==null&&deaths==0)return;
        check(item!=null&&item.instanceId().equals(boots)&&item.generation()==1,"slot");
        log("CHECK n="+deaths+" gold="+data.getGold()+" rev="+item.revision()+" wear="+item.durability()+" stats="+core.getStatManager().getStats(owner).get().getFinalStats());
        if(checking){done=true;return;}
        check(item.revision()==2+deaths&&item.durability().current()==90-10*deaths,"wear");
        if(deaths<9){
            check(data.getGold()==0,"balance");
            if(deaths==0)check(p.getWorld().setGameRule(GameRule.KEEP_INVENTORY,true),"rule");
            check(Boolean.TRUE.equals(p.getWorld().getGameRuleValue(GameRule.KEEP_INVENTORY)),"keep");
            deaths++;respawn=true;wait=10;p.setHealth(0);return;
        }
        if(!funded){
            check(data.getGold()==0,"funds");
            funded=true;wait=25;
            core.getCharacterManager().creditGoldAsync(owner,230).thenAccept(x->log("CREDIT "+x));
            return;
        }
        check(data.getGold()==230,"credit");
        checking=true;wait=198;p.sendMessage("JM_READY");
    }
}
