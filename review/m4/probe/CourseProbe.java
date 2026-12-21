package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import org.bukkit.*;
import org.bukkit.entity.Villager;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

/** Disposable, no-player geometry fixture. The second boot only inspects. */
public final class CourseProbe extends JavaPlugin {
    record Key(World world,int x,int z){}
    record Span(int z,int left,int right,int y,int air,int flags){}
    record Job(Key key,CompletableFuture<Chunk> load){}
    final Map<Key,List<Span>> jobs=new LinkedHashMap<>();
    final ArrayList<Job> active=new ArrayList<>();
    final boolean warm=Boolean.getBoolean("qa.warm");
    Iterator<Key> todo;
    int done,columns,gold,obsidian,practice;
    boolean stopped;

    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,()->{
        try{
            var here=Path.of("").toRealPath();
            check(here.endsWith(Path.of(".runtime_sandbox","m4_bossbook","course","server"))
                &&Boolean.getBoolean("qa.course")&&Bukkit.getIp().equals("127.0.0.1")&&Bukkit.getPort()==25755
                &&Bukkit.getOnlinePlayers().isEmpty(),"isolated copy");
            var worlds=new HashSet<>(TowerPortal.FLOORS);
            worlds.add(TowerPortal.HUB);worlds.add(TowerPortal.FINALE);
            // Resolve each approved world once before scheduling any chunk writes.
            var checked=new HashMap<String,World>();
            for(String name:worlds){
                World w=Objects.requireNonNull(Bukkit.getWorld(name));
                check(w.getWorldFolder().toPath().toRealPath().equals(here.resolve(name)),"world path");
                checked.put(name,w);
            }
            int count=0;
            for(String line:Files.readAllLines(Path.of("course.tsv"))){
                var p=line.split("\\t");
                check(worlds.contains(p[0]),"scope");
                World w=checked.get(p[0]);
                int z=Integer.parseInt(p[1]),a=Integer.parseInt(p[2]),b=Integer.parseInt(p[3]);
                int y=Integer.parseInt(p[4]),air=Integer.parseInt(p[5]),bits=Integer.parseInt(p[6]);
                check(a>=-1000&&a<=b&&b<=1000&&z>=-1000&&z<=1000&&y>=62&&y<=110&&air>=3&&air<=26&&bits>=0&&bits<=5,"bounds");
                count+=b-a+1;
                for(int i=a>>4;i<=b>>4;i++){
                    var key=new Key(w,i,z>>4);
                    jobs.computeIfAbsent(key,k->new ArrayList<>()).add(new Span(z,Math.max(i*16,a),Math.min(i*16+15,b),y,air,bits));
                }
            }
            check(count==1184639,"columns");
            if(!warm)Files.createFile(Path.of("course-started"));
            else check(Files.isRegularFile(Path.of("course-started")),"cold setup");
            todo=jobs.keySet().iterator();
            getLogger().info("course-start chunks="+jobs.size()+" warm="+warm);
            Bukkit.getScheduler().runTaskTimer(this,task->{
                if(stopped){task.cancel();return;}
                try{pulse();}catch(Throwable t){finish(t);}
            },1,1);
        }catch(Throwable t){finish(t);}
    },50);}
    private void pulse(){
        check(Bukkit.getOnlinePlayers().isEmpty(),"unexpected viewer");
        long start=System.nanoTime();
        for(var it=active.iterator();it.hasNext();){
            var job=it.next();
            if(!job.load.isDone())continue;
            var c=Objects.requireNonNull(job.load.join());
            var k=job.key;
            check(c.getWorld()==k.world&&c.getX()==k.x&&c.getZ()==k.z,"chunk identity");
            for(var s:jobs.get(k))for(int x=s.left;x<=s.right;x++){
                boolean pad=x==45&&s.z==52&&k.world.getName().equals("floor_01_valthera");
                var block=pad?Material.LODESTONE:(s.flags&2)!=0?Material.GOLD_BLOCK:
                        (s.flags&4)!=0?Material.CRYING_OBSIDIAN:Material.STONE;
                if(pad)practice++;
                if(block==Material.GOLD_BLOCK)gold++;
                if(block==Material.CRYING_OBSIDIAN)obsidian++;
                int u=x&15,v=s.z&15;
                for(int y=s.y+s.air-1;y>=s.y-1;y--){
                    var b=c.getBlock(u,y,v);
                    var expected=y==s.y-1?block:Material.AIR;
                    if(b.getType()!=expected){
                        if(warm)throw new IllegalStateException("drift "+k+" "+x+"/"+y+"/"+s.z+" "+b.getType()+" expected "+expected);
                        b.setType(expected,false);
                        if(b.getType()!=expected)throw new IllegalStateException("placement "+b);
                    }
                }
                columns++;
            }
            it.remove();
            if(++done%500==0)getLogger().info("course-progress "+done+"/"+jobs.size());
            if(System.nanoTime()-start>12_000_000L)break;
        }
        while(active.size()<32&&todo.hasNext()){
            var k=todo.next();
            active.add(new Job(k,k.world.getChunkAtAsync(k.x,k.z,!warm)));
        }
        if(!todo.hasNext()&&active.isEmpty()){
            check(done==jobs.size()&&columns==1184639&&gold==153&&obsidian==7&&practice==1,"totals");
            validateResidents();
            finish(null);
        }
    }
    @SuppressWarnings("unchecked")
    private void validateResidents(){
        try{
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            var g=field(field(field(core.getCombat(),"skills"),"valthera"),"givers");
            var residents=(Map<Valthera.Giver,Villager>)field(g,"active");
            for(String name:TowerPortal.FLOORS){
                World w=Bukkit.getWorld(name);
                var sites=switch(TowerPortal.FLOORS.indexOf(name)){
                    case 0->((Valthera)field(g,"rules")).residents();
                    case 1->((Sylvaris)field(g,"forest")).givers();
                    case 2->((Khazrund)field(g,"mines")).givers();
                    default->((FrontierRoute)field(g,"route")).world(name).givers();
                };
                var viewers=new ArrayList<Location>();
                for(var n:sites){
                    viewers.add(new Location(w,n.x(),n.y(),n.z()));
                    if(!w.isChunkLoaded(n.x()>>4,n.z()>>4))w.loadChunk(n.x()>>4,n.z()>>4,false);
                }
                call(g,"refresh",new Class[]{World.class,List.class},w,viewers);
                for(var n:sites){
                    var npc=Objects.requireNonNull(residents.get(n),n.id());
                    var pos=npc.getLocation();
                    check(npc.isValid()&&!npc.isPersistent()&&pos.getWorld()==w&&pos.getBlockX()==n.x()
                            &&pos.getBlockY()==n.y()&&pos.getBlockZ()==n.z(),"pin "+n.id());
                    getLogger().info("course-npc "+name+" "+n.id()+" "+n.x()+" "+n.y()+" "+n.z());
                }
                call(g,"refresh",new Class[]{World.class,List.class},w,List.of());
                check(residents.isEmpty(),"departure");
            }
        }catch(Exception e){throw new IllegalStateException(e);}
    }
    void finish(Throwable t){
        stopped=true;
        if(t==null)getLogger().info("course-verified warm="+warm+" chunks="+done+" columns="+columns+" gold="+gold+" rally="+obsidian+" training="+practice);
        else getLogger().log(java.util.logging.Level.SEVERE,"course-failed",t);
        getLogger().info("course-finished");
    }
}
