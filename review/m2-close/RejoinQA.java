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
public final class RejoinQA extends JavaPlugin implements Listener {
 AshenRPG core; Object skills; CombatSkillBridge br;
 final UUID id=UUID.fromString("597b8668-c570-3381-8404-90fc22d4c220");
 static final String old="73ed27e6-8e50-44f0-89e8-bd39b5d06edb";
 static final String[] names={"basic_vanguard","shield_bash","heavy_strike","purifying_wave","counter_stance","human_resolve","unbreakable"};
 final Set<String> seen=new HashSet<>();Player p;
 void log(String s){getLogger().info("CC04 tick="+Bukkit.getCurrentTick()+" ns="+System.nanoTime()+" "+s);}
 Object field(Object o,String n)throws Exception{var f=o.getClass().getDeclaredField(n);f.setAccessible(true);return f.get(o);}
 Map<?,?> map(Object o,String n)throws Exception{return (Map<?,?>)field(o,n);}
 void require(boolean b,String s){if(!b)throw new IllegalStateException(s);}
 public void onEnable(){
  try{
   require(getDataFolder().toPath().toAbsolutePath().normalize().toString().replace('\\','/').endsWith("/m22_cc04/server/plugins/RejoinQA"),"sandbox");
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

 com.ashenrealms.rpg.skills.SkillPorts.Life target;
 void check(String k)throws Exception{
  var life=core.getCombat().life();long now=System.nanoTime();
  var mark=br.casts().executor().effects().peekEffects(target,now).get("control-STUN");
  var stun=((CcDrTracker)field(life,"cc")).peekStatus(target.session(),now).stunRemainingNanos();
  Object state=map(life,"states").get(bid);
  var lock=state==null?null:field(state,"immobilized");
  var imm=skills.getClass().getDeclaredMethod("immobilized",UUID.class);imm.setAccessible(true);
  log(k+" caster="+p.isOnline()+" online="+b.isOnline()+" current="+life.current(target.session())+" mark="+(mark==null?0:mark.remainingNanos())+" pool="+stun+" lock="+lock+" reader="+br.stunned(bid)+" imm="+imm.invoke(skills,bid)+" hud="+life.peekStatus(target.session(),now).stunRemainingNanos()+" mp="+get(b,ResourceType.MP)+" immune="+br.casts().executor().effects().peekEffects(target,now).containsKey("cleanse-immunity")+" target="+target);
 }
 @EventHandler(priority=EventPriority.LOWEST) public void left(PlayerQuitEvent e)throws Exception{
  if(e.getPlayer()==b&&target!=null)check("QUIT_LOW");
 }
 @EventHandler(priority=EventPriority.MONITOR) public void quit(PlayerQuitEvent e)throws Exception{
  if(e.getPlayer()==b&&target!=null)log("QUIT_MON current="+core.getCombat().life().current(target.session()));
 }

 @EventHandler(priority=EventPriority.MONITOR,ignoreCancelled=false) public void move(PlayerMoveEvent event) {
  if(done||event.getPlayer()!=b||phase<5||event instanceof PlayerTeleportEvent||!event.hasChangedPosition())return;
  log("MOVE phase="+phase+" stunned="+br.stunned(bid)+" cancelled="+event.isCancelled()+" delta="+event.getFrom().distance(event.getTo()));
 }
 int swaps;
 double before;
 @EventHandler(priority=EventPriority.LOWEST) public void startSwap(PlayerSwapHandItemsEvent event) {
  if(!done && event.getPlayer()==b)before=get(b,ResourceType.STA);
 }
 @EventHandler(priority=EventPriority.MONITOR) public void afterSwap(PlayerSwapHandItemsEvent event) {
  if(done || event.getPlayer()!=b)return;
  var after=get(b,ResourceType.STA);
  log("SWAP phase="+phase+" left="+(deadline-System.nanoTime())+" slot="+b.getInventory().getHeldItemSlot()
      +" cancelled="+event.isCancelled()+" before="+before+" after="+after+" stunned="+br.stunned(bid)
      +" iframe="+core.getCombat().life().immuneFrame(target.session())+" velocity="+b.getVelocity());
  swaps++;
 }
 long deadline; int phase=0;long start;
 double elapsed(){return (System.nanoTime()-start)/1e9;}
 void advance(){phase++;start=System.nanoTime();}
 void place(double z){
  require(p.teleport(new Location(p.getWorld(),0,-60,0,0,0))&&b.teleport(new Location(p.getWorld(),0,-60,z,180,0)),"tp");
 }
 @EventHandler public void end(com.destroystokyo.paper.event.server.ServerTickEndEvent e){
  if(done)return;
  try{
   if(phase==0){
    p=Bukkit.getPlayer(id);b=Bukkit.getPlayer(bid);
    if(!ready(p)||!ready(b))return;
    selA=p.getInventory().getHeldItemSlot();selB=b.getInventory().getHeldItemSlot();
    require(p.getWorld()==b.getWorld()&&p.getWorld().getName().equals("floor_01_valthera"),"world");
    require(get(p,ResourceType.HP)>300&&get(b,ResourceType.HP)>190,"hp");
    place(1.95);
    for(var who:new Player[]{p,b})require(who.addScoreboardTag("ashen.arena"),"tag");
    log("LIFE A="+br.lifeOf(id)+" B="+br.lifeOf(bid)+" generation="+core.getCharacterManager().generation(id)+"/"+core.getCharacterManager().generation(bid));

    advance();return;
   }

   require(ready(p)&&(phase==4||ready(b)),"lost");
   switch(phase){
    case 1->{if(elapsed()>3.5){target=br.lifeOf(bid);check("BEFORE");use(p,1);advance();}}

    case 2->{
     if(!br.stunned(bid)){require(elapsed()<1.5,"no hit");return;}
     snap("HIT");check("STUN");long now=System.nanoTime();
     deadline=now+core.getCombat().life().peekStatus(target.session(),now).stunRemainingNanos();
     advance();b.sendMessage("QA_LOCKED");
    }
    case 3->{
     if(swaps==0){require(elapsed()<.75,"no swap");return;}
     clean();check("PRE_KICK");advance();b.kickPlayer("QA_REJOIN");
    }
    case 4->{
      if(Bukkit.getPlayer(bid)==b)return;
      var life=core.getCombat().life();
      if(!seen.contains("offline")){
       seen.add("offline");
       long left=deadline-System.nanoTime();
       boolean current=life.current(target.session());
       var mark=br.casts().executor().effects().peekEffects(target,System.nanoTime()).get("control-STUN");
       log("RETIRED left="+left+" current="+current+" mark="+mark+" state="+map(life,"states").containsKey(bid)+" hud="+life.peekStatus(target.session(),System.nanoTime()).stunRemainingNanos());
       require(!current&&mark==null&&left>0,"retirement");
      }
      var incoming=Bukkit.getPlayer(bid);
      if(incoming==null||incoming==b||!ready(incoming))return;
      b=incoming;
      var prior=target;target=br.lifeOf(bid);
      require(!target.session().equals(prior.session())&&!life.current(prior.session()),"stale");
      log("RETURN left="+(deadline-System.nanoTime())+" generation="+core.getCharacterManager().generation(bid));
      check("RETURNED");require(!br.stunned(bid),"inherited");
      advance();b.sendMessage("QA_READY");
    }
    case 5->{if(elapsed()>1.6){check("FINAL");clean();done=true;log("CC04_COMPLETE swaps="+swaps);}}
   }
  }catch(Exception err){done=true;clean();getLogger().log(java.util.logging.Level.SEVERE,"CC04_ABORT",err);}
 }
}
