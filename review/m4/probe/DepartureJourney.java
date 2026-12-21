package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.gui.FusionBudget;
import java.nio.file.*;
import java.util.*;
import static com.ashenrealms.rpg.database.ClimbFixture.check;

/** Load gear by stored slot on a disposable offline copy. No physical inventory. */
public final class DepartureJourney {
    public static void main(String[] args)throws Exception{
        var root=Path.of(args[0]);
        for(var line:Files.readAllLines(root.resolve("owners.txt"))){
            var pair=line.split(" ");
            var id=UUID.fromString(pair[1]);
            var h=new ArsenalCosts(root.resolve(pair[0]),id);
            var s=h.s;
            try{
                s.db.open();s.bind();h.register(false);
                var gear=h.names.values().stream().map(h.a.items()::get).toList();
                check(gear.size()==7,"equipment");
                for(int floor=1;floor<=7;floor++){
                    var view=s.journal.inspect(id,1,floor,s.forest,s.route,s.upgrades,s.registry).join();
                    check(view.passageOpen() && view.forgeBudget()==null && view.award()==null,"passage");
                    var budget=view.departureBudget();
                    check((floor==7)==(budget==null),"quote");
                    var lines=FusionBudget.departure(floor,id,1,gear,budget);
                    System.out.println("notice "+pair[0]+" "+floor+" "+String.join(" | ",lines));
                }
            }finally{s.db.close();}
        }
    }
}
