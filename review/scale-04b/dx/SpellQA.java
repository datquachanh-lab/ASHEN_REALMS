package qa;
import java.util.*;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.command.*;
import org.bukkit.event.*;
import org.bukkit.event.entity.EntityRemoveEvent;
import org.bukkit.plugin.java.JavaPlugin;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.combat.CombatTarget.NonPlayerTarget;
import com.ashenrealms.rpg.skills.*;
import com.ashenrealms.rpg.skills.SkillPorts.*;
import com.ashenrealms.rpg.resources.*;
import com.ashenrealms.rpg.stats.*;
import com.ashenrealms.rpg.character.SessionRegistry;
import com.ashenrealms.rpg.combat.CombatTarget.PlayerTarget;
import com.ashenrealms.rpg.skills.SkillPorts.Effect;
public final class SpellQA extends JavaPlugin implements Listener {
 Object skills;java.lang.reflect.Method hit;
 SkillCatalog catalog; Object scene;
 CombatSkillBridge.Scene port;
 NonPlayerCombatRegistry registry;
 Map<?,?> tracked,observed,pools,retired;
 World world;
 int stage=-1, batches,removed;
 long last;
 Set<UUID> active=new HashSet<>();
 NonPlayerTarget keeper;
 NonPlayerCombatRegistry.Snapshot original;
 List<NonPlayerTarget> cohort=new ArrayList<>();
 void require(boolean v,String msg){if(!v)throw new IllegalStateException(msg);}
 Object field(Object o,String name)throws Exception{
  var f=o.getClass().getDeclaredField(name);f.setAccessible(true);return f.get(o);
 }
 void log(String s){getLogger().info("DZ tick="+Bukkit.getCurrentTick()+" "+s);}
 public void onEnable(){
  try{
   require(getDataFolder().getAbsolutePath().replace('\\','/').endsWith("/04b33_skill_dz/server/plugins/SpellQA"),"scope");
   require(Bukkit.getIp().equals("127.0.0.1"),"ip");
   var core=Bukkit.getPluginManager().getPlugin("AshenRPG");
   skills=field(core,"skills");hit=Arrays.stream(skills.getClass().getDeclaredMethods()).filter(m->m.getName().equals("afterHit")).findFirst().orElseThrow();hit.setAccessible(true);
   catalog=(SkillCatalog)field(field(core,"skills"),"catalog");scene=field(field(core,"skills"),"scene");port=(CombatSkillBridge.Scene)scene;
   registry=(NonPlayerCombatRegistry)field(scene,"registry");
   require((boolean)field(registry,"globalSequence"),"mode");
   tracked=(Map<?,?>)field(scene,"mobs");observed=(Map<?,?>)field(scene,"observedHp");
   pools=(Map<?,?>)field(registry,"pools");retired=(Map<?,?>)field(registry,"lastGeneration");
   Bukkit.getPluginManager().registerEvents(this,this);
   log("ARMED");
  }catch(Exception e){throw new IllegalStateException(e);}
 }
 public boolean onCommand(CommandSender sender, Command command,String name,String[] args){
  if(!(sender instanceof ConsoleCommandSender)||stage!=-1)return false;
  world=Bukkit.getWorld("floor_01_valthera");stage=0;begin=Bukkit.getCurrentTick();return true;
 }


 int begin,round,at;
 Trial t;
 String[] names={"shield_bash","frost_nova","counter_stance","hunter_trap"};
 String[] marks={"STUN","ROOT","STAGGER","ROOT"};
 String name,mark;
 boolean wave;
 class Trial implements CombatSkillBridge.Scene {
  final SessionRegistry sessions=new SessionRegistry();
  final ResourceManager pools=new ResourceManager(ResourceMaxChangePolicy.CLAMP_CURRENT);
  final CombatLife combat=new CombatLife(sessions,pools,new CombatClock(System::nanoTime));
  final CombatHits pipeline=new CombatHits(combat,pools,new CombatHits.Hooks(){
   public DamageInput.Armor armor(SessionKey k){return new DamageInput.Armor(0,0,0,0);}
   public void lethal(SessionKey k,boolean exempt){throw new IllegalStateException("lethal");}
  });
  final CombatSkillBridge bridge=new CombatSkillBridge(catalog,combat,pipeline,pools,registry,this);
  final Life owner,other,third; Life recent,first;Map<Object,Life> ids=new HashMap<>();
  Life spawn(){
   var key=sessions.beginSession(UUID.randomUUID());
   pools.initializeOrSync(key.uuid(),new StatManager(null,null,null).recalculateUnassigned(key.uuid()));
   require(combat.enter(key),"life");return new Life(key,1,world.getUID());}
  Trial(){owner=spawn();other=spawn();third=spawn();

   pipeline.observe(h->{if(h.parried())parry=true;});
  }
  boolean parry,aim=true;
  void cast(Life source,String skill){
   var s=catalog.get(skill);
   var a=new Actor(source,s.ownerId(),"human",1,100,pools.getMax(source.id(),ResourceType.HP),0,Map.of("STR",10.,"DEF",10.,"INT",10.,"DEX",10.,"CRIT",0.));
   bridge.casts().start(a,s.slot(),skill).orElseThrow();
   bridge.advance();
  }
  void start(){
   cast(owner,name);
   if(name.equals("counter_stance")){
    var attack=new CombatHits.Attack(DamageType.PHYSICAL,new DamageInput.Power(12,0,1),
       DamageInput.Critical.disabled(),0,15,1,false,false,null);
    pipeline.hit(owner.session(),other.session(),CombatHits.Cause.DIRECT,new CombatHits.Policy(true,false,true,true,true),false,attack,0);
    require(parry,"parry");
   }
  }
  boolean marked(){return bridge.casts().executor().effects().strongest(other.id(),"control-"+mark)>0;}
  void change(){
   aim=false;
   if(wave){
    double mp=pools.getCurrent(other.id(),ResourceType.MP);
    cast(other,"purifying_wave");
    require(mp-pools.getCurrent(other.id(),ResourceType.MP)==22,"mp");
    require(bridge.casts().executor().effects().strongest(other.id(),"cleanse-immunity")>0,"immunity");
   }else{
    bridge.clearSession(owner);combat.quit(owner.session());
    require(sessions.endSession(owner.id(),owner.session().sessionEpoch())&&!bridge.current(owner),"quit");
   }
  }
  void snap(String step,boolean expect){
   var s=combat.peekStatus(other.session(),System.nanoTime());
   long root=s.rootRemainingNanos(),hard=s.stunRemainingNanos();
   double before=pools.getCurrent(other.id(),ResourceType.STA);
   boolean m=marked(),d=combat.dodge(other.session(),false,0);
   double cost=before-pools.getCurrent(other.id(),ResourceType.STA);
   log("OBS skill="+name+" mode="+(wave?"wave":"quit")+" step="+step+" marker="+m+" root="+root+" hard="+hard+" dodge="+d+" cost="+cost+" poise="+combat.staggered(other.session()));
   require(m==expect&&d!=m&&cost==(d?25:0)&&!combat.staggered(other.session()),"lock");
   require((root>0)==(expect&&mark.equals("ROOT"))&&(hard>0)==(expect&&!mark.equals("ROOT")),"deadline");
  }
  public Life lifeOf(UUID id){return owner.id().equals(id)?owner:other.id().equals(id)?other:third.id().equals(id)?third:null;}
  public CombatTarget target(UUID id){return lifeOf(id)!=null?new PlayerTarget(lifeOf(id).session(),world.getUID().toString()):port.target(id);}
  public Target playerView(PlayerTarget p){return new Target(p.id(),TargetKind.PLAYER,"human",0,0,100,1,0);}
  public List<CombatCandidate> candidates(Cast c,SkillPhase.Kind phase,int n,double range,double radius,double angle){
   return aim?List.of(inspect(c,target(other.id()),phase,n)):List.of();
  }
  public CombatCandidate inspect(Cast c,CombatTarget t,SkillPhase.Kind phase,int n){
   return new CombatCandidate(t,0,false,false,false,false,true,false,true,true,true);
  }
  public Blink blink(Life who,double range){throw new IllegalStateException();}
  public double distance(UUID a,UUID b){return 2;}
  public double roll(){return .99;}
  public boolean partyAvailable(Life l){return false;}
  public List<Target> partyMembers(Life l){return List.of();}
  public boolean insideZone(Cast c,UUID id,int n){return false;}
  public boolean stunned(UUID id){return false;}
  public void cleanse(Cast c,UUID id,List<String> removed){}
  public void effect(Cast c,UUID id,Effect effect,double amount,double seconds){}

 }
 void next(){
  t.bridge.close();t=null;
  if(++round==8){stage=-2;log("DZ_COMPLETE");}else stage=0;
 }
 @EventHandler public void end(com.destroystokyo.paper.event.server.ServerTickEndEvent event){
  if(stage<0)return;
  try{
   int n=Bukkit.getCurrentTick();require(n-begin<540&&Bukkit.getOnlinePlayers().isEmpty(),"scope");
   if(stage==0){
    name=names[round/2];mark=marks[round/2];wave=round%2==1;t=new Trial();t.start();stage=1;
   }
   t.bridge.advance();
   if(stage==1&&t.marked()){
    t.snap("hit",true);at=n;stage=2;
   }else if(stage==2&&n-at>=2){
    t.change();t.snap("after",!wave);if(wave)next();else stage=3;
   }else if(stage==3&&!t.marked()){
    t.snap("expiry",false);next();
   }
  }catch(Throwable ex){stage=-2;getLogger().log(java.util.logging.Level.SEVERE,"DZ_ABORT",ex);if(t!=null)t.bridge.close();}
 }
}
