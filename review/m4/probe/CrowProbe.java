package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.valthera.*;
import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.check;

/** Real Paper physics and fixed target positions. No damage, inventory, players or claims. */
public final class CrowProbe extends JavaPlugin {
    private final List<Block> terrain=new ArrayList<>();
    private final List<Husk> hosts=new ArrayList<>();
    private final List<CrowDive> jumps=new ArrayList<>();
    private final double[] peak=new double[7];
    private World w;
    private int tick;
    private boolean done;
    private void place(int x,int y,int z){
        var b=w.getBlockAt(x,y,z);
        check(b.getType().isAir(),"empty");
        b.setType(Material.STONE,false);
        terrain.add(b);
    }
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try {prepare();} catch(Throwable t){fail(t);}
        },60);
    }
    private void prepare() throws Exception{
        w=Objects.requireNonNull(Bukkit.getWorld("floor_01_valthera"));
        check(w.getDifficulty()==Difficulty.NORMAL && Bukkit.getOnlinePlayers().isEmpty() && w.getWorldType()==WorldType.FLAT,"sandbox");
        w.addPluginChunkTicket(30,30,this);
        for(int x=480;x<495;x++)for(int z=480;z<496;z++)
            if(!(x==485 && z==487))place(x,73,z);
        for(int y=74;y<=77;y++)place(485,y,483);
        place(482,77,485);
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var move=Valthera.load().behaviour(CrowDive.ID).moves().getFirst();
        var spec=Valthera.load().registry().get(CrowDive.ID);
        for(int n=0;n<7;n++){
            var start=new Location(w,482.5,74,481.5+2*n);
            var h=ValtheraHost.spawn(core,start,spec,8);
            Bukkit.getMobGoals().removeAllGoals(h);
            hosts.add(h);
            boolean restrict=n==4;
            jumps.add(new CrowDive(h,new org.bukkit.util.Vector(1,0,0),move,p->!restrict || p.getX()<487));
        }
        Bukkit.getScheduler().runTaskTimer(this,()->{
            if(done)return;
            try{step();}catch(Throwable t){fail(t);}
        },6,1);
    }
    private final int[] hits=new int[7];
    private final UUID victim=UUID.randomUUID();
    private void step(){
        check(Bukkit.getOnlinePlayers().isEmpty(),"login");
        for(int n=0;n<7;n++){
            var h=hosts.get(n);
            var j=jumps.get(n);
            if(n==5 && tick==5)h.setHealth(h.getHealth()-1);
            if(n==6 && tick==7)for(int y=74;y<=77;y++)place(485,y,493);
            var pos=h.getLocation();
            peak[n]=Math.max(peak[n],pos.getY()-74);
            j.step();
            var target=new Location(w,487.5,74,481.5+2*n);
            if(j.contact(victim,target))hits[n]++;
            check(!j.contact(victim,target),"duplicate");
            check(!j.contact(UUID.randomUUID(),target.clone().add(0,0,.71)),"sidestep");
            check(!j.contact(UUID.randomUUID(),target.clone().add(.51,0,0)),"past edge");
            if(tick<=6)check(hits[n]==0,"early");
            if(tick==15){
                double dx=pos.getX()-482.5;
                getLogger().info("crow-lane="+n+" x="+dx+" y="+pos.getY()+" peak="+peak[n]+" finished="+j.finished()+" hits="+hits[n]+" gravity="+h.hasGravity());
                check(j.finished()==(n==0) && hits[n]==(n==0?1:0) && h.hasGravity(),"outcome");
                if(n==0)check(Math.abs(dx-5.5)<.08 && Math.abs(peak[n]-2.2)<.05,"curve");
                else if(n<6)check(Math.abs(dx)<.05,"preflight");
                else check(dx>0 && dx<2.5,"interrupted");
            }
        }
        if(++tick==16){getLogger().info("crow-verified=7");finish();}
    }
    private void fail(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"crow-failed",t);finish();}
    private void finish(){
        if(done)return;
        done=true;
        hosts.forEach(Entity::remove);
        terrain.forEach(b->b.setType(Material.AIR,false));
        if(w!=null)w.removePluginChunkTickets(this);
        getLogger().info("crow-finished");
    }
    @Override public void onDisable(){finish();}
}
