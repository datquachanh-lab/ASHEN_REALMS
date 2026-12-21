package com.ashenrealms.rpg.database;
import com.ashenrealms.rpg.character.AuctionManager;
import com.ashenrealms.rpg.character.AuctionManager.*;
import com.ashenrealms.rpg.character.GuildManager.Member;
import java.util.*;
import java.nio.file.Path;
import java.util.concurrent.*;
import java.sql.SQLException;

public final class AuctionQueue{
    static void check(boolean b){if(!b)throw new AssertionError();}
    static Member enter(GenerationIdentityTest x,String id){
        return new Member(x.manager.sessions().beginSession(UUID.fromString(id)),1);
    }
    public static void main(String[] args)throws Exception{
        var x=new GenerationIdentityTest();
        var plan=args[1];
        x.dir=Path.of(args[0]);
        x.open();
        try{
            var market=new AuctionManager(x.db,x.manager);
            var a=enter(x,args[3]);
            var b=enter(x,args[4]);
            Member seller=plan.contains("R")?enter(x,args[2]):null;
            var lots=market.browse(a,1,false).join();
            check(lots.size()==1);
            var lot=lots.getFirst();
            check(lot.seller().toString().equals(args[2])&&lot.price()==120&&lot.count()==3);
            var entered=new CountDownLatch(1);
            var release=new CountDownLatch(1);
            var block=x.db.supplyAsync(c->{
                entered.countDown();
                try{check(release.await(10,TimeUnit.SECONDS));}
                catch(InterruptedException ex){Thread.currentThread().interrupt();throw new SQLException(ex);}
                return true;
            });
            var pending=new ArrayList<CompletableFuture<Result>>();
            try{
                check(entered.await(5,TimeUnit.SECONDS));
                for(char k:plan.toCharArray()){
                    pending.add(switch(k){
                        case 'A'->market.buy(a,lot);
                        case 'B'->market.buy(b,lot);
                        case 'R'->market.cancel(seller,lot);
                        default->throw new AssertionError();
                    });
                }
                check(pending.stream().noneMatch(CompletableFuture::isDone));
            }finally{release.countDown();}
            check(block.join());
            char winner=plan.charAt(0);
            for(int i=0;i<pending.size();i++)
                check(pending.get(i).get(10,TimeUnit.SECONDS)==(i>0?Result.UNAVAILABLE:winner=='R'?Result.RETURNED:Result.BOUGHT));
            check(!x.db.requiresReconciliation());
            x.restart();
            var again=new AuctionManager(x.db,x.manager);
            var owner=enter(x,args[2]);
            var status=winner=='R'?Status.RETURNED:Status.SOLD;
            check(again.history(owner,lot.id()).join().getFirst().status()==status);
            check(again.browse(owner,1,false).join().isEmpty());
            check(again.wallet(owner).join().gold()==(winner=='R'?0:120));
            check(again.cancel(owner,lot).join()==Result.UNAVAILABLE);
            check(again.list(owner,lot).join()==Result.REPLAY);
            for(int i=0;i<2;i++){
                var buyer=enter(x,args[3+i]);
                boolean won=winner=='A'+i;
                var history=again.history(buyer,lot.id()).join();
                check(won?history.size()==1&&history.getFirst().status()==Status.BOUGHT:history.isEmpty());
                check(again.wallet(buyer).join().gold()==(won?30:150));
                check(again.buy(buyer,lot).join()==Result.UNAVAILABLE);
            }
            check(!x.db.requiresReconciliation());
        }finally{x.close();}
        System.out.println("verified "+plan);
    }
}
