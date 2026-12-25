package com.ashenrealms.rpg.character;

import com.ashenrealms.rpg.character.GuildManager.Member;
import com.ashenrealms.rpg.database.*;
import com.ashenrealms.rpg.world.valthera.ValtheraLoot;
import com.google.gson.Gson;
import java.nio.charset.StandardCharsets;
import java.sql.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;

/** Fixed-price lots at Nexus. An open listing holds the debited materials until sale or return. */
public final class AuctionManager {
    public record Lot(UUID id,UUID seller,long generation,String asset,int count,long price,long created){
        public Lot{
            Objects.requireNonNull(id);Objects.requireNonNull(seller);
            if(generation<1||!GuildVault.allowed(asset)||count<1||count>9999||price<1||price>999999999||created<1)
                throw new IllegalArgumentException("Invalid lot");
        }
        String key(){return "lot1/"+id;}
        String reserve(){return "material/"+generation+"/"+asset+"/"+count;}
        UUID tx(String action){return receipt(id,action);}
        public boolean mine(Member m){return seller.equals(m.id())&&generation==m.generation();}
    }
    private record Settlement(Lot lot,UUID buyer,long generation){}
    public enum Result{LISTED,BOUGHT,RETURNED,UNAVAILABLE,INSUFFICIENT,LIMIT,DENIED,REPLAY}
    private static final Gson JSON=new Gson();
    private static final String OPEN="AH_OPEN_V1",SELL="AH_SELL_V1",BUY="AH_BUY_V1",CANCEL="AH_CANCEL_V1";
    private final DatabaseManager db;
    private final CharacterManager people;
    private final CharacterRepository repo=new CharacterRepository();
    private final ItemTransactionLedger ledger=new ItemTransactionLedger();
    private final MaterialWalletRepository wallet=new MaterialWalletRepository();
    public AuctionManager(DatabaseManager db,CharacterManager people){this.db=db;this.people=people;}
    private static UUID receipt(UUID id,String action){
        return UUID.nameUUIDFromBytes(("lot1/"+id+"/"+action).getBytes(StandardCharsets.UTF_8));
    }
    public enum Status { OPEN, SOLD, BOUGHT, RETURNED }
    public record Statement(UUID id,String asset,int count,long price,Status status){}
    private static boolean own(ItemTransactionLedger.TxRecord row,Member viewer){
        return row!=null && viewer.id().equals(row.ownerUuid()) && viewer.generation()==row.generation();
    }
    private static void verify(ItemTransactionLedger.TxRecord row,Lot lot,String action,UUID owner,long generation,String payload)throws SQLException{
        if(row==null || !row.intact() || row.state()!=ItemTransactionLedger.TxState.DELIVERED || row.attempt()!=null
                || !action.equals(row.action()) || !lot.key().equals(row.requestKey()) || !lot.tx(action).equals(row.txId())
                || !owner.equals(row.ownerUuid()) || row.generation()!=generation || !payload.equals(row.payloadJson()))
            throw new SQLException("Invalid auction history");
    }
    public CompletableFuture<List<Statement>> history(Member viewer,UUID exact){
        return historyPage(viewer,exact,null).thenApply(ItemTransactionLedger.HistoryPage::entries);
    }
    public CompletableFuture<ItemTransactionLedger.HistoryPage<Statement>> historyPage(Member viewer,UUID exact,UUID before){
        return db.forGeneration(viewer.id(),viewer.generation(),c->{
            if(exact!=null && before!=null)throw new SQLException("Ambiguous history query");
            if(db.requiresReconciliation() || !active(c,viewer))throw new SQLException("History unavailable");
            if(exact!=null)return new ItemTransactionLedger.HistoryPage<>(inspect(c,viewer,exact).stream().toList(),null);
            return ledger.personalPage(c,viewer.id(),before,Set.of(OPEN,BUY,SELL,CANCEL),row->{
                String key=row.requestKey();
                if(key==null || !key.startsWith("lot1/"))throw new SQLException("Unknown listing");
                var id=UUID.fromString(key.substring(5));
                if(!key.equals("lot1/"+id) || !receipt(id,row.action()).equals(row.txId()))throw new SQLException("Bad lot key");
                var statement=inspect(c,viewer,id).orElseThrow(()->new SQLException("Unverified lot"));
                // Only the settlement represents a closed lot, even across separate pages.
                if(OPEN.equals(row.action()) && statement.status()!=Status.OPEN)return Optional.empty();
                return Optional.of(statement);
            });
        });
    }
    private Optional<Statement> inspect(Connection c,Member viewer,UUID id)throws SQLException{
        var open=ledger.findByTxId(c,receipt(id,OPEN)).orElse(null);
        var buy=ledger.findByTxId(c,receipt(id,BUY)).orElse(null);
        var sell=ledger.findByTxId(c,receipt(id,SELL)).orElse(null);
        var cancel=ledger.findByTxId(c,receipt(id,CANCEL)).orElse(null);
        if(!own(open,viewer)&&!own(buy,viewer)&&!own(sell,viewer)&&!own(cancel,viewer))return Optional.empty();
        if(open==null)throw new SQLException("Missing listing receipt");
        var lot=JSON.fromJson(open.payloadJson(),Lot.class);
        if(lot==null || !id.equals(lot.id()))throw new SQLException("Bad listing id");
        String payload=JSON.toJson(lot);
        verify(open,lot,OPEN,lot.seller,lot.generation,payload);
        boolean listed=listed(c,lot);
        Status status;
        if(listed){
            if(buy!=null || sell!=null || cancel!=null || !lot.mine(viewer))throw new SQLException("Conflicting listing");
            status=Status.OPEN;
        }else if(cancel!=null){
            if(buy!=null || sell!=null || !lot.mine(viewer))throw new SQLException("Conflicting withdrawal");
            verify(cancel,lot,CANCEL,lot.seller,lot.generation,payload);
            status=Status.RETURNED;
        }else{
            if(buy==null || sell==null || buy.generation()<1 || lot.seller.equals(buy.ownerUuid()))throw new SQLException("Missing sale");
            var paid=JSON.toJson(new Settlement(lot,buy.ownerUuid(),buy.generation()));
            verify(buy,lot,BUY,buy.ownerUuid(),buy.generation(),paid);
            verify(sell,lot,SELL,lot.seller,lot.generation,paid);
            status=lot.mine(viewer)?Status.SOLD:Status.BOUGHT;
        }
        return Optional.of(new Statement(id,lot.asset,lot.count,lot.price,status));
    }
    private boolean active(Connection c,Member m)throws SQLException{
        return people.sessions().isCurrent(m.id(),m.session().sessionEpoch())
                && CharacterManager.dawnwatchEligible(repo.findByUuid(c,m.id()).orElse(null),m.generation());
    }
    private void record(Connection c,Lot lot,String action,Member buyer)throws SQLException{
        boolean purchase=BUY.equals(action);
        UUID owner=purchase?buyer.id():lot.seller;
        long generation=purchase?buyer.generation():lot.generation;
        String payload=buyer==null?JSON.toJson(lot):JSON.toJson(new Settlement(lot,buyer.id(),buyer.generation()));
        try(var scope=GenerationFence.bind(c,owner,generation)){
            if(!ledger.recordPendingDelivery(c,lot.tx(action),owner,action,payload,lot.key())
                    ||!ledger.markDelivered(c,lot.tx(action)))throw new SQLException("Missing auction receipt");
        }
    }
    private boolean issued(Connection c,Lot lot)throws SQLException{
        var row=ledger.findByTxId(c,lot.tx(OPEN)).orElse(null);
        if(row==null)return false;
        verify(row,lot,OPEN,lot.seller,lot.generation,JSON.toJson(lot));
        return true;
    }
    private static boolean listed(Connection c,Lot lot)throws SQLException{
        boolean listed;
        try(var q=c.prepareStatement("SELECT seller_uuid,item_instance_id,price,created_at FROM auction_listings WHERE listing_id=?")){
            q.setString(1,lot.key());
            try(var r=q.executeQuery()){
                listed=r.next();
                if(listed && (!lot.seller.toString().equals(r.getString(1)) || !lot.reserve().equals(r.getString(2))
                        || lot.price!=r.getLong(3) || lot.created!=r.getLong(4)))throw new SQLException("Altered listing");
            }
        }
        return listed;
    }
    private static boolean listingsFull(Connection c,UUID seller)throws SQLException{
        try(var q=c.prepareStatement("SELECT count(*) FROM auction_listings WHERE seller_uuid=? AND listing_id LIKE 'lot1/%'")){
            q.setString(1,seller.toString());
            try(var r=q.executeQuery()){return !r.next() || r.getInt(1)>=10;}
        }
    }

    public enum QuoteState { READY, CLOSED, SHORT_GOLD, SHORT_STOCK, FULL, OVERFLOW }
    public record Quote(QuoteState state,long gold,long stock){}

    /** Read-only snapshot. Never reserves a lot or replaces checks in list/close. */
    public CompletableFuture<Quote> quote(Member viewer,Lot lot,boolean posting){
        return db.forGeneration(viewer.id(),viewer.generation(),c->{
            if(db.requiresReconciliation() || !active(c,viewer))throw new SQLException("Quote unavailable");
            boolean mine=lot.mine(viewer);
            if((posting && !mine) || (viewer.id().equals(lot.seller) && !mine))
                throw new SQLException("Invalid quote owner");
            if(posting){
                if(issued(c,lot) || listed(c,lot))throw new SQLException("Existing listing");
            }else{
                if(!issued(c,lot) || GenerationFence.state(c,lot.seller)!=lot.generation)
                    throw new SQLException("Unverified seller or lot");
                if(!listed(c,lot))return new Quote(QuoteState.CLOSED,0,0);
                for(String action:List.of(SELL,BUY,CANCEL))
                    if(ledger.findByTxId(c,lot.tx(action)).isPresent())throw new SQLException("Conflicting listing");
            }
            long gold=repo.findGold(c,viewer.id()).orElseThrow();
            long stock=wallet.getBalance(c,viewer.id(),lot.asset);
            if(gold<0 || stock<0)throw new SQLException("Invalid balance");
            QuoteState state=QuoteState.READY;
            if(posting){
                if(listingsFull(c,viewer.id()))state=QuoteState.FULL;
                else if(stock<lot.count)state=QuoteState.SHORT_STOCK;
            }else if(stock>Long.MAX_VALUE-lot.count)state=QuoteState.OVERFLOW;
            else if(!mine && gold<lot.price)state=QuoteState.SHORT_GOLD;
            return new Quote(state,gold,stock);
        });
    }

    public CompletableFuture<Result> list(Member seller,Lot lot){
        if(!lot.mine(seller))return CompletableFuture.completedFuture(Result.DENIED);
        return ValtheraLoot.atomic(db,seller.id(),seller.generation(),c->{
            if(!active(c,seller))return Result.DENIED;
            if(issued(c,lot))return Result.REPLAY;
            if(listingsFull(c,seller.id()))return Result.LIMIT;
            if(!wallet.debit(c,seller.id(),lot.asset,lot.count))return Result.INSUFFICIENT;
            try(var s=c.prepareStatement("INSERT INTO auction_listings(listing_id,seller_uuid,item_instance_id,price,created_at) VALUES(?,?,?,?,?)")){
                s.setString(1,lot.key());s.setString(2,seller.id().toString());s.setString(3,lot.reserve());
                s.setLong(4,lot.price);s.setLong(5,lot.created);
                if(s.executeUpdate()!=1)throw new SQLException("Listing rejected");
            }
            record(c,lot,OPEN,null);
            return Result.LISTED;
        },ignored->{});
    }
    public record Stock(String asset,long quantity){}
    public record Wallet(long gold,List<Stock> stock){}
    /** Only personal funds available for sale. Guild reserves share the founder's owner key. */
    public CompletableFuture<Wallet> wallet(Member viewer){
        return ValtheraLoot.atomic(db,viewer.id(),viewer.generation(),c->{
            if(db.requiresReconciliation()||!active(c,viewer))throw new SQLException("Unavailable");
            long gold=repo.findGold(c,viewer.id()).orElseThrow();
            if(gold<0)throw new SQLException("Invalid gold");
            List<Stock> stock=new ArrayList<>();
            for(var item:wallet.getAllBalances(c,viewer.id()).entrySet()){
                if(!GuildVault.allowed(item.getKey()))continue;
                if(item.getValue()<0)throw new SQLException("Invalid balance");
                if(item.getValue()>0)stock.add(new Stock(item.getKey(),item.getValue()));
            }
            return new Wallet(gold,List.copyOf(stock));
        },ignored->{});
    }

    public CompletableFuture<List<Lot>> browse(Member viewer,int page,boolean mine){
        return catalogue(viewer,page,mine,null).thenApply(Page::lots);
    }
    public record Page(List<Lot> lots,boolean more){}
    /** Exact material id. Compare unit prices before pagination, charge the original lot price only. */
    public CompletableFuture<Page> catalogue(Member viewer,int page,boolean mine,String asset){
        if(page<1||page>10000)throw new IllegalArgumentException("Invalid page");
        if(asset!=null&&!GuildVault.allowed(asset))throw new IllegalArgumentException("Unknown material");
        return db.forGeneration(viewer.id(),viewer.generation(),c->{
            if(!active(c,viewer)||db.requiresReconciliation())throw new SQLException("Unavailable");
            List<Lot> result=new ArrayList<>();
            String marker=asset==null?null:"/"+asset+"/";
            // Reserve keys are material/<generation>/<asset>/<quantity>. The separators are literal.
            String query="SELECT * FROM auction_listings WHERE listing_id GLOB 'lot1/*' "+
                    (mine?"AND seller_uuid=? ":"")+
                    (asset==null?"ORDER BY ":"AND instr(item_instance_id,?)>0 ORDER BY "+
                        "price*1.0/CAST(substr(item_instance_id,instr(item_instance_id,?)+length(?)) AS INTEGER),price,")+
                    "created_at DESC,listing_id LIMIT 7 OFFSET ?";
            try(var s=c.prepareStatement(query)){
                int index=1;
                if(mine)s.setString(index++,viewer.id().toString());
                if(marker!=null)for(int i=0;i<3;i++)s.setString(index++,marker);
                s.setInt(index,(page-1)*6);
                try(var r=s.executeQuery()){
                    while(r.next()){
                        if(result.size()==6)return new Page(List.copyOf(result),page<10000);
                        String[] data=r.getString("item_instance_id").split("/",-1);
                        if(data.length!=4||!data[0].equals("material"))throw new SQLException("Unknown auction reserve");
                        var lot=new Lot(UUID.fromString(r.getString("listing_id").substring(5)),UUID.fromString(r.getString("seller_uuid")),
                                Long.parseLong(data[1]),data[2],Integer.parseInt(data[3]),r.getLong("price"),r.getLong("created_at"));
                        if(!issued(c,lot)||GenerationFence.state(c,lot.seller)!=lot.generation)throw new SQLException("Unverified lot");
                        result.add(lot);
                    }
                }
            }
            return new Page(List.copyOf(result),false);
        });
    }
    private record Completion(Result result,long sellerGold,long buyerGold,long at){
        Completion(Result result){this(result,0,0,0);}
    }
    public CompletableFuture<Result> buy(Member buyer,Lot lot){
        if(lot.seller.equals(buyer.id()))return CompletableFuture.completedFuture(Result.DENIED);
        return close(buyer,lot,false);
    }
    public CompletableFuture<Result> cancel(Member seller,Lot lot){
        if(!lot.mine(seller))return CompletableFuture.completedFuture(Result.DENIED);
        return close(seller,lot,true);
    }
    private CompletableFuture<Result> close(Member actor,Lot lot,boolean cancel){
        return ValtheraLoot.atomicOwners(db,lot.seller,lot.generation,actor.id(),actor.generation(),c->{
            if(!active(c,actor))return new Completion(Result.DENIED);
            if(!issued(c,lot))return new Completion(Result.UNAVAILABLE);
            for(String action:List.of(SELL,BUY,CANCEL))
                if(ledger.findByTxId(c,lot.tx(action)).isPresent())return new Completion(Result.UNAVAILABLE);
            if(wallet.getBalance(c,actor.id(),lot.asset)>Long.MAX_VALUE-lot.count)return new Completion(Result.LIMIT);
            if(!cancel){
                if(repo.findGold(c,actor.id()).orElseThrow()<lot.price)return new Completion(Result.INSUFFICIENT);
                if(repo.findGold(c,lot.seller).orElseThrow()>Long.MAX_VALUE-lot.price)return new Completion(Result.LIMIT);
            }
            try(var s=c.prepareStatement("""
                    DELETE FROM auction_listings WHERE listing_id=? AND seller_uuid=? AND item_instance_id=?
                    AND price=? AND created_at=?
                    """)){
                s.setString(1,lot.key());s.setString(2,lot.seller.toString());s.setString(3,lot.reserve());
                s.setLong(4,lot.price);s.setLong(5,lot.created);
                if(s.executeUpdate()!=1)throw new SQLException("Missing or altered listing");
            }
            try(var scope=GenerationFence.bind(c,actor.id(),actor.generation())){
                wallet.credit(c,actor.id(),lot.asset,lot.count);
            }
            if(cancel){
                record(c,lot,CANCEL,null);
                return new Completion(Result.RETURNED);
            }
            long now=System.currentTimeMillis();
            long remaining=repo.debitGold(c,actor.id(),lot.price,now).orElseThrow();
            long credited=repo.creditGold(c,lot.seller,lot.price,now).orElseThrow();
            record(c,lot,SELL,actor);
            record(c,lot,BUY,actor);
            return new Completion(Result.BOUGHT,credited,remaining,now);
        },result->{
            if(result.result==Result.BOUGHT){
                people.syncCachedGold(lot.seller,result.sellerGold,result.at);
                people.syncCachedGold(actor.id(),result.buyerGold,result.at);
            }
        }).thenApply(Completion::result);
    }
}
