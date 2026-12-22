package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;

/** Hold the isolated DB worker until all real service requests have been queued. */
public final class EconomyQueueProbe {
    static void check(boolean ok,String name){if(!ok)throw new AssertionError(name);}
    public static void main(String[] args)throws Exception{
        for(String order:List.of("TGA","TAG","ATG","AGT","GAT","GTA","LG","GL","XTGA",
                "TBC","TCB","BTC","BCT","CTB","CBT")){
            var seed=new ValtheraTradeTest();
            seed.open(Files.createDirectory(Path.of(args[0],order)));
            try{
                var x=seed.x;
                var db=x.f.db;
                var a=x.a;
                var b=x.b;
                var leader=x.c;
                check(x.service.create(leader,"Dawn").join(),"create");
                check(x.service.accept(a,x.service.invite(leader,a,1),2).join(),"invite");
                var guild=GuildManager.parse(x.row(a).getGuildId());
                var lot=new AuctionManager.Lot(UUID.randomUUID(),a.id(),1,"stone_t3",10,150,100);
                var auction=new AuctionManager(db,x.f.manager);
                var sale=new AuctionManager.Lot(UUID.randomUUID(),leader.id(),1,"stone_t3",3,150,101);
                if(order.contains("B")){
                    db.forGeneration(leader.id(),1,c->{x.f.wallet.credit(c,leader.id(),"stone_t3",3);return null;}).join();
                    check(auction.list(leader,sale).join()==AuctionManager.Result.LISTED,"reserve");
                }
                var deal=seed.both(new TradeManager.Offer(UUID.randomUUID(),a,b,
                    new TradeManager.Leg("stone_t3",10),new TradeManager.Leg("gold",150),8));
                var start=new CountDownLatch(1);
                var release=new CountDownLatch(1);
                var barrier=db.supplyAsync(c->{
                    start.countDown();
                    try{check(release.await(10,TimeUnit.SECONDS),"release timeout");}
                    catch(InterruptedException e){Thread.currentThread().interrupt();throw new IllegalStateException(e);}
                    return true;
                });
                var queue=new LinkedHashMap<Character,CompletableFuture<?>>();
                try{
                    check(start.await(10,TimeUnit.SECONDS),"start timeout");
                    for(char op:order.replace("X","").toCharArray()){
                        queue.put(op,switch(op){
                            case 'T'->seed.trades.settle(deal,10);
                            case 'G'->x.service.vault().move(UUID.randomUUID(),guild,a,a,true,"stone_t3",10);
                            case 'A'->auction.list(a,lot);
                            case 'B'->auction.buy(b,sale);
                            case 'C'->auction.cancel(leader,sale);
                            case 'L'->x.service.leave(a);
                            default->throw new AssertionError(op);
                        });
                    }
                    if(order.startsWith("X"))x.f.manager.sessions().beginSession(a.id());
                    check(queue.values().stream().noneMatch(CompletableFuture::isDone),"premature");
                }finally{release.countDown();}
                barrier.join();
                var results=new ArrayList<String>();
                for(var entry:queue.entrySet()){
                    String value=entry.getValue().join().toString();
                    String expected=entry.getKey()=='L'?"true":
                        order.startsWith("X") || order.equals("LG")?"DENIED":
                        order.charAt(0)!=entry.getKey()?"INSUFFICIENT":
                        entry.getKey()=='A'?"LISTED":"APPLIED";
                    if(order.contains("B"))expected=switch(entry.getKey()){
                        case 'B'->order.startsWith("B")?"BOUGHT":order.equals("TBC")?"INSUFFICIENT":"UNAVAILABLE";
                        case 'C'->order.startsWith("B")?"UNAVAILABLE":"RETURNED";
                        case 'T'->order.startsWith("B")?"INSUFFICIENT":"APPLIED";
                        default->throw new AssertionError();
                    };
                    check(expected.equals(value),order+" "+entry.getKey()+" "+value);
                    results.add(value);
                }
                if(order.contains("B")){
                    boolean bought=order.startsWith("B");
                    check(x.row(a).getGold()==(bought?0:150)&&x.row(b).getGold()==0
                            &&x.row(leader).getGold()==(bought?150:0),"gold cache");
                    check(auction.history(leader,sale.id()).join().stream().map(AuctionManager.Statement::status)
                        .toList().equals(List.of(bought?AuctionManager.Status.SOLD:AuctionManager.Status.RETURNED)),"seller history");
                    check(auction.history(b,sale.id()).join().stream().map(AuctionManager.Statement::status)
                        .toList().equals(bought?List.of(AuctionManager.Status.BOUGHT):List.of()),"buyer history");
                }
                check(!db.requiresReconciliation(),"uncertain");
                System.out.println("queue "+order+" "+a.id()+" "+b.id()+" "+leader.id()+" "+String.join(",",results));
            }finally{seed.close();}
        }
    }
}
