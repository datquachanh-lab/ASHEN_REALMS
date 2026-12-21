package qa;
import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import org.bukkit.*;
import org.bukkit.entity.Husk;
import org.bukkit.attribute.Attribute;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.*;

public final class StrengthProbe extends JavaPlugin {
    private int cursor,n;
    public void onEnable(){
        Bukkit.getScheduler().runTaskTimer(this,task->{
            try{
                check(Boolean.getBoolean("qa.strength") && Bukkit.getOnlinePlayers().isEmpty()
                    && Bukkit.getIp().equals("127.0.0.1"),"sandbox");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                Object skills=field(core.getCombat(),"skills"),scene=field(skills,"scene"),a=field(skills,"valthera");
                var registry=(NonPlayerCombatRegistry)field(scene,"registry");
                var hosts=(Map<?,?>)field(a,"hosts");
                var book=TowerBestiary.load();
                int f=cursor/6+1;
                {
                    String name=TowerPortal.FLOORS.get(f-1);
                    var w=Objects.requireNonNull(Bukkit.getWorld(name));
                    var atlas=f==1?((Valthera)field(a,"rules")).atlas():((UpperHunts)call(a,"upper",new Class[]{World.class},w)).atlas();
                    check(atlas.terrainV4()&&w.getWorldType()==WorldType.FLAT,"preset");
                    { int i=cursor%6;
                        var z=atlas.zones().get(i);
                        var p=atlas.waypoint(i).orElseThrow();
                        var at=new Location(w,p.x()+.5,120,p.z()+.5);
                        var blocks=new ArrayList<org.bukkit.block.Block>();
                        try {
                            for(int x=-4;x<=4;x++)for(int y=-4;y<=4;y++){
                                var b=at.getBlock().getRelative(x,-1,y);
                                check(b.getType().isAir(),"empty");
                                b.setType(Material.STONE,false);
                                blocks.add(b);
                            }
                            for(String id:List.of(z.normal().get(0),z.elite())){
                                var m=book.require(name,id).mob();
                                var before=new HashSet<>(hosts.keySet());
                                call(a,"spawnHost",new Class[]{Location.class,Valthera.Mob.class,int.class},at,m,0);
                                var h=hosts.entrySet().stream().filter(e->!before.contains(e.getKey())).findFirst().orElseThrow().getValue();
                                var entity=(Husk)field(h,"entity");
                                try{
                                    int level=(int)field(h,"level");
                                    var spec=atlas.huntStats(m,level);
                                    var target=(CombatTarget.NonPlayerTarget)call(scene,"target",new Class[]{UUID.class},entity.getUniqueId());
                                    check(level>=atlas.low(i)&&level<=atlas.high(i)&&spec.equals(field(field(h,"agent"),"spec")),"agent");
                                    check(registry.snapshot(target).orElseThrow().hp()==spec.hp(),"logical");
                                    check(entity.getHealth()==Math.min(1024,spec.hp())&&entity.getAttribute(Attribute.ATTACK_DAMAGE).getBaseValue()==spec.damage(),"physical");
                                    getLogger().info("strength-row "+f+" "+(i+1)+" "+id+" "+level+" "+spec.hp()+" "+spec.damage());
                                    n++;
                                }finally{call(a,"retire",new Class[]{org.bukkit.entity.Mob.class},entity);}
                            }
                        }finally{blocks.forEach(b->b.setType(Material.AIR,false));}
                    }
                }
                if(++cursor<42)return;
                check(n==84,"count");
                getLogger().info("strength-verified samples="+n+" warm="+Boolean.getBoolean("qa.warm"));
            }catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"strength-failed",t);}
            task.cancel(); getLogger().info("strength-finished");
        },50,2);
    }
}
