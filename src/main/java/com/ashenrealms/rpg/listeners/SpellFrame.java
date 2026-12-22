package com.ashenrealms.rpg.listeners;

import java.util.ArrayList;
import java.util.List;
import static java.lang.Math.*;
import static com.ashenrealms.rpg.listeners.SpellFrame.Hue.*;

/** Cast-local coordinates in blocks. Visual intent only, never a damage volume. */
final class SpellFrame {
    enum Hue { LIGHT, GOLD, FIRE, ICE, MINT, VOID, ROSE, COPPER, EMBER }
    record P(double x, double y, double z) {}
    record Stroke(P a, P b, double width, Hue hue) {}
    private final List<Stroke> lines = new ArrayList<>();
    private final double t, fade, flash;

    private SpellFrame(double progress) {
        t = progress;
        fade = envelope(t);
        flash = .26 + .74 * exp(-42 * pow(t-.37,2));
    }

    // A short ignition, then dissipate before the server removes the display.
    static double envelope(double t) {
        double ignition=1-pow(1-min(1,t/.32),3);
        double decay=max(0,(t-.38)/.62);
        return (.39+.61*ignition)*(1-.94*decay*decay);
    }

    static List<Stroke> of(String id, double progress) {
        var f = new SpellFrame(progress);
        f.paint(id);
        return f.lines;
    }

    private void line(P a, P b, double width, Hue hue) {
        lines.add(new Stroke(a,b,width*fade*(hue==LIGHT?flash:1),hue));
    }

    private void paint(String id) {
        switch (id) {
            case "basic_vanguard" -> slash(false);
            case "heavy_strike" -> slash(true);
            case "counter_stance" -> {
                seal(1.05,1.36,.77,4,t*1.5,GOLD);
                seal(1.05,1.36,.55,4,-t*1.5,LIGHT);
            }
            case "shield_bash" -> seal(1,1+1.4*t,.54+.28*t,8,0,GOLD);
            case "iron_wall" -> {
                for (int i=-2;i<=2;i++) {
                    double x=i*.49, y=1.95-.2*abs(i), z=1.6-.12*i*i;
                    line(new P(x,.12,z),new P(x,y*(.25+.75*t),z),.084,ICE);
                    double crest=y*(.25+.75*t);
                    line(new P(x-.19,crest,z),new P(x+.19,crest,z),.047,LIGHT);
                }
            }
            case "unbreakable" -> pillars(0,1.23,GOLD);
            case "basic_arcanist" -> bolt(.1,VOID);
            case "arcane_bolt" -> {
                seal(1.18,1.24,.44,6,2*t,VOID);
                bolt(0,ICE);
            }
            case "arcane_shield" -> {
                seal(1.13,1.68,.93,8,1.1*t,VOID);
                seal(1.13,1.68,.62,6,-1.5*t,ICE);
            }
            case "flame_burst" -> pillars(2.18,1.04,FIRE);
            case "meteor_fall" -> {
                double y=3.9-3.55*t;
                for (int i=-2;i<=2;i++) {
                    double x=i*.16;
                    line(new P(x,y+.14*abs(i),2.8),new P(x+.48,y+2-.36*abs(i),3.5),
                        .19,i==0?LIGHT:abs(i)==1?GOLD:FIRE);
                }
                ring(2.8,.35+1.27*t,8,FIRE);
            }
            case "frost_nova" -> {
                ring(0,.64+1.62*t,8,ICE);
                for (int i=0;i<8;i++) {
                    double a=i*PI/4+t, r=.64+1.62*t;
                    line(ground(a,r,0),new P((r+.26)*cos(a),.21+t*(i%2==0?.9:.49),(r+.26)*sin(a)),.091,LIGHT);
                }
            }
            case "basic_ranger" -> bolt(0,MINT);
            case "precise_shot" -> {
                seal(1.21,1.65,.65-.51*t,4,PI/4,GOLD);
                bolt(0,GOLD);
            }
            case "rapid_volley" -> { for(int i=-1;i<=1;i++) bolt(i*.32,MINT); }
            case "hunter_trap" -> {
                ring(1.82,.91-.22*t,6,GOLD);
                ring(1.82,.37+.22*t,6,MINT);
            }
            case "shadow_step" -> {
                for(int i=0;i<6;i++) {
                    double x=(i%2==0?-1:1)*(.73+.14*(i/2)), y=.32+.43*(i/2);
                    line(new P(x,y,1.55-2.8*t),new P(x,y+.21,2.69-2.8*t),.06,i<2?ROSE:VOID);
                }
            }
            case "rain_of_arrows" -> {
                for(int i=0;i<7;i++) {
                    double x=(i-3)*.48,y=.18+3.5*(1-t)+.22*(i%3),z=1.9+(i*3%5)*.32;
                    P tip=new P(x,y,z);
                    line(tip,new P(x+.26,y+1.46,z+.38),.047,MINT);
                    line(tip,new P(x+.05,y+.29,z+.076),.095,LIGHT);
                }
            }
            case "basic_warden" -> bolt(-.08,GOLD);
            case "healing_light" -> star(1+.66*t,1.67,.69,MINT);
            case "sacred_shield" -> {
                seal(1,1.49,.81,6,PI/2,GOLD);
                star(1,1.49,.45,LIGHT);
            }
            case "purifying_wave" -> {
                for(int i=0;i<10;i++) {
                    double x=(i-5)*.38;
                    line(wave(x),wave(x+.38),.096,i%2==0?MINT:ICE);
                }
            }
            case "guardian_bond" -> {
                for(int i=0;i<14;i++) line(bond(i),bond(i+1),.058,i<7?GOLD:MINT);
            }
            case "divine_sanctuary" -> {
                ring(0,1.3+.56*t,8,MINT);
                seal(2.5,2.22,.87,6,-t,ICE);
                star(2.5,2.22,.57,GOLD);
            }
            default -> { /* Racial skills keep their own particle signatures. */ }
        }
    }

    private P wave(double x) { return new P(x,.59+.29*sin(3*x-5*t),1.2+2*t-.17*x*x); }
    private P bond(int i) {
        double a=PI*i/7+t;
        return new P(1.1*sin(a),.98+.38*sin(2*a),1.54+.23*cos(a));
    }

    private void bolt(double angle,Hue hue) {
        double z=1.36+2.24*(1-pow(1-t,1.6));
        P tip = new P(angle*z,1.24,z);
        line(new P(angle*(z-1),1.15,z-1),tip,.055,hue);
        line(new P(angle*(z-.35),1.21,z-.35),tip,.081,LIGHT);
        for(int sign:new int[]{-1,1})
            line(new P(angle*(z-.28)+sign*.115,1.21,z-.28),tip,.043,hue);
    }

    private void star(double y,double z,double size,Hue hue) {
        double r=size*(.6+.4*sin(PI*t));
        for(int i=0;i<4;i++) {
            double a=i*PI/2;
            line(new P(0,y,z),new P(r*cos(a),y+r*sin(a),z),.067,hue);
        }
        seal(y,z,.34*r,4,0,LIGHT);
    }

    private P rim(double a,double y,double z,double r) {
        return new P(r*cos(a),y+r*sin(a),z);
    }
    private void seal(double y,double z,double r,int n,double spin,Hue hue) {
        for(int i=0;i<n;i++) line(rim(spin+i*2*PI/n,y,z,r),rim(spin+(i+1)*2*PI/n,y,z,r),.047,hue);
    }

    private P ground(double a,double r,double z) {
        return new P(r*cos(a),.115,z+r*sin(a));
    }
    private void ring(double z,double r,int n,Hue hue) {
        for(int i=0;i<n;i++) line(ground(t+i*2*PI/n,r,z),ground(t+(i+1)*2*PI/n,r,z),.052,hue);
    }

    private void pillars(double z,double r,Hue hue) {
        for(int i=0;i<5;i++) {
            double a=i*2*PI/5+.23, x=r*cos(a), f=z+r*sin(a);
            double phase=max(0,t-.047*(i*3%5));
            double h=(.26+.74*(1-pow(1-min(1,phase*1.9),3)))*(2.36+.55*cos(3*a));
            P base=new P(x,.12,f);
            line(base,new P(x+.19*cos(a),h,f+.19*sin(a)),.154,hue);
            line(new P(x-.085,.14,f-.085),new P(x-.085,h*.78,f-.085),.084,hue==GOLD?LIGHT:GOLD);
            line(new P(x+.12,.18,f),new P(x+.24,h*.53,f),.058,LIGHT);
            double tip=h+.17+phase*(.38+.14*(i%3));
            line(new P(x+.21*cos(a),tip,f+.21*sin(a)),
                 new P(x+.25*cos(a),tip+.09+.16*phase,f+.25*sin(a)),.068,hue==GOLD?LIGHT:GOLD);
        }
    }

    private P edge(double u,boolean heavy,double offset) {
        double head=.13+.87*(1-pow(1-min(1,t/.68),3));
        double tail=.86*pow(max(0,(t-.3)/.7),1.6);
        double a=(tail+(head-tail)*u-.5)*2.66, r=(heavy?1.69:1.46)+offset;
        if(heavy) return new P(.52*sin(a),1.41-1.29*sin(a),.67+r*cos(a));
        return new P(r*sin(a),.92+.44*sin(a),.45+r*cos(a));
    }

    private void slash(boolean heavy) {
        for(int i=0;i<9;i++) {
            double u=i/9., v=(i+1)/9., w=sin(PI*(u+v)/2);
            double weight=w*(.55+.8*v);
            line(edge(u,heavy,0),edge(v,heavy,0),.024+.14*weight,heavy?FIRE:GOLD);
            line(edge(u,heavy,.08*sin(PI*u)),edge(v,heavy,.08*sin(PI*v)),.014+.074*weight,LIGHT);
        }
        for(int j=0;j<4;j++) {
            double u=.3+.17*j, offset=.18+t*(.2+.1*j);
            line(edge(u,heavy,offset),edge(u+.064+.045*(j%2),heavy,offset+.045),.033,heavy?GOLD:FIRE);
        }
    }
}
