package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.gui.SkillArt;
import com.ashenrealms.rpg.world.valthera.Valthera.Tier;
import com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.Shape;
import java.nio.file.*;
import java.util.StringJoiner;

/** Generate the review page from the tested frame geometry. No server required. */
public class SpellPreview {
    static String point(SpellFrame.P p) {
        return Math.round(p.x()*1000)+","+Math.round(p.y()*1000)+","+Math.round(p.z()*1000);
    }
    public static void main(String[] args) throws Exception {
        StringJoiner data=new StringJoiner(",\n");
        for(String id:SpellFrameTest.IDS) {
            var frames=new StringJoiner(",");
            int ticks=id.startsWith("basic_")?4:10;
            for(int i=0;i<=ticks;i+=2) {
                var lines=new StringJoiner(",");
                for(var s:SpellFrame.of(id,i/(double)ticks))
                    lines.add("["+point(s.a())+","+point(s.b())+","+Math.round(s.width()*1000)+","+s.hue().ordinal()+"]");
                frames.add("["+lines+"]");
            }
            data.add("['"+SkillArt.of(id).title()+"',["+frames+"]]");
        }
        var samples=java.util.List.of(
            new EnemyFrame(Shape.ARC,2.8,120,Tier.NORMAL,1,false,false),
            new EnemyFrame(Shape.AURA,4,360,Tier.ELITE,2,false,false),
            new EnemyFrame(Shape.CIRCLE,3.5,360,Tier.MINI_BOSS,3,false,false),
            new EnemyFrame(Shape.ARC,5.5,150,Tier.WORLD_GUARDIAN,1,false,false),
            new EnemyFrame(Shape.CIRCLE,3,360,Tier.WORLD_GUARDIAN,1,true,false),
            new EnemyFrame(Shape.CIRCLE,4,360,Tier.WORLD_GUARDIAN,5,true,false));
        String[] names={"Quái thường · Chém","Tinh anh · Hào quang","Mini boss · Chấn động",
                        "Guardian · Solaris","Guardian · Trụ sáng","Tầng 5 · Mẫu trụ tối"};
        for(int j=0;j<samples.size();j++) {
            var frames=new StringJoiner(",");
            for(int i=0;i<=3;i++) {
                var lines=new StringJoiner(",");
                for(var s:samples.get(j).at(i/3.))
                    lines.add("["+point(s.a())+","+point(s.b())+","+Math.round(s.width()*1000)+","+s.hue().ordinal()+"]");
                frames.add("["+lines+"]");
            }
            data.add("['"+names[j]+"',["+frames+"]]");
        }
        Files.writeString(Path.of(args[0]),Files.readString(Path.of(args[1])).replace("/*frames*/",data.toString()));
    }
}
