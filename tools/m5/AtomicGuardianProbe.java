package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.*;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.CompletionException;
import static com.ashenrealms.rpg.database.ClimbFixture.check;
import static com.ashenrealms.rpg.world.valthera.EternalCouncil.Ending.MORTAL_FREEDOM;

/** QA71 on a disposable copy of the synthetic two-player finale. */
public final class AtomicGuardianProbe {
    public static void main(String[] args) throws Exception {
        var c=new ClimbFixture();
        c.db.dir=Path.of(args[0],"after");
        boolean fault=args[1].equals("abort");
        c.db.open();
        try{
            c.bind();
            var season=new CouncilSeason(c.db.db,new EternalCouncil.Cycle("qa64_finale",2),Set.of(MORTAL_FREEDOM));
            check(season.refresh().join()==MORTAL_FREEDOM,"season");
            var world=UUID.randomUUID();
            var members=c.db.db.executeSync(conn->{
                var team=new ArrayList<Member>();
                try(var s=conn.createStatement();var rows=s.executeQuery("SELECT uuid FROM players ORDER BY uuid")){
                    while(rows.next()){
                        var key=new SessionKey(UUID.fromString(rows.getString(1)),fault?101:102);
                        team.add(new Member(new Life(key,1,world),1,50));
                    }
                }
                return team;
            });
            var entries=members.stream().map(m->new Entry(m,c.rules.arenaCenter())).toList();
            var trial=EndlessTower.prepare(c.rules,c.journal,entries,null,c.forest,c.route,season).join();
            check(trial.stage().number()==1,"start");
            var encounter=UUID.randomUUID();
            int hp=trial.hp(c.rules);
            trial.begin(encounter,members,Math.ceilDiv(hp,100));
            var a=members.getFirst();
            check(trial.damage(encounter,a,hp/2)&&trial.damage(encounter,members.getLast(),hp-hp/2-1),"damage");
            var boss=c.rules.registry().get(GuardianTrial.ID);
            var kill=new ValtheraLoot.Kill(encounter,a.owner(),1,boss.id(),boss.maxLevel(),50);
            var wins=trial.finish(kill,a.life(),members,1);
            check(wins.size()==2,"qualified");
            if(fault){
                c.db.db.executeSync(conn->{
                    try(var stmt=conn.createStatement()){
                        stmt.execute("""
                            CREATE TEMP TRIGGER fail_second BEFORE INSERT ON main.item_tx_ledger
                            WHEN NEW.action='ENDLESS_V1/qa64_finale' AND
                            (SELECT count(*) FROM item_tx_ledger WHERE action=NEW.action)=1
                            BEGIN SELECT RAISE(ABORT,'qa71_second_clear'); END
                            """);
                    }
                    return null;
                });
                try{
                    c.loot.guardianTeam(wins).join();
                    throw new AssertionError("expected rollback");
                }catch(CompletionException e){
                    Throwable cause=e;
                    while(cause.getCause()!=null)cause=cause.getCause();
                    if(!(cause instanceof java.sql.SQLException) || !cause.getMessage().contains("qa71_second_clear"))throw e;
                }
                check(!c.db.db.requiresReconciliation(),"ambiguous");
            }else{
                var results=c.loot.guardianTeam(wins).join();
                var replay=c.loot.guardianTeam(wins.reversed()).join();
                for(var m:members){
                    var paid=results.get(m.owner());
                    var repeat=replay.get(m.owner());
                    check(paid.creditedNow() && !repeat.creditedNow() && paid.receipt().equals(repeat.receipt()),"replay");
                }
            }
            for(var m:members){
                check(c.loot.guardianReceipts(m.owner(),1,encounter).join().size()==(fault?0:1),"receipts");
                check(c.journal.endless(m.owner(),1,c.route,season).join().number()==(fault?1:2),"stage");
            }
            System.out.println(args[1]+" "+encounter);
        }finally{c.db.close();}
    }
}
