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
public final class OverlapQA extends JavaPlugin implements Listener {
 AshenRPG core; Object skills; CombatSkillBridge br;
 final UUID id=UUID.fromString("597b8668-c570-3381-8404-90fc22d4c220");
 static final String old="73ed27e6-8e50-44f0-89e8-bd39b5d06edb";
 static final String[] names={"basic_vanguard","shield_bash","heavy_strike","purifying_wave","counter_stance","human_resolve","unbreakable"};
 final Set<String> seen=new HashSet<>();Player p;
 void log(String s){getLogger().info("ADM03 tick="+Bukkit.getCurrentTick()+" ns="+System.nanoTime()+" "+s);}
 Object field(Object o,String n)throws Exception{var f=o.getClass().getDeclaredField(n);f.setAccessible(true);return f.get(o);}
 Map<?,?> map(Object o,String n)throws Exception{return (Map<?,?>)field(o,n);}
 void require(boolean b,String s){if(!b)throw new IllegalStateException(s);}
 public void onEnable(){
  try{
   require(getDataFolder().toPath().toAbsolutePath().normalize().toString().replace('\\','/').endsWith("/m22_overlap/server/plugins/OverlapQA"),"sandbox");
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


 int phase;
 long start,deadline;
 com.ashenrealms.rpg.skills.CastArbiter.Token prior,next;
 void pool(Player who){
  log("POOL "+who.getName()+" life="+br.lifeOf(who.getUniqueId())+" character="+core.getCharacterManager().generation(who.getUniqueId())+" hp="+get(who,ResourceType.HP)+" mp="+get(who,ResourceType.MP)+" sta="+get(who,ResourceType.STA)+" poise="+get(who,ResourceType.POISE));
 }
 void arena(){
  require(p.teleport(new Location(p.getWorld(),0,-60,0,0,0))&&b.teleport(new Location(p.getWorld(),0,-60,1.9,180,0)),"place");
  for(Player who:new Player[]{p,b})who.addScoreboardTag("ashen.arena");
 }
 @EventHandler public void end(com.destroystokyo.paper.event.server.ServerTickEndEvent e){
  if(done)return;
  try{
   long now=System.nanoTime();
   switch(phase){
    case 0->{
     p=Bukkit.getPlayer(id);b=Bukkit.getPlayer(bid);
     if(ready(p)&&seen.add("A"))pool(p);
     if(ready(b)&&seen.add("B"))pool(b);
     if(!ready(p)||!ready(b))return;
     selA=p.getInventory().getHeldItemSlot();selB=b.getInventory().getHeldItemSlot();
     arena();start=now;phase++;
    }
    case 1->{
     if(now-start<3800000000L)return;
     snap("BEFORE");use(p,2);
     prior=br.casts().windup(br.lifeOf(id).session());
     require(prior!=null,"windup");
     var oldClock=(CombatClock.Deadline)field(prior,"windup");
     deadline=oldClock.startedAt()+oldClock.durationNanos();log("OLD_CLOCK "+oldClock);
     log("OLD id="+prior.cast().id()+" state="+prior.state()+" sta="+get(p,ResourceType.STA));
     phase++;
    }
    case 2->{clean();p.kickPlayer("QA_REJOIN");log("QUIT state="+prior.state());phase++;}
    case 3->{
     var fresh=Bukkit.getPlayer(id);
     if(fresh==null||fresh==p||!ready(fresh))return;
     p=fresh;pool(p);log("RETURN left="+(deadline-System.nanoTime())+" old="+prior.state()+" cooldown="+br.casts().remaining(id,"heavy_strike"));
     require(!prior.cast().life().session().equals(br.lifeOf(id).session()),"epoch");
     arena();snap("FRESH");use(p,2);next=br.casts().windup(br.lifeOf(id).session());
     require(next!=null,"fresh windup");log("NEW id="+next.cast().id()+" state="+next.state());start=now;
     var freshClock=(CombatClock.Deadline)field(next,"windup");
     log("NEW_CLOCK "+freshClock+" overlap="+(deadline-freshClock.startedAt()));
     require(freshClock.startedAt()<deadline,"no overlap");phase++;
    }
    case 4->{
     if(now<deadline)return;
     snap("ACROSS_DEADLINE");
     log("STATE old="+prior.state()+" fresh="+next.state()+" cooldown="+br.casts().remaining(id,"heavy_strike"));
     require(br.casts().windup(br.lifeOf(id).session())==next,"lost pending");phase++;
    }
    case 5->{if(now-start<1300000000)return;snap("AFTER_NEW");clean();done=true;log("ADM03_COMPLETE old="+prior.state()+" new="+next.state());}
   }
  }catch(Exception err){done=true;clean();getLogger().log(java.util.logging.Level.SEVERE,"ADM03_ABORT",err);}
 }
}
