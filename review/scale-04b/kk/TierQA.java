package qa;

import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
import com.ashenrealms.rpg.AshenRPG;
import java.util.UUID;
import java.util.List;

/** One isolated sandbox, single grant via generation-bound Core APIs. No item or event injection. */
public final class TierQA extends JavaPlugin implements org.bukkit.event.Listener {
    private final UUID owner=UUID.fromString("597b8668-c570-3381-8404-90fc22d4c220");
    private int rev=-1;
    private UUID registered;
    private void observeHammer(org.bukkit.entity.Player p,AshenRPG c) throws Exception {
        var item=c.getEquipmentManager().getEffectiveLoadout(owner).weapon().orElse(null);
        if(item==null||!item.templateId().equals("wpn_vanguard_warhammer")||item.revision()==rev)return;
        var stack=p.getInventory().getItem(0);
        var tags=stack.getItemMeta().getPersistentDataContainer();
        var value=org.bukkit.persistence.PersistentDataType.STRING;
        var name=new org.bukkit.NamespacedKey(c,"item_instance_id");
        if(registered==null)registered=item.instanceId();
        var text=net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer.plainText();
        var label=text.serialize(stack.getItemMeta().displayName());
        var lore=text.serialize(stack.getItemMeta().lore().getFirst());
        if(item.revision()!=rev+1||!item.instanceId().equals(registered)||!item.ownerUuid().equals(owner)
                ||item.generation()!=1||item.durability().current()!=150||stack.getAmount()!=1
                ||!registered.toString().equals(tags.get(name,value))
                ||!owner.toString().equals(tags.get(new org.bukkit.NamespacedKey(c,"item_owner"),value))
                ||1L!=tags.get(new org.bukkit.NamespacedKey(c,"character_generation"),org.bukkit.persistence.PersistentDataType.LONG)
                ||item.revision()!=tags.get(new org.bukkit.NamespacedKey(c,"item_revision"),org.bukkit.persistence.PersistentDataType.INTEGER)
                ||!label.equals("Ashen Warhammer ["+item.tier()+"]")||!lore.startsWith("Tier: "+item.tier()+" "))
            throw new IllegalStateException("live proof mismatch");
        var model=stack.getData(io.papermc.paper.datacomponent.DataComponentTypes.CUSTOM_MODEL_DATA);
        String key="ashen:atelier/human_vanguard_warhammer_t"+item.tier().getValue();
        if (p.getInventory().getHeldItemSlot()!=0 || model==null || !model.strings().equals(java.util.List.of(key))
                || stack.hasData(io.papermc.paper.datacomponent.DataComponentTypes.ITEM_MODEL)
                   && !stack.getData(io.papermc.paper.datacomponent.DataComponentTypes.ITEM_MODEL).namespace().equals("minecraft")
                || !stack.equals(p.getInventory().getItemInMainHand()))
            throw new IllegalStateException("held model mismatch");
        getLogger().info("KK HELD "+registered+" "+item.revision()+" "+key);
        rev=item.revision();
        var power=measure(p,c);
        getLogger().info("JV LIVE "+registered+" "+rev+" "+label+" "+lore+" "+power);
        p.sendMessage("JV_REV_"+rev+"_"+item.tier());
    }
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
            getLogger().info("JV PROFILE "+measure(p,c)+" held="+hand.getType()+" equipped="+
                    c.getEquipmentManager().getEffectiveLoadout(owner).weapon().map(it->it.templateId()).orElse("-"));
        }catch(Exception ex){getLogger().warning("JV_ERROR "+ex);}
    }
    public void onEnable() {
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        if (!core.isEnabled() || !getDataFolder().toPath().toAbsolutePath().normalize().toString()
                .replace('\\','/').endsWith("/m3_kk_pin/server/plugins/TierQA")
                || !Bukkit.getIp().equals("127.0.0.1") || Bukkit.getPort()!=25719)
            throw new IllegalStateException("Sandbox only");
        Bukkit.getPluginManager().registerEvents(this,this);
        Bukkit.getScheduler().runTaskTimer(this,()->{
            var p=Bukkit.getPlayer(owner);
            if(ready && p!=null && rev!=-2){
                try{observeHammer(p,core);}catch(Exception ex){rev=-2;getLogger().warning("JV_ABORT "+ex);p.sendMessage("JV_ABORT");}
                return;
            }
            if (ready || p==null || p.isDead() || p.getTicksLived()<45 || core.getResourceManager().isCustodyPending(owner)) return;
            if(started){
                if(funded){
                    var hand=p.getInventory().getItem(7);
                    if(hand!=null&&hand.hasItemMeta()&&"wpn_vanguard_warhammer".equals(hand.getItemMeta().getPersistentDataContainer().get(new org.bukkit.NamespacedKey(core,"item_template_id"),org.bukkit.persistence.PersistentDataType.STRING))){
                        p.getInventory().setHeldItemSlot(7);
                        ready=true;
                        p.sendMessage("JV_HAND");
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
                // Upper bound for one T1 to T7 progression, including the guaranteed attempt after N misses.
                var stock=java.util.Map.of("mat_floor_02",4,"mat_floor_04",2,"stone_t1",8,"stone_t2",15,
                        "stone_t3",24,"stone_t4",35,"stone_t5",54,"stone_t6",88);
                for(String id:stock.keySet()) if(wallet.getBalance(c,owner,id)!=0)throw new IllegalStateException(id);
                for(String id:stock.keySet())wallet.credit(c,owner,id,stock.get(id));
                for(String id:stock.keySet()) if(wallet.getBalance(c,owner,id)!=stock.get(id))throw new IllegalStateException(id);
                return true;
            }).thenCompose(ok->core.getCharacterManager().creditGoldAsync(owner,111280))
              .whenComplete((result,err)->Bukkit.getScheduler().runTask(this,()->{
                boolean valid=err==null && result.newGold()==111280 && Bukkit.getPlayer(owner)==p;
                getLogger().info("JV_FIXTURE "+result+" "+err);
                funded=valid;p.sendMessage(valid?"JV_READY":"JV_ABORT");
              }));
        },1,5);
    }
}
