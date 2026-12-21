package qa;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.valthera.*;
import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.util.Vector;
import java.util.*;

public final class TravelProbe extends JavaPlugin {
    private static final Vector EAST=new Vector(1,0,0);
    private final List<Block> created=new ArrayList<>();
    private final List<Entity> entities=new ArrayList<>();
    private final List<Lane> lanes=new ArrayList<>();
    private World floor;
    private int tick;
    private boolean ended;
    private record Lane(String name,Husk body,Location start,double reach,ValtheraRush rush,
                        UUID sample,UUID flank,boolean wall,List<Double> positions,List<Integer> contacts) {}

    private void block(int x,int y,int z) {
        Block b=floor.getBlockAt(x,y,z);
        if (!b.getType().isAir()) throw new IllegalStateException("expected clear air");
        b.setType(Material.STONE,false);
        created.add(b);
    }

    @Override public void onEnable() {
        Bukkit.getScheduler().runTaskLater(this,()->{
            try {
                floor=Objects.requireNonNull(Bukkit.getWorld("floor_01_valthera"));
                if (!Bukkit.getOnlinePlayers().isEmpty() || floor.getDifficulty()!=Difficulty.NORMAL
                        || floor.getWorldType()!=WorldType.FLAT) throw new IllegalStateException("QA only");
                var core=Objects.requireNonNull(Bukkit.getPluginManager().getPlugin("AshenRPG"));
                var rules=Valthera.load();
                for (int z=0;z<=2;z++) floor.addPluginChunkTicket(0,z,this);
                for(int x=0;x<12;x++) for(int z=0;z<37;z++) block(x,79,z);
                int lane=0;
                for (String id:List.of("ash_boar","ashen_wolf","scavenger_crow","rusted_rat",
                        "rotting_hound","oathbreaker_knight","briar_stalker","ash_boar")) {
                    int z=2+4*lane;
                    boolean wall=lane==7;
                    if (wall) { block(5,80,z); block(5,81,z); }
                    String key="valthera_"+id;
                    var at=new Location(floor,2.5,80,z+.5);
                    var spec=rules.registry().get(key);
                    var h=ValtheraHost.spawn(core,at,spec,spec.minLevel());
                    entities.add(h);
                    Bukkit.getMobGoals().removeAllGoals(h);
                    var move=rules.behaviour(key).moves().getFirst();
                    lanes.add(new Lane(id,h,at,move.area().range(),new ValtheraRush(h,EAST,move),
                            UUID.randomUUID(),UUID.randomUUID(),wall,new ArrayList<>(),new ArrayList<>()));
                    lane++;
                }
                var golem=floor.spawn(new Location(floor,8.5,80,34.5),IronGolem.class,g->g.setAI(false));
                entities.add(golem);
                shot(golem,false);
                block(5,81,34);
                shot(golem,true);
                Bukkit.getScheduler().runTaskTimer(this,()->{
                    if (ended) return;
                    try { sample(); }
                    catch(Throwable error) { fail(error); }
                },6,1);
            } catch(Throwable error) { fail(error); }
        },60);
    }

    private void shot(IronGolem golem,boolean wall) {
        // Geometry-only token using a golem UUID, never registered as an actual player.
        Life probe=new Life(new SessionKey(golem.getUniqueId(),1),1,floor.getUID());
        var bolt=new ValtheraFlight(new Vector(2.5,81.3,34.5),EAST,16,1.6,false,Set.of(probe));
        int contacts=0,steps=0;
        while(!bolt.ended() && ++steps<=12) {
            var hit=floor.rayTraceBlocks(bolt.start().toLocation(floor),bolt.direction(),bolt.step(),FluidCollisionMode.NEVER,true);
            contacts+=bolt.advance(hit==null?Double.POSITIVE_INFINITY:hit.getHitPosition().distance(bolt.start()),
                    Map.of(probe,golem.getBoundingBox().expand(.15))).size();
        }
        getLogger().info("bolt wall="+wall+" contacts="+contacts+" steps="+steps+" stopX="+bolt.start().getX());
        if (!bolt.ended() || contacts!=(wall?0:1)) throw new IllegalStateException("bolt");
    }

    private void sample() {
        if (!Bukkit.getOnlinePlayers().isEmpty()) throw new IllegalStateException("player present");
        for (var lane:lanes) {
            if (!lane.body.isValid()) throw new IllegalStateException("lost body");
            lane.positions.add(lane.body.getLocation().getX()-lane.start.getX());
            if (lane.rush.done()) continue;
            lane.rush.step(p->p.getX()<11);
            if (lane.rush.contact(lane.sample,lane.start.clone().add(3,0,0))) lane.contacts.add(tick);
            if (lane.rush.contact(lane.flank,lane.start.clone().add(2,0,1.3))) throw new IllegalStateException("flank");
        }
        if (++tick<12) return;
        boolean ok=true;
        for(var l:lanes) {
            double end=l.positions.getLast();
            boolean pass=l.rush.done() && l.contacts.size()==(l.wall?0:1) && (l.wall ? end>0 && end<2.5 : Math.abs(end-l.reach)<.25);
            getLogger().info("lane="+l.name+" wall="+l.wall+" reach="+l.reach+" contacts="+l.contacts+" pass="+pass+" x="+l.positions);
            ok &= pass;
        }
        if(!ok) throw new IllegalStateException("lane check");
        finish();
    }
    private void fail(Throwable error) {
        getLogger().log(java.util.logging.Level.SEVERE,"travel probe failed",error);
        finish();
    }
    private void finish() {
        if (ended) return;
        ended=true;
        entities.forEach(Entity::remove);
        created.forEach(b->b.setType(Material.AIR,false));
        if (floor!=null) floor.removePluginChunkTickets(this);
        getLogger().info("travel-probe-finished");
    }
    @Override public void onDisable() { finish(); }
}
