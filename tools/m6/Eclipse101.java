package com.ashenrealms.rpg.listeners;

import static com.ashenrealms.rpg.world.valthera.FallenGuardian.*;
import java.util.Locale;

/** Offline diagram of windup particles before arena/chunk filtering, no client or fight. */
public class Eclipse101 {
    static void dot(double f,double s,String color) {
        System.out.printf(Locale.ROOT,"<circle cx='%.3f' cy='%.3f' r='2.4' fill='%s'/>%n",180+s*25,280-f*25,color);
    }
    public static void main(String[] args) {
        var move=profile().moves().stream().filter(m->ECLIPSE.equals(m.clip())).findFirst().orElseThrow();
        System.out.println("""
            <svg xmlns="http://www.w3.org/2000/svg" width="1080" height="420" viewBox="0 0 1080 420">
            <rect width="1080" height="420" rx="12" fill="#101825"/>
            <g font-family="Arial,sans-serif" font-size="18" fill="#f8e6c2" text-anchor="middle">
            """);
        int panel=0;
        for(double d:new double[]{2,5,6.5}) {
            System.out.printf("<g transform='translate(%d 0)'><text x='180' y='42'>%s khối</text>%n",
                    360*panel++,Double.toString(d).replace(".0","").replace('.',','));
            System.out.println("<path d='M17.5 280 A162.5 162.5 0 0 1 342.5 280' stroke='#68819c' stroke-dasharray='5 5' fill='none'/>");
            for(double f=-3;f<=6.5;f+=.75)for(double s=-6.5;s<=6.5;s+=.75)
                if(EclipseWarning.sweep(move,f,s))dot(f,s,"#ff856c");
            EclipseWarning.outline(d,(f,s)->dot(f,s,"#75efdc"));
            System.out.println("<path d='M180 272l7 14h-14Z' fill='white'/></g>");
        }
        System.out.println("""
            <text x="180" y="390" fill="#ff856c">Hai nhát quét</text>
            <text x="540" y="390" fill="#75efdc">Vùng tiếp đất dự kiến</text>
            <text x="900" y="390" fill="#96abc5">Nét đứt · Tầm 6,5 khối</text>
            </g></svg>""");
    }
}
