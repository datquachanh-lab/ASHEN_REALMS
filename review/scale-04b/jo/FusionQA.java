package qa;
import java.util.UUID;
import org.bukkit.*;
import org.bukkit.entity.Player;
import org.bukkit.plugin.java.JavaPlugin;
import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.items.EquipmentSlot;

public final class FusionQA extends JavaPlugin {
    final UUID owner=UUID.fromString("597b8668-c570-3381-8404-90fc22d4c220");
    final UUID weapon=UUID.fromString("ec2f42b0-501a-37a1-b133-1a2f3d568276");
    AshenRPG core;
    int count, revision;
    boolean funded, done;
    volatile boolean stones;
    void check(boolean test,String message){if(!test)throw new IllegalStateException(message);}
    void log(String message){getLogger().info("JO "+Bukkit.getCurrentTick()+" "+message);}
    public void onEnable(){
        check(getDataFolder().toPath().toAbsolutePath().normalize().toString().replace('\\','/').endsWith("/m3_ruby_return/server/plugins/FusionQA"),"sandbox");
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
            check(data.getGold()==0&&item.revision()==7&&item.sockets().socketedRunes().equals(java.util.List.of("rune_ruby")),"fixture");
            funded=true;
            log("RELOADED "+item.sockets()+" stats="+core.getStatManager().getStats(owner).get().getFinalStats());
            core.getDatabaseManager().forCharacter(owner,c->{
                var wallet=new com.ashenrealms.rpg.database.MaterialWalletRepository();
                check(wallet.getBalance(c,owner,"stone_t1")==0&&wallet.getBalance(c,owner,"stone_t2")==0,"balances");
                wallet.credit(c,owner,"stone_t1",5);
                return wallet.getBalance(c,owner,"stone_t1");
            }).thenAccept(n->{log("STONE "+n);stones=n==5;});
            return;
        }
        if(stones&&revision==0){
            revision=1;
            core.getCharacterManager().creditGoldAsync(owner,100).thenAccept(x->log("GOLD "+x));
            return;
        }
        if(revision==1&&data.getGold()==100){
            log("READY");
            p.sendMessage("JO_READY_1");done=true;
        }
    }
}
