package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.TowerPortal.Arch;
import com.ashenrealms.rpg.world.valthera.ValtheraJournal;
import java.nio.file.*;
import java.util.*;
import static com.ashenrealms.rpg.database.ClimbFixture.check;

/** Loads only disposable copies of the closed synthetic journeys, never a Paper database. */
public final class GateLedgerProbe {
    private static String coords(Arch a){return a.world()+" "+a.x()+" "+a.y()+" "+a.z();}
    public static void main(String[] args)throws Exception{
        var fixture=new ClimbFixture();
        var db=fixture.db;
        var point=fixture.rules.waystone();
        var first=new Arch(TowerPortal.FLOORS.getFirst(),point.x(),point.y(),point.z());
        for(var r:TowerPortal.Route.values()){
            var gate=r.origin;
            var pad=r.destination(first);
            check(r.enabled(true,true,true,true,true,true,true),"inactive route");
            check(TowerPortal.route(pad.world(),pad.x(),pad.y(),pad.z())==null,"landing loop");
            for(int x=-2;x<=2;x++)for(int z=-2;z<=2;z++)for(int y=-1;y<=1;y++){
                var hit=TowerPortal.route(gate.world(),gate.x()+x,gate.y()+y,gate.z()+z);
                boolean inside=Math.abs(x)<=1&&Math.abs(z)<=1&&y==0;
                check(hit==(inside?r:null),"arch boundary");
            }
            System.out.println("arch "+r.name()+" "+coords(gate)+" "+coords(pad));
        }
        for(int i=1;i<args.length;i++){
            var copy=Path.of(args[0],args[i]);
            db.dir=copy;
            db.open();
            try{
                fixture.bind();
                var owners=db.db.executeSync(c->{
                    var roster=new ArrayList<UUID>();
                    try(var s=c.createStatement();var rows=s.executeQuery("SELECT uuid FROM players ORDER BY uuid")){
                        while(rows.next())roster.add(UUID.fromString(rows.getString(1)));
                    }
                    return roster;
                });
                for(var owner:owners){
                    var session=db.manager.sessions().beginSession(owner);
                    var row=db.manager.loadPlayer(owner,"QA",session.sessionEpoch()).join().orElseThrow();
                    long gen=row.generation();
                    check(gen==1&&db.manager.mayEnterDawnwatch(owner,gen,session.sessionEpoch()).join(),"training");
                    ValtheraJournal j=fixture.journal;
                    var directory=j.directory(owner,gen,fixture.forest,fixture.route).join();
                    StringBuilder gates=new StringBuilder();
                    for(int n=1;n<=8;n++){
                        boolean allowed=switch(n){
                            case 1->true;
                            case 2->j.hasFloorTwoAccess(owner,gen).join();
                            case 3->j.hasFloorThreeAccess(owner,gen,fixture.forest).join();
                            case 4->j.hasFloorFourAccess(owner,gen,fixture.forest,fixture.mine).join();
                            case 8->j.finale(owner,gen,fixture.route).join();
                            default->j.admitted(owner,gen,fixture.route,n).join();
                        };
                        check(directory.proved(n)==allowed,"directory disagrees with journal");
                        gates.append(allowed?'1':'0');
                    }
                    db.manager.unloadPlayer(owner,session.sessionEpoch()).join();
                    check(!db.manager.mayEnterDawnwatch(owner,gen,session.sessionEpoch()).join(),"retired session");
                    System.out.println("rights "+args[i]+" "+owner+" "+directory.exits()+" "+gates);
                }
            }finally{db.close();}
        }
    }
}
