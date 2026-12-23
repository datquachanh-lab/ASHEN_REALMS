package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.Area;
import org.bukkit.Location;
import org.bukkit.util.Vector;
import java.util.ArrayList;
import java.util.List;
import static java.lang.Math.*;

/** Frozen local-space points, shared by simultaneous pillars and every pulse of a single windup. */
record WardenWarning(double forward, double side, boolean edge) {
    private static final double STEP=.9, INSET=.001;

    Location at(Location site, Vector aim) {
        return site.clone().add(aim.getX()*forward-aim.getZ()*side, .15,
                                aim.getZ()*forward+aim.getX()*side);
    }

    static List<WardenWarning> trace(Area area) {
        var dots=new ArrayList<WardenWarning>();
        double r=area.range()-INSET;
        switch(area.shape()) {
            case ARC -> {
                double half=toRadians(area.width()/2);
                int steps=steps(r);
                for(int i=0;i<steps;i++) {
                    double d=r*i/steps;
                    dots.add(new WardenWarning(d*cos(half),d*sin(half),true));
                    if(i>0)dots.add(new WardenWarning(d*cos(half),-d*sin(half),true));
                }
                curve(dots,r,half,true,false);
                for(double d=r-2.5;d>1;d-=2.5)curve(dots,d,half,false,false);
            }
            case CIRCLE, AURA -> {
                curve(dots,r,PI,true,true);
                for(double d=r-2.5;d>1;d-=2.5)curve(dots,d,PI,false,true);
                dots.add(new WardenWarning(0,0,false));
            }
            case FAN -> {
                for(int i=0;i<area.hits();i++)lane(dots,r,area.width(),toRadians((i-1)*12));
            }
            case STRIP, LINE, BOLT -> lane(dots,r,area.width(),0);
        }
        return List.copyOf(dots);
    }

    private static int steps(double length) {return max(1,(int)ceil(length/STEP));}

    private static void curve(List<WardenWarning> dots,double r,double half,boolean edge,boolean closed) {
        int n=edge?steps(2*half*r):max(1,(int)ceil(2*half*r/2.5));
        for(int i=0;i<n;i++) {
            double a=half*(2*(i+(edge?0:.5))/n-1);
            dots.add(new WardenWarning(r*cos(a),r*sin(a),edge));
        }
        if(edge && !closed)dots.add(new WardenWarning(r*cos(half),r*sin(half),true));
    }

    private static void lane(List<WardenWarning> dots,double r,double width,double angle) {
        double c=cos(angle),s=sin(angle),w=width/2-INSET;
        int n=steps(r),m=steps(2*w);
        for(int i=0;i<=n;i++) {
            double f=INSET+(r-INSET)*i/n;
            dots.add(new WardenWarning(c*f-s*w,s*f+c*w,true));
            dots.add(new WardenWarning(c*f+s*w,s*f-c*w,true));
            if(i==0 || i==n) {
                for(int j=1;j<m;j++) {
                    double side=w*(2.*j/m-1);
                    dots.add(new WardenWarning(c*f-s*side,s*f+c*side,true));
                }
            } else if(i%3==0)dots.add(new WardenWarning(c*f,s*f,false));
        }
    }
}
