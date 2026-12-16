package qa;
import java.util.*;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.stats.*;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.player.*;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.persistence.PersistentDataType;
import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.skills.CombatSkillBridge;
import com.ashenrealms.rpg.resources.ResourceType;
public final class HoldQA extends JavaPlugin implements Listener {
 AshenRPG core; Object skills; CombatSkillBridge br;
 final UUID id=UUID.fromString("597b8668-c570-3381-8404-90fc22d4c220");
 static final String old="73ed27e6-8e50-44f0-89e8-bd39b5d06edb";
 static final String[] names={"basic_vanguard","shield_bash","heavy_strike","purifying_wave","counter_stance","human_resolve","unbreakable"};
 final Set<String> seen=new HashSet<>();Player p;
 void log(String s){getLogger().info("DMG05 tick="+Bukkit.getCurrentTick()+" ns="+System.nanoTime()+" "+s);}
 Object field(Object o,String n)throws Exception{var f=o.getClass().getDeclaredField(n);f.setAccessible(true);return f.get(o);}
 Map<?,?> map(Object o,String n)throws Exception{return (Map<?,?>)field(o,n);}
 void require(boolean b,String s){if(!b)throw new IllegalStateException(s);}
 public void onEnable(){
  try{
   require(getDataFolder().toPath().toAbsolutePath().normalize().toString().replace('\\','/').endsWith("/m22_hold/server/plugins/HoldQA"),"sandbox");
   core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
   require(Bukkit.getIp().equals("127.0.0.1")&&core.isEnabled(),"guard");
   skills=field(core,"skills");br=(CombatSkillBridge)field(skills,"bridge");
   Bukkit.getPluginManager().registerEvents(this,this);
   core.getCombat().life().shields().observe(h->log("GRANT "+h));detach=core.getCombat().hits().observe(h->log("IMPACT human="+human()+" "+h));log("ARMED");
  }catch(Exception e){throw new IllegalStateException(e);}
 }

 Runnable detach;public void onDisable(){if(detach!=null)detach.run();}
 Player b; int selA,selB; int active=-1;boolean done;List<Wolf> mobs=new ArrayList<>();
 UUID bid=UUID.fromString("6d9ecccf-2bb2-3bd6-b969-c24f858bee5c");
 boolean ready(Player who)throws Exception{
   var m=skills.getClass().getDeclaredMethod("ready",Player.class);m.setAccessible(true);
   return who!=null&&who.isOnline()&&!who.isDead()&&(boolean)m.invoke(skills,who)&&!core.getResourceManager().isCustodyPending(who.getUniqueId());
 }
 boolean counter(Player who){return br.casts().executor().effects().peekEffects(br.lifeOf(who.getUniqueId()),System.nanoTime()).containsKey("counter");}
 double get(Player who,ResourceType t){return core.getResourceManager().getCurrent(who.getUniqueId(),t);}
 void use(Player who,int slot)throws Exception{
   var bag=who.getInventory();
   var item=bag.getItem(slot);
   require(item!=null&&names[slot].equals(item.getItemMeta().getPersistentDataContainer().get(new NamespacedKey(core,"skill_id"),PersistentDataType.STRING)),"missing skill");
   var method=skills.getClass().getDeclaredMethod("input",Player.class,boolean.class,boolean.class);method.setAccessible(true);
   bag.setHeldItemSlot(slot);require(bag.getHeldItemSlot()==slot,"slot");
   log("INPUT "+who.getName()+" "+names[slot]+" human="+human());require((boolean)method.invoke(skills,who,false,true),"input");
 }
 void clean(){
  for(var m:mobs)if(m.isValid())m.remove();
  for(Player q:new Player[]{p,b})if(q!=null&&q.isOnline()){
   q.removeScoreboardTag("ashen.arena");q.getInventory().setHeldItemSlot(q==p?selA:selB);
  }
 }
 @EventHandler(priority=EventPriority.MONITOR) public void incoming(org.bukkit.event.entity.EntityDamageByEntityEvent e){
   if(e.getEntity()==p)log("DAMAGE src="+e.getDamager().getUniqueId()+" cause="+e.getCause()+" amount="+e.getDamage()+" cancelled="+e.isCancelled());
 }

 long human(){
  var l=br.lifeOf(id);if(l==null)return -1;
  var h=br.casts().executor().effects().peekEffects(l,System.nanoTime()).get("human");return h==null?0:h.remainingNanos();
 }

 void snap(String stage){
   var r=core.getResourceManager();var key=br.lifeOf(id).session();long now=System.nanoTime();
   log(stage+" sta="+get(p,ResourceType.STA)+" hp="+get(p,ResourceType.HP)+" counter="+counter(p)+" iframe="+core.getCombat().life().immuneFrame(key)+" distance="+p.getLocation().distance(b.getLocation())+" bHP="+get(b,ResourceType.HP)+" bPoise="+get(b,ResourceType.POISE)+" bMP="+get(b,ResourceType.MP)+" bStun="+br.stunned(bid)+" bEffects="+br.casts().executor().effects().peekEffects(br.lifeOf(bid),now));
 }

 org.bukkit.block.Block block;
 @EventHandler(priority=EventPriority.MONITOR) public void mine(org.bukkit.event.block.BlockDamageEvent e){if(e.getPlayer()==p)log("MINE material="+e.getBlock().getType()+" expected="+e.getBlock().equals(block)+" cancelled="+e.isCancelled());}
 @EventHandler(priority=EventPriority.MONITOR) public void abortMine(org.bukkit.event.block.BlockDamageAbortEvent e){if(e.getPlayer()==p)log("RELEASE material="+e.getBlock().getType()+" expected="+e.getBlock().equals(block));}
 List<IronGolem> group=new ArrayList<>(); int at=-1,first=-1,count;
 String hp(){return group.stream().map(m->String.valueOf(m.getHealth())).toList().toString();}
 void trace(String k,org.bukkit.event.entity.EntityDamageByEntityEvent e){
 if(e.getDamager()!=p||!group.contains(e.getEntity()))return;
 log(k+" target="+group.indexOf(e.getEntity())+" cause="+e.getCause()+" cancelled="+e.isCancelled()+" hp="+hp());
 if(k.equals("POST")){count++;if(first<0){first=Bukkit.getCurrentTick();try{log("LIVE receipts="+map(skills,"receipts"));}catch(Exception err){throw new IllegalStateException(err);}}}
 }
 @EventHandler(priority=EventPriority.LOWEST) public void pre(org.bukkit.event.entity.EntityDamageByEntityEvent e){trace("PRE",e);}
 @EventHandler(priority=EventPriority.MONITOR) public void post(org.bukkit.event.entity.EntityDamageByEntityEvent e){trace("POST",e);}
 @EventHandler public void arm(PlayerAnimationEvent e){if(e.getPlayer()==p)log("ARM "+e.getAnimationType());}
 void clearMobs(){for(var m:group)m.remove();}
 @EventHandler public void end(com.destroystokyo.paper.event.server.ServerTickEndEvent e){
 if(done)return;
 try{
 int t=Bukkit.getCurrentTick();
 if(at<0){
 p=Bukkit.getPlayer(id);if(!ready(p))return;
 selA=p.getInventory().getHeldItemSlot();
 require(p.getWorld().getName().equals("floor_01_valthera")&&get(p,ResourceType.HP)>300,"player");
 require(p.teleport(new Location(p.getWorld(),8.5,-60,3,0,34)),"tp");
 p.getInventory().setHeldItemSlot(0);at=t;return;}
 require(ready(p),"ready");
 if(t-at==25){
 block=p.getWorld().getBlockAt(8,-61,5);require(!block.getType().isAir(),"floor");for(double x:new double[]{0,-1.48,1.48,0}){
 var m=p.getWorld().spawn(new Location(p.getWorld(),8.5+x,-60,group.size()==3?0.8:5.15),IronGolem.class,v->{v.setAI(false);v.setPlayerCreated(true);v.setPersistent(false);v.getAttribute(org.bukkit.attribute.Attribute.MAX_HEALTH).setBaseValue(250);v.setHealth(250);});
 group.add(m);log("GOLEM "+m.getUniqueId());}
 block.setType(Material.OBSIDIAN);p.sendMessage("Hold LEFT mouse for 2 seconds");log("READY hp="+hp()+" slot="+p.getInventory().getHeldItemSlot());}
 if(first>=0&&t-first==14){
 log("AFTER hp="+hp()+" receipts="+map(skills,"receipts"));
 for(var m:group){m.teleport(m.getLocation().add(8,0,0));}
 }
 if(first>=0&&t-first==15){log("NEXT hp="+hp()+" receipts="+map(skills,"receipts"));if(group.getFirst().getLocation().getX()<12)for(var m:group)m.teleport(m.getLocation().add(8,0,0));}
 if(t-at>25&&first<0&&(t-at)%40==0)log("AIM yaw="+p.getLocation().getYaw()+" pitch="+p.getLocation().getPitch());
 if((first>=0&&t-first>=80)||t-at>=4800){
 log("FINAL hp="+hp()+" count="+count);clearMobs();clean();done=true;log("FA_COMPLETE");}
 }catch(Exception err){done=true;clearMobs();clean();getLogger().log(java.util.logging.Level.SEVERE,"FA_ABORT",err);}
 }
}