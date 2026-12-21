package com.ashenrealms.rpg.world.valthera;

import java.util.*;
import static com.ashenrealms.rpg.world.valthera.Valthera.get;

/** Shared deterministic encounter clock. Each host owns one Brain, on the world thread. */
public record ValtheraBehaviour(double walk, double run, int aggro, int leash, int poise,
                                String basic, List<Move> moves) {
    public enum Shape { LINE, STRIP, ARC, CIRCLE, BOLT, FAN, AURA }
    public record Area(Shape shape,double range,double width,int hits) {
        public boolean covers(double forward,double lateral,int index) {
            if (!Double.isFinite(forward) || !Double.isFinite(lateral) || index<0 || index>=hits) return false;
            double distance=Math.hypot(forward,lateral);
            return switch (shape) {
                case AURA,CIRCLE -> distance<=range;
                case ARC -> distance<=range && forward>=distance*Math.cos(Math.toRadians(width/2))-1e-9;
                case FAN -> {
                    double angle=Math.toRadians((index-1)*12);
                    double along=forward*Math.cos(angle)+lateral*Math.sin(angle);
                    yield along>=0 && along<=range && Math.abs(lateral*Math.cos(angle)-forward*Math.sin(angle))<=width/2;
                }
                case LINE,STRIP,BOLT -> forward>=0 && forward<=range && Math.abs(lateral)<=width/2;
            };
        }
        public boolean ranged() { return shape==Shape.FAN || shape==Shape.BOLT; }
    }
    public record Move(String clip,String name,int windup,int active,int recovery,int cooldown,
                       double damage,Area area,String status) {
        public Move {
            com.ashenrealms.rpg.skills.ValtheraEffects.Status.parse(status);
            if (windup<1 || active<area.hits || recovery<1 || cooldown<1 || !Double.isFinite(damage)
                    || damage<0 || (damage==0)!=(area.shape==Shape.AURA)) throw new IllegalArgumentException(name);
        }
        public int duration() { return windup+active+recovery; }
        public int impact(int index) { return windup+index*active/area.hits; }
    }
    public ValtheraBehaviour {
        moves=List.copyOf(moves);
        if (!(walk>0 && run>walk && run<=1) || poise<1 || aggro<=0 || leash<=aggro || moves.isEmpty())
            throw new IllegalArgumentException(basic);
    }

    private static Area area(String shape) {
        return switch(shape) {
            case "Dash 4.5m" -> new Area(Shape.LINE,4.5,1.4,1);
            case "Dash 4.0m" -> new Area(Shape.LINE,4,1.4,1);
            case "Dash 3.5m" -> new Area(Shape.LINE,3.5,1.2,1);
            case "Cone 2.8m / 70°" -> new Area(Shape.ARC,2.8,70,1);
            case "Front 2.4m" -> new Area(Shape.ARC,2.4,90,1);
            case "Line 6.0m × 1.8m" -> new Area(Shape.LINE,6,1.8,1);
            case "Radius 3.0m" -> new Area(Shape.CIRCLE,3,0,1);
            case "Cone 3.2m / 110°" -> new Area(Shape.ARC,3.2,110,1);
            case "Dive Line 5.5m" -> new Area(Shape.LINE,5.5,1.4,1);
            case "2 Arrows (16m)" -> new Area(Shape.BOLT,16,1,2);
            case "Radius 3.2m" -> new Area(Shape.CIRCLE,3.2,0,1);
            case "Radius 4.5m" -> new Area(Shape.CIRCLE,4.5,0,1);
            case "Line 5.0m" -> new Area(Shape.LINE,5,1.6,1);
            case "Cone 3.5m / 100°" -> new Area(Shape.ARC,3.5,100,1);
            case "Leap 6.0m" -> new Area(Shape.LINE,6,1.6,1);
            case "Aura 8.0m" -> new Area(Shape.AURA,8,0,1);
            case "Radius 6.0m" -> new Area(Shape.CIRCLE,6,0,1);
            case "Cone 3.4m / 90°" -> new Area(Shape.ARC,3.4,90,1);
            case "Arc 4.2m / 180°" -> new Area(Shape.ARC,4.2,180,1);
            case "360° Radius 3.8m (2 hits)" -> new Area(Shape.CIRCLE,3.8,0,2);
            case "Arc 3.8m / 150°" -> new Area(Shape.ARC,3.8,150,1);
            case "3-Bolt Fan (18m)" -> new Area(Shape.FAN,18,1,3);
            case "Piercing Line 22m" -> new Area(Shape.BOLT,22,1,1);
            default -> throw new IllegalArgumentException(shape);
        };
    }
    private static int ticks(Map<String,Object> row,String key) {
        return (int)Math.ceil(((Number)row.get(key)).doubleValue()/50);
    }
    static ValtheraBehaviour parse(Map<String,Object> row, int count) {
        Map<String,Object> m=get(row,"movement");
        List<Map<String,Object>> skills=get(row,"skills");
        if (skills.size()!=count) throw new IllegalArgumentException("skill count");
        List<Move> moves=new ArrayList<>();
        for (var s:skills) {
            String clip=get(s,"clip");
            if (!clip.equals("skill_"+(moves.size()+1))) throw new IllegalArgumentException(clip);
            moves.add(new Move(clip,get(s,"name"),ticks(s,"windup_ms"),ticks(s,"active_ms"),ticks(s,"recovery_ms"),
                    (int)Math.ceil(((Number)s.get("cd_s")).doubleValue()*20),get(s,"dmg_mult"),
                    area(get(s,"shape")),get(s,"status")));
        }
        String basic=get(row,"attack");
        boolean ranged=basic.equals("h_ranged_shot");
        Area strike=ranged ? new Area(Shape.BOLT,(int)get(m,"aggro_range"),1,1)
                : new Area(Shape.ARC,basic.equals("h_halberd_sweep")?3.8:2.3,90,1);
        moves.add(new Move("attack",basic,ranged?9:5,2,ranged?15:10,ranged?32:20,1,strike,""));
        return new ValtheraBehaviour(get(m,"walk_speed"),get(m,"run_speed"),get(m,"aggro_range"),
                get(m,"leash_range"),get(m,"poise"),basic,moves);
    }

    public static final class Brain {
        private final ValtheraBehaviour profile;
        private final Map<Move,Long> cooldown=new HashMap<>();
        private Move current;
        private long start;
        private int next;
        private long available;
        public Brain(ValtheraBehaviour profile) { this.profile=profile; }
        public Move current() { return current; }
        boolean ready(String clip,long tick) {
            return profile.moves.stream().anyMatch(m->m.clip.equals(clip) && tick>=cooldown.getOrDefault(m,0L));
        }
        /** Only a completed flank may skip recovery. The bite still pays its own windup and cooldown. */
        public Move followFlank(long tick,double distance) {
            if (current==null || !Warhound.FLANK.equals(current.clip) || next!=1
                    || tick<=start+current.windup || tick>start+current.windup+current.active
                    || !ready(Warhound.JAW,tick) || !Double.isFinite(distance) || distance<0 || distance>7.5) return null;
            current=null;
            available=tick;
            return begin(tick,distance,false,m->Warhound.JAW.equals(m.clip),1);
        }
        public boolean recovering(long tick) { return current==null && tick<available; }
        public Move begin(long tick,double distance,boolean allies) {
            return begin(tick,distance,allies,m->true,1);
        }
        Move begin(long tick,double distance,boolean allies,java.util.function.Predicate<Move> allowed,double speed) {
            if (current!=null || recovering(tick) || !Double.isFinite(distance) || distance<0) return null;
            for (var move:profile.moves) {
                double range=move.area.shape==Shape.STRIP?Math.hypot(move.area.range,move.area.width/2):move.area.range;
                if (!allowed.test(move) || tick<cooldown.getOrDefault(move,0L) || distance>range
                        || (move.area.shape==Shape.AURA && !allies)) continue;
                current=speed==1?move:new Move(move.clip,move.name,(int)Math.ceil(move.windup/speed),
                        Math.max(move.area.hits,(int)Math.ceil(move.active/speed)),(int)Math.ceil(move.recovery/speed),
                        move.cooldown,move.damage,move.area,move.status);
                start=tick;
                next=0;
                cooldown.put(move,tick+move.cooldown);
                available=tick+current.duration();
                return current;
            }
            return null;
        }
        public void interrupt() { current=null; }
        /** One impact at most per tick. Never replay missed impacts after an interruption. */
        public int advance(long tick) {
            if (current==null) return -1;
            long elapsed=tick-start;
            if (elapsed>=current.windup+current.active) { current=null; return -1; }
            while (next<current.area.hits && current.impact(next)<elapsed) next++;
            return next<current.area.hits && current.impact(next)==elapsed ? next++ : -1;
        }
    }
}
