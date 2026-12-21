package qa;
import com.ashenrealms.rpg.gui.HuntDirectory;
import com.ashenrealms.rpg.items.ItemConfigLoader;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import java.nio.file.*;
import java.util.*;

public final class ForgeSourceSurvey{
    public static void main(String[] args)throws Exception{
        Path dir=Path.of(args[0]);
        for(int f=1;f<=7;f++){
            String w=TowerPortal.FLOORS.get(f-1);
            Files.writeString(dir.resolve(f==1?"valthera-layout.yml":w+"-hunts.yml"),"world: "+w+"\nterrain: v4\n");
        }
        var loader=ForgeSourceSurvey.class.getClassLoader();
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
            for(int i=1;i<=14;i++){
                String id=String.format(Locale.ROOT,"mat_floor_%02d",i);
                var mat=items.findMaterial(id).orElseThrow();
                if(mat.floor()!=f)continue;
                for(int level=1;level<=50;level++){
                    double x=a.city().x()+.5,z=a.city().z()+.5;
                    var hint=menu.materialHint(id,level,x,z).orElseThrow();
                    var pick=src.pick(id,level,x,z);
                    var s=pick.source();
                    String expected=s.mob().name()+" · Cấp "+s.low()+(s.high()==s.low()?"":"–"+s.high());
                    if(!hint.mob().equals(expected)){
                        if(wrong==0)System.out.println("first mismatch "+hint.mob()+" expected "+expected);
                        wrong++;
                    }
                    if(menu.targets().get(hint.slot()).region()!=a.zones().get(s.index())||
                            menu.route(1,hint.slot(),level,x,z)==null||pick.max()<=0)throw new AssertionError();
                    if(level==a.low(0))System.out.println(String.join("\t",id,mat.displayName(),w,""+level,hint.mob(),hint.chance(),hint.where()));
                    total++;
                }
            }
        }
        System.out.println("total="+total+" wrong="+wrong);
        if(wrong!=0||total!=700)throw new AssertionError();
    }
}
