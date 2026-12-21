package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.character.GuildManager;
import com.ashenrealms.rpg.world.MobModels;
import com.ashenrealms.rpg.character.AuctionManager;
import com.ashenrealms.rpg.character.AuctionManager.*;
import org.bukkit.*;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.combat.SessionKey;
import org.bukkit.entity.Villager;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.Valthera.Giver;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import static qa.BossHealthProbe.*;

/** Nexus auction and model checks on a fresh synthetic SQLite fixture. No inventory, AI or client input. */
public final class DisplayProbe extends JavaPlugin {
    private void checkDisplay(AshenRPG core,UUID id)throws Exception{
        check(core.getConfig().getBoolean("progression.player-directory"),"directory disabled");
        Object cache=field(field(field(core.getCombat(),"skills"),"directory"),"cache");
        OfflinePlayer player=(OfflinePlayer)java.lang.reflect.Proxy.newProxyInstance(getClassLoader(),
                new Class<?>[]{OfflinePlayer.class},(p,method,args)->{throw new AssertionError("Unexpected API call "+method);});
        var row=core.getCharacterManager().getCached(id).orElseThrow();
        var factory=cache.getClass().getDeclaredMethod("card",Life.class,CharacterData.class,String.class,int.class);
        factory.setAccessible(true);
        int checked=0;
        for(String name:TowerPortal.FLOORS){
            var life=new Life(new SessionKey(id,1),++checked,UUID.nameUUIDFromBytes(name.getBytes(java.nio.charset.StandardCharsets.UTF_8)));
            Object card=factory.invoke(null,life,row,name,3);
            check(card!=null,"missing card");
            call(cache,"put",new Class<?>[]{Object.class,card.getClass(),long.class},player,card,System.nanoTime());
            check(core.displayPlaceholder(player,"floor").equals(""+checked),"floor "+name);
            check(core.displayPlaceholder(player,"race").equals("Human")&&core.displayPlaceholder(player,"class").equals("Vanguard"),"profile");
            check(core.displayPlaceholder(player,"party_size").equals("3")&&core.displayPlaceholder(player,"level").equals("1"),"party");
            check(core.displayPlaceholder(player,"gold")==null&&core.displayPlaceholder(null,"race").isEmpty(),"privacy");
            check(call(card,"header",new Class<?>[0]) instanceof net.kyori.adventure.text.Component,"header");
            check(call(card,"footer",new Class<?>[0]) instanceof net.kyori.adventure.text.Component,"footer");
            call(cache,"retire",new Class<?>[]{Life.class},life);
            check(core.displayPlaceholder(player,"floor").isEmpty(),"retirement");
        }
        getLogger().info("display-snapshots floors="+checked+" retired="+checked+" synthetic=true");
    }

    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.display") && Bukkit.getIp().equals("127.0.0.1")
                        && Bukkit.getOnlinePlayers().isEmpty(),"not isolated");
                boolean warm=Boolean.getBoolean("qa.warm");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var givers=field(field(field(core.getCombat(),"skills"),"valthera"),"givers");
                var active=(Map<Giver,Villager>)field(givers,"active");
                var world=Objects.requireNonNull(Bukkit.getWorld(TowerPortal.HUB));
                List<Location> viewers=new ArrayList<>();
                for(int[] pos:new int[][]{{0,-10},{22,-8},{0,24},{0,-30},{0,38},{-22,-8},{-18,18}}){
                    var site=new Location(world,pos[0],100,pos[1]);
                    site.getChunk().load();
                    viewers.add(site);
                    var feet=site.getBlock();
                    var support=world.getBlockAt(pos[0],99,pos[1]);
                    if(support.getType().isAir())support.setType(Material.STONE,false);
                    check(feet.getType().isAir() && support.getType().isOccluding(),"platform "+site);
                }
                var sig=new Class<?>[]{World.class,List.class};
                check(active.isEmpty(),"before");
                call(givers,"refresh",sig,world,viewers);
                check(active.size()==7,"count "+active.size());
                var snapshot=Map.copyOf(active);
                call(givers,"refresh",sig,world,viewers);
                check(active.equals(snapshot),"duplicate refresh");
                for(var e:snapshot.entrySet()){
                    var npc=e.getValue();
                    check(npc.isValid() && npc.getWorld()==world && !npc.isPersistent() && !npc.hasAI()
                            && npc.isInvulnerable() && npc.hasMetadata("NPC") && npc.customName()!=null,"invalid npc");
                    check(npc.getLocation().getBlockX()==e.getKey().x() && npc.getLocation().getBlockZ()==e.getKey().z()
                            && npc.getLocation().getBlockY()==100,"wrong site");
                    getLogger().info("display-desk-id="+e.getKey().id()+" entity="+npc.getUniqueId()+" x="+e.getKey().x()+" z="+e.getKey().z());
                }
                call(givers,"refresh",sig,world,List.of(new Location(world,200,100,200)));
                check(active.isEmpty() && snapshot.values().stream().noneMatch(Villager::isValid),"remove");
                var manager=core.getCharacterManager();
                check(core.getCommand("ah")!=null && core.getCommand("ah").getExecutor()!=core,"auction command");
                var service=new AuctionManager(core.getDatabaseManager(),manager);
                var nativeIds=new TreeSet<String>();
                var worlds=new TreeSet<String>();
                try(var files=Files.walk(Path.of("plugins/BetterModel/models"))){
                    for(var path:files.filter(f->f.toString().endsWith(".bbmodel")).toList()){
                        var model=path.getFileName().toString().replace(".bbmodel","");
                        var nativeWorld=MobModels.nativeWorld(model);
                        if(nativeWorld.isEmpty())continue;
                        check(nativeIds.add(model)&&MobModels.matches(nativeWorld.get(),model,path),"duplicate or mismatched "+model);
                        worlds.add(nativeWorld.get());
                    }
                }
                check(nativeIds.size()==161 && worlds.size()==7,"models");
                int allowed=0,denied=0;
                for(var w:worlds)for(var species:nativeIds)for(var art:nativeIds){
                    if(MobModels.permits(w,species,art)){
                        check(species.equals(art)&&MobModels.nativeWorld(art).orElseThrow().equals(w),"foreign model");allowed++;
                    }else denied++;
                }
                check(allowed==161 && denied==181286,"ownership");
                getLogger().info("display-models allowed="+allowed+" denied="+denied);
                var ids=Files.readAllLines(Path.of("owners.txt")).stream().map(UUID::fromString).toList();
                check(ids.size()==5 && new HashSet<>(ids).size()==5,"owners");
                Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                    try{
                        var members=new ArrayList<GuildManager.Member>();
                        for(var id:ids){
                            var session=manager.sessions().beginSession(id);
                            var row=manager.loadPlayer(id,"QA",session.sessionEpoch()).join().orElseThrow();
                            check(row.generation()==1,"generation");
                            members.add(new GuildManager.Member(session,1));
                        }
                        checkDisplay(core,ids.getFirst());
                        var seller=members.get(1);
                        var first=members.get(2);
                        var second=members.get(3);
                        var id=UUID.nameUUIDFromBytes(("listing"+seller.id()).getBytes(java.nio.charset.StandardCharsets.UTF_8));
                        var lot=new Lot(id,seller.id(),1,"stone_t3",3,120,123);
                        if(!warm){
                            check(service.list(seller,lot).join()==Result.LISTED,"open");
                            check(service.list(seller,lot).join()==Result.REPLAY,"duplicate");
                        }
                        manager.unloadPlayer(seller.id(),seller.session().sessionEpoch()).join();
                        var guard=manager.reviewReset(seller.id(),1).join();
                        check(guard.blocked()&&guard.offers()==1,"reset guard");
                        check(service.browse(first,1,false).join().equals(List.of(lot)),"catalogue");
                        if(warm){
                            var one=service.buy(first,lot);
                            var two=service.buy(second,lot);
                            check(one.join()==Result.BOUGHT&&two.join()==Result.UNAVAILABLE,"competing purchase");
                            check(service.browse(first,1,false).join().isEmpty(),"closed");
                            check(manager.getCached(first.id()).orElseThrow().getGold()==30,"charged");
                            check(manager.getCached(second.id()).orElseThrow().getGold()==150,"uncharged");
                            var next=manager.sessions().beginSession(seller.id());
                            check(manager.loadPlayer(seller.id(),"QA",next.sessionEpoch()).join().orElseThrow().getGold()==120,"offline seller");
                            manager.unloadPlayer(seller.id(),next.sessionEpoch()).join();
                        }
                        for(var m:members)if(!m.equals(seller))manager.unloadPlayer(m.id(),m.session().sessionEpoch()).join();
                        getLogger().info("display-verified warm="+warm+" owners=5 lot="+id);
                    }catch(Throwable t){fail(t);}
                    finally{getLogger().info("display-finished");}
                });
            }catch(Throwable t){fail(t);getLogger().info("display-finished");}
        },60);
    }
    void fail(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"display-failed",t);}
}
