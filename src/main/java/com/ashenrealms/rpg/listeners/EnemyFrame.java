package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.valthera.Valthera.Tier;
import com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.Shape;
import com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.Move;
import static com.ashenrealms.rpg.world.valthera.FallenGuardian.*;
import static com.ashenrealms.rpg.listeners.SpellFrame.Hue.*;
import com.ashenrealms.rpg.listeners.SpellFrame.*;
import java.util.*;
import static java.lang.Math.*;

/** Release accents. Damage and warning boundaries remain owned by the encounter. */
record EnemyFrame(Shape shape,double reach,double width,Tier rank,int floor,boolean pillar,boolean judgment) {
    static EnemyFrame from(Move move,int hit,Tier tier,int floor,boolean pillar) {
        var a=move.area();
        if(tier==Tier.WORLD_GUARDIAN) {
            if(SOLARIS.equals(move.clip())) return hit==0
                ? new EnemyFrame(Shape.ARC,5.5,150,tier,floor,false,false)
                : new EnemyFrame(Shape.STRIP,6,2.5,tier,floor,false,false);
            if(ECLIPSE.equals(move.clip())) return new EnemyFrame(Shape.ARC,5.5,160,tier,floor,false,false);
        }
        double r=colossusQuake(move) && hit==0 ? a.range()*.5 : a.range();
        return new EnemyFrame(a.shape(),r,a.width(),tier,floor,pillar,JUDGMENT.equals(move.clip()));
    }

    private static boolean colossusQuake(Move move) {
        return com.ashenrealms.rpg.world.valthera.Colossus.QUAKE.equals(move.clip());
    }

    static double offset(Move m,int hit) {
        if(m.area().shape()==Shape.FAN) return toRadians((hit-1)*12);
        if(ECLIPSE.equals(m.clip())) return toRadians(hit==0?30:-30);
        return 0;
    }

    Hue tint() {
        return switch(floor) {
            case 2 -> MINT;
            case 3 -> COPPER;
            case 4 -> ROSE;
            case 5 -> VOID;
            case 6 -> EMBER;
            case 7 -> ICE;
            default -> rank==Tier.WORLD_GUARDIAN?GOLD:FIRE;
        };
    }

    private static P polar(double a,double y,double r) {
        return new P(sin(a)*r,y,cos(a)*r);
    }

    List<Stroke> at(double t) {
        var out=new ArrayList<Stroke>();
        int n=switch(rank){case NORMAL->5;case ELITE->7;case MINI_BOSS->10;case WORLD_GUARDIAN->12;};
        double w=(.045+n*.009)*SpellFrame.envelope(t), r=min(reach,12), lift=sin(t*PI);
        Hue hue=tint();
        if(pillar || shape==Shape.CIRCLE || shape==Shape.AURA) {
            double radius=r*(.37+.63*t);
            for(int i=0;i<n;i++) {
                double a=2*PI*i/n+t, b=a+2*PI/n;
                double y=shape==Shape.AURA?.3+1.3*t:.18+.14*lift;
                out.add(new Stroke(polar(a,y,radius),polar(b,y,radius),w,hue));
                if(i%2==0 && n>=7) {
                    double h=y+.22+(pillar?4.3:1.2)*lift;
                    out.add(new Stroke(polar(a,y,radius),polar(a,h,radius*.86),w*.56,LIGHT));
                }
            }
            if(pillar) for(int i=0;i<3;i++) {
                double a=2*PI*i/3;
                out.add(new Stroke(polar(a,.13,.32),polar(a,1+5*lift,.09),w*1.8,i==0?LIGHT:hue));
            }
        } else if(shape==Shape.ARC) {
            for(int i=0;i<n;i++) {
                double a=toRadians(width)*(i/(double)n-.5),b=a+toRadians(width)/n;
                double radius=r*(.44+.48*(1-pow(1-t,3))), y=.65+.3*lift;
                double weight=sin(PI*(i+.5)/n);
                out.add(new Stroke(polar(a,y+.34*sin(a),radius),polar(b,y+.34*sin(b),radius),w*(.36+weight),hue));
                if(n>=7) out.add(new Stroke(polar(a,y+.34*sin(a),radius*.91),polar(b,y+.34*sin(b),radius*.91),w*.42,LIGHT));
            }
        } else {
            // Only a muzzle flash for moving projectiles and dashes. Never predict contact.
            boolean fixed=shape==Shape.STRIP;
            double end=fixed?r*(.2+.8*t):min(r,1.65)*(.6+.4*t), y=fixed?.23:1.27;
            double half=min(width*.42,fixed?1.6:.32);
            for(int i=-1;i<=1;i++) {
                out.add(new Stroke(new P(i*half,y,.05),new P(i*half*.52,y+.11,end),w,i==0?LIGHT:hue));
            }
            if(judgment) for(int j=3;j<=9;j+=3)
                out.add(new Stroke(new P(-4.5*lift,.21,j),new P(4.5*lift+.01,.21,j),w,GOLD));
        }
        return out;
    }
}
