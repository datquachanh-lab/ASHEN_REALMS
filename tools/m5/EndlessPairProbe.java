package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.*;
import java.nio.file.Path;
import java.util.concurrent.CompletionException;
import java.util.*;
import static com.ashenrealms.rpg.database.ClimbFixture.check;
import static com.ashenrealms.rpg.world.valthera.EternalCouncil.Ending.MORTAL_FREEDOM;

/** Synthetic damage and lives. Real QA64 trial, settlement and SQLite journal on the temporary finale copy. */
public final class EndlessPairProbe {
    // Only called on a second disposable DB copy, after the first member's settlement.
    static void failSecond(ClimbFixture c,Victory win) throws Exception {
        c.db.db.executeSync(conn->{
            try(var stmt=conn.createStatement()){
                stmt.execute("""
                    CREATE TEMP TRIGGER fail_endless BEFORE INSERT ON main.item_tx_ledger
                    WHEN NEW.action='ENDLESS_V1/qa64_finale'
                    BEGIN SELECT RAISE(ABORT,'qa64_second_clear'); END
                    """);
            }
            return null;
        });
        try{
            c.loot.guardian(win).join();
            throw new AssertionError("expected rollback");
        }catch(CompletionException e){
            Throwable cause=e;
            while(cause.getCause()!=null)cause=cause.getCause();
            if(!(cause instanceof java.sql.SQLException) || !cause.getMessage().contains("qa64_second_clear"))throw e;
        }
        check(!c.db.db.requiresReconciliation(),"ambiguous commit");
    }

    public static void main(String[] args) throws Exception {
        var c=new ClimbFixture();
        boolean split=args.length>1 && args[1].equals("split");
        boolean catchUp=args.length==5 && args[1].equals("catch-up");
        c.db.dir=Path.of(args[0],split||catchUp?"split":"after");
        var receipts=new HashSet<UUID>();
        var pendingReplay=new LinkedHashMap<Victory,UUID>();
        int reopened=0;
        for(int n=1;n<=9;n++){
            c.db.open();
            try{
                c.bind();
                var season=new CouncilSeason(c.db.db,new EternalCouncil.Cycle("qa64_finale",2),Set.of(MORTAL_FREEDOM));
                check(season.refresh().join()==MORTAL_FREEDOM,"season");
                for(var prior:pendingReplay.entrySet()){
                    var replay=c.loot.guardian(prior.getKey()).join();
                    check(!replay.creditedNow() && replay.receipt().equals(prior.getValue()),"replay after reopen");
                    reopened++;
                }
                pendingReplay.clear();
                var world=UUID.randomUUID();
                int stage=n;
                var members=c.db.db.executeSync(conn->{
                    var team=new ArrayList<Member>();
                    try(var s=conn.createStatement();var rows=s.executeQuery("SELECT uuid FROM players ORDER BY uuid")){
                        while(rows.next()){
                            var key=new SessionKey(UUID.fromString(rows.getString(1)),(catchUp?200:100)+stage);
                            team.add(new Member(new Life(key,1,world),1,50));
                        }
                    }
                    return team;
                });
                check(members.size()==2,"team");
                int floor=(n-1)%7+1;
                UpperHunts area=switch(floor){case 1->null;case 2->c.forest;case 3->c.mine;default->c.route.floor(floor);};
                var point=area==null?c.rules.arenaCenter():new Valthera.Point(area.arena().x(),area.arena().z());
                var entries=members.stream().map(m->new Entry(m,point)).toList();
                if(catchUp){
                    var original=UUID.fromString(args[2]);
                    var paid=UUID.fromString(args[3]);
                    var unpaid=UUID.fromString(args[4]);
                    for(var m:members){
                        boolean advanced=m.owner().equals(paid);
                        check(c.loot.guardianReceipts(m.owner(),1,original).join().size()==(advanced?1:0),"original receipt");
                        check(c.journal.endless(m.owner(),1,c.route,season).join().number()==(advanced?2:1),"initial stage");
                    }
                    FinaleProbe.refused(EndlessTower.prepare(c.rules,c.journal,entries,area,c.forest,c.route,season),"Mixed stages");
                    var solo=entries.stream().filter(e->e.member().owner().equals(unpaid)).findFirst().orElseThrow();
                    var retry=EndlessTower.prepare(c.rules,c.journal,List.of(solo),area,c.forest,c.route,season).join();
                    var fresh=UUID.randomUUID();
                    int hp=retry.hp(c.rules);
                    retry.begin(fresh,retry.team(),Math.ceilDiv(hp,100));
                    check(retry.damage(fresh,solo.member(),hp-1),"solo damage");
                    var boss=c.rules.registry().get(GuardianTrial.ID);
                    var kill=new ValtheraLoot.Kill(fresh,unpaid,1,boss.id(),boss.maxLevel(),50);
                    var victory=retry.finish(kill,solo.member().life(),retry.team(),1).getFirst();
                    check(c.loot.guardian(victory).join().creditedNow(),"new encounter");
                    check(c.loot.guardianReceipts(unpaid,1,original).join().isEmpty(),"no backfill");
                    check(c.loot.guardianReceipts(paid,1,fresh).join().isEmpty(),"no cross-credit");
                    var forest=new Valthera.Point(c.forest.arena().x(),c.forest.arena().z());
                    var secondWorld=UUID.randomUUID();
                    var team=members.stream().map(m->new Entry(new Member(
                        new Life(m.life().session(),2,secondWorld),m.characterGeneration(),m.level()),forest)).toList();
                    var next=EndlessTower.prepare(c.rules,c.journal,team,c.forest,c.forest,c.route,season).join();
                    check(next.stage().number()==2 && next.team().size()==2,"rejoin");
                    System.out.println("catch-up "+fresh+" team ready for stage 2");
                    return;
                }
                var trial=EndlessTower.prepare(c.rules,c.journal,entries,area,c.forest,c.route,season).join();
                var boss=area==null?c.rules.registry().get(GuardianTrial.ID):area.guardian();
                var step=trial.stage();
                check(step.number()==n && step.lap()==(n<=7?1:2) && step.boss().equals(boss.id()),"stage");
                if(n==9)break;
                var encounter=UUID.randomUUID();
                int hp=trial.hp(c.rules);
                trial.begin(encounter,members,Math.ceilDiv(hp,100));
                var a=members.getFirst();
                check(trial.damage(encounter,a,hp/2)&&trial.damage(encounter,members.getLast(),hp-hp/2-1),"damage");
                var kill=new ValtheraLoot.Kill(encounter,a.owner(),1,boss.id(),boss.maxLevel(),50);
                var wins=trial.finish(kill,a.life(),members,1);
                check(wins.size()==2 && trial.finish(kill,a.life(),members,1).isEmpty(),"repeat finish");
                var first=wins.getFirst().recipient().owner();
                for(var win:wins){
                    if(split && win==wins.getLast()){
                        failSecond(c,win);
                        System.out.println("split "+encounter+" "+first+" "+win.recipient().owner());
                        return;
                    }
                    var result=c.loot.guardian(win).join();
                    pendingReplay.put(win,result.receipt());
                    var repeat=c.loot.guardian(win).join();
                    check(result.creditedNow() && receipts.add(result.receipt()) && !repeat.creditedNow()
                        && result.receipt().equals(repeat.receipt()),"reward replay");
                    if(win==wins.getFirst()){
                        for(var m:members){
                            long next=c.journal.endless(m.owner(),1,c.route,season).join().number();
                            check(next==(first.equals(m.owner())?n+1:n),"independent progress");
                        }
                        FinaleProbe.refused(EndlessTower.prepare(c.rules,c.journal,entries,area,c.forest,c.route,season),"Mixed stages");
                    }
                }
                System.out.println("clear "+n+" "+boss.id()+" hp "+hp+" receipts "+receipts.size());
            }finally{c.db.close();}
        }
        check(receipts.size()==16 && reopened==16 && pendingReplay.isEmpty(),"receipts");
        System.out.println("stage 9 ready, 16 replays after reopen matched");
    }
}
