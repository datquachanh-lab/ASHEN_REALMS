package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.HuntingAtlas.Site;
import java.util.List;

/** NMinimap 1.0.9, north-up 128x128 canvas. Its shader rotates terrain and route together. */
public record MapRoute(int x,int z,List<Site> points,boolean endsAtGoal) {
    static final byte OUTLINE=119, PURPLE=98, LIGHT=70, GOLD=122, WHITE=34;
    public MapRoute {points=List.copyOf(points);}

    public byte[] paint(byte[] terrain,int zoom,int size){
        if(terrain==null || terrain.length!=16384 || size<32 || size>127 || points.isEmpty())return terrain;
        int scale=switch(zoom){case 2,4,8->zoom;default->1;};
        int center=(size+1)/2, limit=center-7;
        byte[] out=terrain.clone();
        // Separate outline, body and highlight passes keep the dark edge outside the whole polyline, even on tight corners.
        for(int pass=0;pass<3;pass++){
            int a=0,b=0;
            for(Site point:points){
                int u=(int)Math.round(((double)point.x()-x)/scale);
                int v=(int)Math.round(((double)point.z()-z)/scale);
                double length=Math.hypot(u-a,v-b);
                if(length==0)continue;
                int steps=(int)Math.ceil(length);
                double dx=(double)(u-a)/length,dz=(double)(v-b)/length;
                for(int i=0;i<=steps;i++){
                    int px=(int)Math.round(a+dx*Math.min(i,length)),pz=(int)Math.round(b+dz*Math.min(i,length));
                    if(px*px+pz*pz>=limit*limit){
                        if(pass==2)arrow(out,center,px,pz,dx,dz);
                        break;
                    }
                    if(pass<2)dot(out,center,px,pz,pass==0?2:1,pass==0?OUTLINE:PURPLE);
                    if(pass==2)pixel(out,center,px,pz,LIGHT);
                }
                a=u;b=v;
                if(Math.hypot(a,b)>=limit)break;
            }
            if(pass==2 && endsAtGoal && Math.hypot(a,b)<limit){
                for(int i=-4;i<=4;i++)for(int j=-4;j<=4;j++){
                    int r=Math.abs(i)+Math.abs(j);
                    if(r<=4)pixel(out,center,a+i,b+j,r==4?OUTLINE:r<=1?WHITE:GOLD);
                }
            }
        }
        return out;
    }
    private static void arrow(byte[] out,int c,int x,int z,double dx,double dz){
        for(int layer=0;layer<2;layer++)for(int i=0;i<=5;i++)for(int side:new int[]{-1,1}){
            int a=(int)Math.round(x-i*dx+side*i*.7*dz),b=(int)Math.round(z-i*dz-side*i*.7*dx);
            dot(out,c,a,b,2-layer,layer==0?OUTLINE:WHITE);
        }
    }
    private static void dot(byte[] out,int c,int x,int z,int radius,byte color){
        for(int i=-radius;i<=radius;i++)for(int j=-radius;j<=radius;j++)
            if(i*i+j*j<=radius*radius+1)pixel(out,c,x+i,z+j,color);
    }
    private static void pixel(byte[] out,int c,int x,int z,byte color){
        int r=x*x+z*z;
        if(r>=9 && r<(c-1)*(c-1))out[(c+z)*128+c+x]=color;
    }
}
