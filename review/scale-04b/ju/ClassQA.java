package qa;

import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
import com.ashenrealms.rpg.AshenRPG;
import java.util.UUID;
import java.util.List;

/** One isolated sandbox, single grant via generation-bound Core APIs. No item or event injection. */
public final class ClassQA extends JavaPlugin implements org.bukkit.event.Listener {
    private final UUID owner=UUID.fromString("597b8668-c570-3381-8404-90fc22d4c220");
    private boolean started, funded, ready;
    private String measure(org.bukkit.entity.Player p,AshenRPG core) throws Exception {
        var w=core.getWeapons();
        var sf=w.getClass().getDeclaredField("skills");
        var bf=w.getClass().getDeclaredField("bridge");
        sf.setAccessible(true);bf.setAccessible(true);
        var skills=sf.get(w);
        var test=sf.getType().getDeclaredMethod("measureWeapon",org.bukkit.entity.Player.class,
                com.ashenrealms.rpg.character.CharacterData.class,bf.getType());
        test.setAccessible(true);
        return (String)test.invoke(skills,p,core.getCharacterManager().getCached(owner).orElseThrow(),bf.get(w));
    }
    @org.bukkit.event.EventHandler(priority=org.bukkit.event.EventPriority.MONITOR,ignoreCancelled=true)
    public void observe(org.bukkit.event.player.PlayerCommandPreprocessEvent e){
        if(!e.getPlayer().getUniqueId().equals(owner)||!e.getMessage().startsWith("/ashen profile"))return;
        var p=e.getPlayer();
        var c=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        try{
            var hand=p.getInventory().getItemInMainHand();
            getLogger().info("JU PROFILE "+measure(p,c)+" held="+hand.getType()+" equipped="+
                    c.getEquipmentManager().getEffectiveLoadout(owner).weapon().map(it->it.templateId()).orElse("-"));
        }catch(Exception ex){getLogger().warning("JU_ERROR "+ex);}
    }
    public void onEnable() {
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        if (!core.isEnabled() || !getDataFolder().toPath().toAbsolutePath().normalize().toString()
                .replace('\\','/').endsWith("/m3_ju_staff/server/plugins/ClassQA")
                || !Bukkit.getIp().equals("127.0.0.1") || Bukkit.getPort()!=25719)
            throw new IllegalStateException("Sandbox only");
        Bukkit.getPluginManager().registerEvents(this,this);
        Bukkit.getScheduler().runTaskTimer(this,()->{
            var p=Bukkit.getPlayer(owner);
            if (ready || p==null || p.isDead() || p.getTicksLived()<45 || core.getResourceManager().isCustodyPending(owner)) return;
            if(started){
                if(funded){
                    var hand=p.getInventory().getItem(7);
                    if(hand!=null&&hand.hasItemMeta()&&"wpn_arcanist_staff".equals(hand.getItemMeta().getPersistentDataContainer().get(new org.bukkit.NamespacedKey(core,"item_template_id"),org.bukkit.persistence.PersistentDataType.STRING))){
                        p.getInventory().setHeldItemSlot(7);
                        ready=true;
                        p.sendMessage("JU_STAFF");
                    }
                }
                return;
            }
            var data=core.getCharacterManager().getCached(owner).orElse(null);
            if(data==null || data.generation()!=1 || data.getGold()!=0 ||
                    !p.getWorld().getName().equals("floor_01_valthera") ||
                    core.getEquipmentManager().getEffectiveLoadout(owner).slots().size()!=7) return;
            started=true;
            var wallet=core.getTransactionCoordinator().walletRepository();
            core.getDatabaseManager().forGeneration(owner,1,c->{
                var ids=List.of("mat_floor_01","mat_floor_02");
                for(String id:ids) if(wallet.getBalance(c,owner,id)!=0)throw new IllegalStateException(id);
                for(String id:ids)wallet.credit(c,owner,id,id.endsWith("01")?3:2);
                for(String id:ids) if(wallet.getBalance(c,owner,id)!=(id.endsWith("01")?3:2))throw new IllegalStateException(id);
                return true;
            }).thenCompose(ok->core.getCharacterManager().creditGoldAsync(owner,160))
              .whenComplete((result,err)->Bukkit.getScheduler().runTask(this,()->{
                boolean valid=err==null && result.newGold()==160 && Bukkit.getPlayer(owner)==p;
                getLogger().info("JU_FIXTURE "+result+" "+err);
                funded=valid;p.sendMessage(valid?"JU_READY":"JU_ABORT");
              }));
        },1,5);
    }
}