package com.ashenrealms.rpg.character;

import com.ashenrealms.rpg.character.GuildManager.Member;
import com.ashenrealms.rpg.database.*;
import com.ashenrealms.rpg.world.valthera.ValtheraLoot;
import com.google.gson.Gson;
import java.nio.charset.StandardCharsets;
import java.sql.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;

/** An offer fixes both generations, sessions and legs. No item instance can move via this API. */
public final class TradeManager {
    public record Leg(String asset,int count){
        public Leg{
            if(count<1||count>999999||!("gold".equals(asset)||GuildVault.allowed(asset)))
                throw new IllegalArgumentException("Invalid currency or quantity");
        }
        public String toString(){return count+" × "+asset;}
    }
    public record Offer(UUID id,Member left,Member right,Leg give,Leg receive,int opened){
        public Offer{
            Objects.requireNonNull(id);
            if(left.id().equals(right.id())||left.generation()<1||right.generation()<1||give.asset.equals(receive.asset))
                throw new IllegalArgumentException("Invalid exchange");
        }
        public boolean live(int tick){return Integer.compareUnsigned(tick-opened,600)<0;}
        public UUID receipt(Member owner){
            return receiptKey(id,left.equals(owner));
        }
    }
    public enum Result { APPLIED, REPLAY, DENIED, INSUFFICIENT, LIMIT }
    public static final class Agreement {
        private final Offer offer;
        private boolean left,right,closed;
        public Agreement(Offer offer){this.offer=offer;}
        public Offer offer(){return offer;}
        public synchronized boolean confirm(Member member,UUID id,int tick){
            if(closed||!offer.id.equals(id)||!offer.live(tick))return false;
            if(offer.left.equals(member))left=true;
            if(offer.right.equals(member))right=true;
            return left&&right;
        }
        public synchronized void cancel(){closed=true;}
        private synchronized boolean authorized(int tick){return !closed&&left&&right&&offer.live(tick);}
    }
    private record Publication(Result result,long leftGold,long rightGold,long at){
        Publication(Result result){this(result,0,0,0);}
    }
    private static final Gson JSON=new Gson();
    private static final String ACTION="DIRECT_TRADE_V1";
    private final DatabaseManager db;
    private final CharacterManager people;
    private final MaterialWalletRepository wallet=new MaterialWalletRepository();
    private final CharacterRepository repo=new CharacterRepository();
    private final ItemTransactionLedger ledger=new ItemTransactionLedger();
    public TradeManager(DatabaseManager db,CharacterManager people){this.db=db;this.people=people;}

    private static UUID receiptKey(UUID id,boolean left){
        return UUID.nameUUIDFromBytes(("trade/v1/"+id+"/"+(left?"left":"right")).getBytes(StandardCharsets.UTF_8));
    }
    public record Statement(UUID id,Leg given,Leg received){}
    /** History follows the character across sessions. Never return another party's session or payload. */
    public CompletableFuture<List<Statement>> history(Member viewer,UUID exact){
        return historyPage(viewer,exact,null).thenApply(ItemTransactionLedger.HistoryPage::entries);
    }
    public CompletableFuture<ItemTransactionLedger.HistoryPage<Statement>> historyPage(Member viewer,UUID exact,UUID before){
        return db.forGeneration(viewer.id(),viewer.generation(),c->{
            if(exact!=null && before!=null)throw new SQLException("Ambiguous history query");
            if(db.requiresReconciliation() || !active(c,viewer))throw new SQLException("Trade history unavailable");
            List<Statement> entries=new ArrayList<>();
            if(exact==null)return ledger.personalPage(c,viewer.id(),before,Set.of(ACTION),
                    row->Optional.of(verify(c,viewer,row,null)));
            for(boolean side:new boolean[]{true,false}){
                var row=ledger.findByTxId(c,receiptKey(exact,side)).orElse(null);
                if(row!=null && viewer.id().equals(row.ownerUuid()) && viewer.generation()==row.generation())
                    entries.add(verify(c,viewer,row,exact));
            }
            return new ItemTransactionLedger.HistoryPage<>(entries,null);
        });
    }
    private Statement verify(Connection c,Member viewer,ItemTransactionLedger.TxRecord row,UUID exact)throws SQLException{
        var offer=JSON.fromJson(row.payloadJson(),Offer.class);
        if(offer==null || (exact!=null && !exact.equals(offer.id())) || !JSON.toJson(offer).equals(row.payloadJson()))
            throw new SQLException("Malformed exchange");
        boolean left=viewer.id().equals(offer.left().id());
        Member signed=left?offer.left():offer.right();
        if(!viewer.id().equals(signed.id()) || viewer.generation()!=signed.generation()
                || !row.txId().equals(offer.receipt(signed))
                || !exists(c,offer,offer.left(),row.payloadJson()) || !exists(c,offer,offer.right(),row.payloadJson()))
            throw new SQLException("Unverified exchange");
        return new Statement(offer.id(),left?offer.give():offer.receive(),left?offer.receive():offer.give());
    }

    public CompletableFuture<Result> settle(Agreement agreement,int tick){
        if(!agreement.authorized(tick))return CompletableFuture.completedFuture(Result.DENIED);
        var o=agreement.offer;
        return ValtheraLoot.atomicOwners(db,o.left.id(),o.left.generation(),o.right.id(),o.right.generation(),
                c->apply(c,agreement,tick),pub->{
                    if(pub.result==Result.APPLIED){
                        people.syncCachedGold(o.left.id(),pub.leftGold,pub.at);
                        people.syncCachedGold(o.right.id(),pub.rightGold,pub.at);
                    }
                }).thenApply(Publication::result);
    }
    private boolean active(Connection c,Member m)throws SQLException{
        return people.sessions().isCurrent(m.id(),m.session().sessionEpoch())
                && CharacterManager.dawnwatchEligible(repo.findByUuid(c,m.id()).orElse(null),m.generation());
    }
    private Publication apply(Connection c,Agreement agreement,int tick)throws SQLException{
        var o=agreement.offer;
        String payload=JSON.toJson(o);
        boolean l=exists(c,o,o.left,payload),r=exists(c,o,o.right,payload);
        if(l!=r)throw new SQLException("Incomplete exchange receipts");
        if(l)return new Publication(Result.REPLAY);
        if(!active(c,o.left)||!active(c,o.right)||!agreement.authorized(tick))return new Publication(Result.DENIED);
        if(balance(c,o.left,o.give)<o.give.count||balance(c,o.right,o.receive)<o.receive.count)
            return new Publication(Result.INSUFFICIENT);
        if(balance(c,o.left,o.receive)>Long.MAX_VALUE-o.receive.count||balance(c,o.right,o.give)>Long.MAX_VALUE-o.give.count)
            return new Publication(Result.LIMIT);
        long now=System.currentTimeMillis();
        transfer(c,o.left,o.right,o.give,now);
        transfer(c,o.right,o.left,o.receive,now);
        for(Member m:List.of(o.left,o.right)){
            try(var scope=GenerationFence.bind(c,m.id(),m.generation())){
                var id=o.receipt(m);
                if(!ledger.recordPendingDelivery(c,id,m.id(),ACTION,payload,o.id.toString())||!ledger.markDelivered(c,id))
                    throw new SQLException("Trade receipt rejected");
            }
        }
        return new Publication(Result.APPLIED,repo.findGold(c,o.left.id()).orElseThrow(),repo.findGold(c,o.right.id()).orElseThrow(),now);
    }
    private boolean exists(Connection c,Offer o,Member m,String payload)throws SQLException{
        var row=ledger.findByTxId(c,o.receipt(m)).orElse(null);
        if(row==null)return false;
        if(!row.intact()||row.state()!=ItemTransactionLedger.TxState.DELIVERED||row.attempt()!=null
                ||!ACTION.equals(row.action())||!m.id().equals(row.ownerUuid())||m.generation()!=row.generation()
                ||!o.id.toString().equals(row.requestKey())||!payload.equals(row.payloadJson()))
            throw new SQLException("Trade receipt mismatch");
        return true;
    }
    private long balance(Connection c,Member m,Leg leg)throws SQLException{
        return leg.asset.equals("gold")?repo.findGold(c,m.id()).orElseThrow():wallet.getBalance(c,m.id(),leg.asset);
    }
    private void transfer(Connection c,Member from,Member to,Leg leg,long now)throws SQLException{
        if(leg.asset.equals("gold")){
            if(repo.debitGold(c,from.id(),leg.count,now).isEmpty()||repo.creditGold(c,to.id(),leg.count,now).isEmpty())
                throw new SQLException("Trade gold rejected");
        }else{
            if(!wallet.debit(c,from.id(),leg.asset,leg.count))throw new SQLException("Trade balance rejected");
            try(var scope=GenerationFence.bind(c,to.id(),to.generation())){
                wallet.credit(c,to.id(),leg.asset,leg.count);
            }
        }
    }
}
