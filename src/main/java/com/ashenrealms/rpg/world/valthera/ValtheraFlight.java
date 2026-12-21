package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.skills.SkillPorts.Life;
import org.bukkit.util.BoundingBox;
import org.bukkit.util.Vector;
import java.util.*;

/** One server-side bolt. Sweep only the distance actually travelled, nearest entity first. */
public final class ValtheraFlight {
    public record Contact(Life life, double distance) {}
    private final Set<Life> allowed;
    private final Set<UUID> struck=new HashSet<>();
    private final Vector direction;
    private final boolean pierces;
    private final double speed;
    private final Vector position;
    private double remaining;

    public ValtheraFlight(Vector start,Vector heading,double range,double speed,boolean pierces,Set<Life> allowed) {
        start.checkFinite();
        heading.checkFinite();
        if (heading.lengthSquared()<1e-9 || !(range>0 && range<=32) || !(speed>0 && speed<=4))
            throw new IllegalArgumentException("Invalid bolt");
        this.position=start.clone();
        this.direction=heading.clone().normalize();
        this.remaining=range;
        this.speed=speed;
        this.pierces=pierces;
        this.allowed=Set.copyOf(allowed);
    }

    public Vector start() { return position.clone(); }
    public Vector direction() { return direction.clone(); }
    public double step() { return Math.min(speed,remaining); }
    public boolean ended() { return remaining<=0; }

    /** The caller supplies the first solid obstruction or +infinity, and fresh eligible boxes. */
    public List<Contact> advance(double wall,Map<Life,BoundingBox> bodies) {
        if (ended()) return List.of();
        if (!(wall>0)) { remaining=0; return List.of(); }
        double length=step();
        double open=Math.min(wall,length);
        var contacts=new ArrayList<Contact>();
        for (var row:bodies.entrySet()) {
            Life life=row.getKey();
            if (!allowed.contains(life) || struck.contains(life.id())) continue;
            var box=row.getValue();
            double at=0;
            if (!box.contains(position)) {
                var hit=box.rayTrace(position,direction,open);
                if (hit==null) continue;
                at=hit.getHitPosition().distance(position);
            }
            if (at<wall && at<=length) contacts.add(new Contact(life,at));
        }
        contacts.sort(Comparator.comparingDouble(Contact::distance).thenComparing(c->c.life().id()));
        if (!pierces && !contacts.isEmpty()) {
            open=contacts.getFirst().distance();
            contacts.subList(1,contacts.size()).clear();
        }
        for (var hit:contacts) struck.add(hit.life().id());
        position.add(direction.clone().multiply(open));
        remaining=wall<=length || (!pierces && !contacts.isEmpty()) ? 0 : remaining-length;
        return List.copyOf(contacts);
    }
}
