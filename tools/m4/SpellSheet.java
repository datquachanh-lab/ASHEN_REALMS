package com.ashenrealms.rpg.listeners;

import java.awt.*;
import java.awt.image.BufferedImage;
import java.awt.geom.Line2D;
import java.io.File;
import javax.imageio.ImageIO;
import com.ashenrealms.rpg.world.valthera.Valthera.Tier;
import com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.Shape;

public class SpellSheet {
    static int[] palette={0xfffce9,0xffca43,0xff6326,0x76caff,0x35e7b1,0x9963ff,0xf875ff,0xcb7850,0xed3832};
    static double x(SpellFrame.P p,double s){return 124+s*(p.x()*.86+p.z()*.5);}
    static double y(SpellFrame.P p,double s){return 152-s*(p.y()*.94+p.z()*.26-p.x()*.15);}
    public static void main(String[] args)throws Exception {
        var img=new BufferedImage(1280,836,BufferedImage.TYPE_INT_RGB);
        var g=img.createGraphics();
        g.setRenderingHint(RenderingHints.KEY_ANTIALIASING,RenderingHints.VALUE_ANTIALIAS_ON);
        g.setColor(new Color(0x0c101b));g.fillRect(0,0,1280,836);
        g.setFont(new Font("SansSerif",1,18));g.setColor(new Color(0xffcd80));
        g.drawString("ASHEN REALMS    /    TOWNWALK 56                                     OFFLINE     •     VFX KEYFRAMES",24,36);
        String[] ids={"heavy_strike","flame_burst","rapid_volley","divine_sanctuary","guardian"};
        String[] names={"Vanguard","Arcanist","Ranger","Warden","Guardian"};
        for(int row=0;row<5;row++) {
            g.setColor(new Color(0xe0e5ef));g.drawString(names[row],20,134+row*154);
            for(int col=0;col<4;col++){
                var a=(Graphics2D)g.create(156+col*280,58+154*row,274,148);
                a.setColor(new Color(0x172337));a.fillRect(0,0,274,148);
                a.setColor(new Color(0x33425a));
                a.drawLine(0,121,274,121);
                double t=row==4?col/3.:col*.2+.2,scale=switch(row){case 4 -> 21;case 1,3 -> 29;case 2 -> 56;default -> 41;};
                a.translate(row==2?-58:-14,row==2?18:-27);
                var frame=row==4?new EnemyFrame(Shape.CIRCLE,3,360,Tier.WORLD_GUARDIAN,1,true,false).at(t):SpellFrame.of(ids[row],t);
                for(int layer=2;layer>=0;layer--)for(var seg:frame) {
                    a.setColor(new Color(palette[seg.hue().ordinal()]|(layer==0?0xff000000:0x1c000000),true));
                    a.setStroke(new BasicStroke((float)Math.max(.55,scale*seg.width()*(1+layer)),BasicStroke.CAP_ROUND,BasicStroke.JOIN_ROUND));
                    a.draw(new Line2D.Double(x(seg.a(),scale),y(seg.a(),scale),x(seg.b(),scale),y(seg.b(),scale)));
                }
                a.dispose();
            }
        }
        g.dispose();
        ImageIO.write(img,"png",new File(args[0]));
    }
}
