package com.ashenrealms.rpg.gui;
import com.ashenrealms.rpg.gui.HuntDirectory;
import com.ashenrealms.rpg.items.ItemConfigLoader;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import java.nio.file.*;
import java.util.*;

public final class MiniStoneSurvey{
    public static void main(String[] args)throws Exception{
        Path dir=Path.of(args[0]);
        for(int f=1;f<=7;f++){
            String w=TowerPortal.FLOORS.get(f-1);
            Files.writeString(dir.resolve(f==1?"valthera-layout.yml":w+"-hunts.yml"),"world: "+w+"\nterrain: v4\n");
        }
        var loader=MiniStoneSurvey.class.getClassLoader();
        var items=ItemConfigLoader.loadFromStreams(loader.getResourceAsStream("config/items.yml"),loader.getResourceAsStream("config/runes.yml"));
        var rules=Valthera.load(dir.resolve("valthera-layout.yml"));
        var book=TowerBestiary.load();
        int total=0,wrong=0;
        for(int f=1;f<=7;f++){
            var w=TowerPortal.FLOORS.get(f-1);
            UpperHunts u=switch(f){case 1->null;case 2->new Sylvaris(dir);case 3->new Khazrund(book,dir);default->new Frontier(book,f,dir);};
            var a=u==null?rules.atlas():u.atlas();
            var q=u==null?rules.quests():u.quests();
            var menu=new HuntDirectory(w,a,id->book.require(w,id).mob(),q,rules,u);
            var src=new FieldSources(rules,u,id->book.require(w,id).mob());
            if(!menu.miniStoneHint(a.guardian(),50).isEmpty())throw new AssertionError();
            for(var area:a.territories()){
                for(int lv=1;lv<=50;lv++){
                    String label=menu.miniStoneHint(area.mob(),lv);
                    if(!label.startsWith("Đá T"+Math.min(6,f)+" · ")||!label.endsWith("% khi hạ solo · chưa tính sự kiện"))
                        throw new AssertionError(area.mob()+" "+label);
                    double shown=Double.parseDouble(label.split(" · ")[1].split("%")[0].replace(',','.'));
                    if(Math.abs(shown-src.miniStonePercent(area.mob(),lv).orElseThrow())>.000501)throw new AssertionError();
                    if(lv==50)System.out.println(w+"\t"+area.mob()+"\t"+label);
                    total++;
                }
            }
        }
        if(total!=1400)throw new AssertionError();
    }
}
