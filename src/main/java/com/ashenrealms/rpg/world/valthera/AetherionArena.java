package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.Member;
import com.ashenrealms.rpg.world.valthera.AetherionTrial.Phase;
import java.util.*;

/** Coordinates use block centres. All deadlines use elapsed server ticks, never wall time. */
public final class AetherionArena {
    private AetherionArena(){}
    public static final Point CENTER=new Point(.5,-33.5);
    public static final int FLOOR=100,RADIUS=14;
    public static boolean inside(Point p){return CENTER.distance(p)<=RADIUS;}
    public static boolean inside(String world,double x,double y,double z){
        return AetherionTrial.WORLD.equals(world) && y>=FLOOR && y<=FLOOR+3
                && Math.hypot(x-CENTER.x(),z-CENTER.z())<=RADIUS;
    }
    public enum Move {
        MARK("Ấn thiên tinh · Rời vòng sáng",36,44,1),
        CROSS("Thập tự rạn vỡ · Né khỏi hai đường sáng",32,32,1.15),
        PULSE("Lõi bùng nổ · Ra xa tâm",40,22,1.3),
        ECLIPSE("Nhật thực · Vào sát tâm",46,22,1.3);
        public final String warning;
        public final int windup,recovery;
        public final double power;
        Move(String warning,int windup,int recovery,double power){
            this.warning=warning;
            this.windup=windup;
            this.recovery=recovery;
            this.power=power;
        }
    }
    public record Cast(Move move,Point target,long start){
        public Cast{
            Objects.requireNonNull(move);
            if(!inside(target) || start<0)throw new IllegalArgumentException("Invalid telegraph");
        }
        public long due(){return start+move.windup;}
        private double angle(){return Math.atan2(target.z()-CENTER.z(),target.x()-CENTER.x());}
        public boolean covers(Point p){
            if(!inside(p))return false;
            return switch(move){
                case MARK -> target.distance(p)<=3.5;
                case PULSE -> CENTER.distance(p)<=7;
                case ECLIPSE -> CENTER.distance(p)>=7;
                case CROSS -> {
                    double x=p.x()-CENTER.x(),z=p.z()-CENTER.z(),a=angle();
                    yield Math.min(Math.abs(x*Math.cos(a)+z*Math.sin(a)),
                            Math.abs(z*Math.cos(a)-x*Math.sin(a)))<=1.5;
                }
            };
        }
        /** Inclusive boundary samples and interior cues on the dangerous side only. */
        public List<Point> dots(){
            var points=new ArrayList<Point>();
            if(move==Move.CROSS){
                for(int k=0;k<4;k++){
                    double a=angle()+k*Math.PI/2;
                    for(int d=0;d<=13;d++){
                        for(double side:new double[]{-1.48,1.48}){
                            if(d<2)continue;
                            points.add(new Point(CENTER.x()+d*Math.cos(a)-side*Math.sin(a),
                                    CENTER.z()+d*Math.sin(a)+side*Math.cos(a)));
                        }
                        if(d%3==0 && (d!=0 || k==0))points.add(polar(CENTER,d,a));
                    }
                }
            }else if(move==Move.MARK){
                ring(points,target,3.49,32);
                ring(points,target,1.7,12);
                points.add(target);
            }else{
                ring(points,CENTER,move==Move.PULSE?6.99:7.01,48);
                ring(points,CENTER,move==Move.PULSE?4:10,24);
                ring(points,CENTER,move==Move.PULSE?1:13.8,32);
            }
            return points.stream().filter(this::covers).toList();
        }
        private static Point polar(Point p,double d,double a){
            return new Point(p.x()+d*Math.cos(a),p.z()+d*Math.sin(a));
        }
        private static void ring(List<Point> list,Point p,double d,int n){
            for(int i=0;i<n;i++)list.add(polar(p,d,2*Math.PI*i/n));
        }
    }
    public record Frame(Cast cue,boolean impact,List<Member> victims){
        static final Frame EMPTY=new Frame(null,false,List.of());
    }
    static final class Clock {
        private Phase current;
        private long last=-1,next;
        private int cursor;
        private Cast cast;
        Frame step(long tick,Phase phase,Map<Member,Point> players){
            if(tick<=last)return Frame.EMPTY;
            last=tick;
            if(phase!=current){
                current=phase;
                cast=null;
                next=tick+20;
                cursor=0;
            }
            if(phase==Phase.ABORTED || phase==Phase.DEFEATED || tick<next)return Frame.EMPTY;
            if(cast==null){
                Move move=switch(phase){
                    case SEALS -> Move.MARK;
                    case FRACTURE -> Move.CROSS;
                    case CORE -> cursor%2==0?Move.PULSE:Move.ECLIPSE;
                    default -> throw new IllegalStateException();
                };
                var order=players.keySet().stream().sorted(Comparator.comparing(Member::owner)).toList();
                cast=new Cast(move,players.get(order.get(cursor++%order.size())),tick);
            }
            if(tick<cast.due())return (tick-cast.start())%5==0?new Frame(cast,false,List.of()):Frame.EMPTY;
            Cast resolved=cast;
            cast=null;
            next=tick+resolved.move().recovery;
            var hit=players.entrySet().stream().filter(e->resolved.covers(e.getValue())).map(Map.Entry::getKey).toList();
            return new Frame(resolved,true,hit);
        }
    }
}
