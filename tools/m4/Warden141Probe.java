package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.classes.PlayerClass;
import java.nio.file.*;
import java.util.*;

/** Isolated SQLite only. Run against test-classes with a new, empty path. */
public final class Warden141Probe {
    private static void check(boolean ok,String what){if(!ok)throw new AssertionError(what);}
    public static void main(String[] args)throws Exception{
        var f=new GenerationIdentityTest();
        f.dir=Files.createDirectory(Path.of(args[0]));
        f.open();
        try{
            var rules=Valthera.load();
            var loot=new ValtheraLoot(f.db,rules,f.manager,null,null,null,null,null,true,ValtheraLoot.LairPolicy.OPEN);
            var totals=new TreeMap<String,Integer>();
            long gold=0;
            for(int i=0;i<48;i++){
                String mob=i<32?"valthera_briar_stalker":BossFragments.mob(1,i%4+1);
                int level=rules.registry().get(mob).maxLevel();
                var ids=List.of(UUID.randomUUID(),UUID.randomUUID(),UUID.randomUUID());
                for(UUID id:ids){
                    var row=f.fresh(id);
                    row.setLevel(level);
                    row.setPlayerClass(id.equals(ids.get(1))?PlayerClass.WARDEN:PlayerClass.VANGUARD);
                    row.setTutorialCompleted(true);
                    check(f.db.forCharacter(id,c->f.players.insert(c,row)).join(),"insert");
                }
                var kill=new ValtheraLoot.Kill(UUID.randomUUID(),ids.getFirst(),1,mob,level,level);
                var peers=ids.subList(1,3).stream().map(id->new HuntShare.Member(id,1,level)).toList();
                var paid=loot.settleWithShares(kill,null,peers).join();
                check(paid.shares().size()==2,"duplicate/missing recipient");
                check(loot.settleWithShares(kill,null,peers).join().shares().isEmpty(),"replay");
                var drops=new TreeMap<String,Long>();
                paid.finisher().materials().forEach((k,v)->{
                    if(BossFragments.tradable(k)){drops.put(k,v.longValue());totals.merge(k,v,Integer::sum);}
                });
                var support=paid.shares().getFirst();
                check(support.recipient().equals(ids.get(1)) && support.xp()==3*paid.shares().getLast().xp(),"xp");
                for(int j=1;j<3;j++){
                    var wallet=loot.huntWallet(ids.get(j),1).join();
                    var history=loot.huntHistory(ids.get(j),1).join();
                    var share=paid.shares().get(j-1);
                    check(wallet.gold()==(j==1?paid.finisher().gold():0) && wallet.gold()==share.gold(),"gold");
                    check(wallet.items().equals(j==1?drops:Map.of()),"wallet");
                    check(history.equals(List.of(new ValtheraLoot.HuntEntry(kill.encounter(),mob,level,true,
                            share.xp(),share.gold(),share.materials()))),"receipt");
                }
                gold+=support.gold();
            }
            System.out.println("48 synthetic kills, 48 replays, 96 wallets, support gold="+gold+" drops="+totals);
        }finally{f.close();}
    }
}
