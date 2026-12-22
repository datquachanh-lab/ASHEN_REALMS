package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.CharacterGender;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.world.valthera.*;
import java.nio.file.*;
import java.util.*;

public final class OnboardingProbe {
    static void check(boolean value,String step){if(!value)throw new AssertionError(step);}
    public static void main(String[] args)throws Exception{
        var f=new GenerationIdentityTest();
        f.dir=Path.of(args[0]);
        f.open();
        var rules=Valthera.load();
        record Profile(Race race,CharacterGender gender,PlayerClass role){}
        var profiles=new LinkedHashMap<UUID,Profile>();
        try{
            for(var race:Race.values())for(var gender:CharacterGender.values())for(var role:PlayerClass.values()){
                var id=UUID.randomUUID();
                var m=f.manager;
                var epoch=m.sessions().beginSession(id).sessionEpoch();
                check(m.loadPlayer(id,"NewHero",epoch).join().isEmpty(),"fresh");
                check(m.selectRace(id,"NewHero",race).join().isSuccess(),"race");
                check(m.selectGender(id,1,epoch,gender).join(),"gender");
                check(!m.selectClass(id,role).join().isSuccess(),"early class");
                check(m.mayEnterTraining(id,1,epoch).join(),"training access");
                check(!m.mayEnterDawnwatch(id,1,epoch).join(),"early city");
                var done=m.completeValtheraTraining(id,1,epoch,false).join();
                check(done.completed()&&!done.awarded(),"training");
                check(!m.completeValtheraTraining(id,1,epoch).join(),"duplicate");
                m.unloadPlayer(id,epoch).join();
                profiles.put(id,new Profile(race,gender,role));
            }
            check(profiles.size()==56,"roster");
            f.restart();
            var journal=new ValtheraJournal(f.db,rules,f.manager::syncCachedGold);
            for(var id:profiles.keySet()){
                var m=f.manager;
                var epoch=m.sessions().beginSession(id).sessionEpoch();
                var data=m.loadPlayer(id,"NewHero",epoch).join().orElseThrow();
                check(data.isTutorialCompleted()&&!data.hasPlayerClass()&&data.getGold()==0,"after training");
                check(!m.mayEnterDawnwatch(id,1,epoch).join(),"missing class");
                check(m.selectClass(id,profiles.get(id).role()).join().isSuccess(),"class");
                check(m.mayEnterDawnwatch(id,1,epoch).join(),"city");
                check(!m.mayEnterTraining(id,1,epoch).join(),"training replay");
                var first=journal.visit(id,1,"npc_world_01_quest").join();
                check(first.award().gold()==150&&first.completed()==1,"first award");
                check(m.getCached(id).orElseThrow().getGold()==150,"cache");
                m.unloadPlayer(id,epoch).join();
            }
            f.restart();
            journal=new ValtheraJournal(f.db,rules,f.manager::syncCachedGold);
            for(var id:profiles.keySet()){
                var m=f.manager;
                var epoch=m.sessions().beginSession(id).sessionEpoch();
                var data=m.loadPlayer(id,"NewHero",epoch).join().orElseThrow();
                var p=new Profile(data.getRace(),data.gender(),data.getPlayerClass());
                check(p.equals(profiles.get(id))&&data.generation()==1&&data.getGold()==150,"identity");
                check(m.mayEnterDawnwatch(id,1,epoch).join(),"rejoin");
                check(journal.visit(id,1,"npc_world_01_quest").join().award()==null,"replay");
                var status=journal.directory(id,1,null,null).join();
                check(status.proved(1)&&!status.proved(2)&&status.steps()==1,"directory");
                m.unloadPlayer(id,epoch).join();
                System.out.println("hero "+p.race()+" "+p.gender()+" "+p.role());
            }
        }finally{f.close();}
    }
}
