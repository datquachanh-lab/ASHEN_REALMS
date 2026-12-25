package com.ashenrealms.rpg.character;

import com.ashenrealms.rpg.character.GuildManager.*;
import com.ashenrealms.rpg.database.*;
import com.ashenrealms.rpg.world.valthera.ValtheraLoot;
import com.google.gson.Gson;
import java.sql.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;

/** A guild reserve is scoped to its founder generation and immutable guild nonce. */
public final class GuildVault {
    private static final String ACTION="GUILD_RESERVE_V1";
    private static final Gson JSON=new Gson();
    private static final MaterialWalletRepository WALLET=new MaterialWalletRepository();
    private static final ItemTransactionLedger LEDGER=new ItemTransactionLedger();
    private final DatabaseManager db;
    private final GuildManager guilds;
    GuildVault(DatabaseManager db,GuildManager guilds){this.db=db;this.guilds=guilds;}

    public enum Result { APPLIED, REPLAY, DENIED, INSUFFICIENT, LIMIT }
    private record Receipt(UUID tx,String guild,UUID founder,long founderGeneration,UUID member,
                           long memberGeneration,boolean deposit,String material,int quantity){}
    public static boolean allowed(String id){
        return com.ashenrealms.rpg.world.valthera.BossFragments.tradable(id) || id!=null && id.matches("mat_floor_(0[1-9]|1[0-4])|stone_t[1-7]");
    }
    private static String prefix(Guild g){return "guild/"+g.nonce()+"/";}
    static Map<String,Long> contents(Connection c,Guild g)throws SQLException{
        String prefix=prefix(g);
        var stock=new TreeMap<String,Long>();
        for(var entry:WALLET.getAllBalances(c,g.founder()).entrySet()){
            if(!entry.getKey().startsWith(prefix))continue;
            String id=entry.getKey().substring(prefix.length());
            if(!allowed(id)||entry.getValue()<0)throw new SQLException("Unknown reserve");
            if(entry.getValue()>0)stock.put(id,entry.getValue());
        }
        return Collections.unmodifiableMap(stock);
    }
    private boolean legitimate(Connection c,Guild g,Member member)throws SQLException{
        if(!guilds.authorizes(c,member,g))return false;
        try(var s=c.prepareStatement("SELECT 1 FROM players WHERE uuid=? AND guild_id=? AND ashen_expected(uuid)=?")){
            s.setString(1,g.founder().toString());s.setString(2,g.key());s.setLong(3,g.generation());
            try(var r=s.executeQuery()){return r.next();}
        }
    }
    public CompletableFuture<Map<String,Long>> view(Guild g,Member viewer){
        return ValtheraLoot.atomicOwners(db,g.founder(),g.generation(),viewer.id(),viewer.generation(),c->{
            if(!legitimate(c,g,viewer))throw new SQLException("Not a current guild member");
            return contents(c,g);
        });
    }
    public record Entry(UUID tx,boolean deposit,String material,int quantity){}
    // The ledger owner is the contributor or recipient, even for a distribution by the founder.
    public CompletableFuture<List<Entry>> history(Guild g,Member viewer,UUID exact){
        return historyPage(g,viewer,exact,null).thenApply(ItemTransactionLedger.HistoryPage::entries);
    }

    public CompletableFuture<ItemTransactionLedger.HistoryPage<Entry>> historyPage(Guild g,Member viewer,UUID exact,UUID before){
        return ValtheraLoot.atomicOwners(db,g.founder(),g.generation(),viewer.id(),viewer.generation(),c->{
            if(!legitimate(c,g,viewer))throw new SQLException("Not a current guild member");
            if(exact==null)return LEDGER.personalPage(c,viewer.id(),before,Set.of(ACTION),
                    row->readEntry(g,viewer,row,false));
            if(before!=null)throw new SQLException("Ambiguous history query");
            var row=LEDGER.findByTxId(c,exact);
            List<Entry> entries=row.isEmpty()?List.of():readEntry(g,viewer,row.get(),true).stream().toList();
            return new ItemTransactionLedger.HistoryPage<>(entries,null);
        });
    }

    private Optional<Entry> readEntry(Guild g,Member viewer,ItemTransactionLedger.TxRecord row,boolean exact)throws SQLException{
        if(!ACTION.equals(row.action()))return Optional.empty();
        boolean own=viewer.id().equals(row.ownerUuid())&&viewer.generation()==row.generation();
        if(!own && !(exact && g.leads(viewer)))return Optional.empty();
        if(!row.intact()||row.state()!=ItemTransactionLedger.TxState.DELIVERED||row.attempt()!=null
                ||!row.txId().toString().equals(row.requestKey()))throw new SQLException("Unverified reserve transfer");
        Receipt r=JSON.fromJson(row.payloadJson(),Receipt.class);
        if(r==null||!row.txId().equals(r.tx)||!row.ownerUuid().equals(r.member)
                ||row.generation()!=r.memberGeneration||r.memberGeneration<=0||!allowed(r.material)
                ||r.quantity<1||r.quantity>9999||!row.payloadJson().equals(JSON.toJson(r)))
            throw new SQLException("Invalid reserve receipt");
        if(!g.key().equals(r.guild))return Optional.empty();
        if(!g.founder().equals(r.founder)||g.generation()!=r.founderGeneration)
            throw new SQLException("Invalid reserve founder");
        return Optional.of(new Entry(r.tx,r.deposit,r.material,r.quantity));
    }

    // Only the contributing member can pay. Only the founder can distribute, including to self.
    public CompletableFuture<Result> move(UUID tx,Guild g,Member actor,Member member,boolean deposit,String id,int amount){
        if(tx==null||g==null||actor==null||member==null||!allowed(id)||amount<1||amount>9999
                ||(deposit?!actor.equals(member):!g.leads(actor)))return CompletableFuture.completedFuture(Result.DENIED);
        String payload=JSON.toJson(new Receipt(tx,g.key(),g.founder(),g.generation(),member.id(),member.generation(),deposit,id,amount));
        return ValtheraLoot.atomicOwners(db,g.founder(),g.generation(),member.id(),member.generation(),c->{
            if(!legitimate(c,g,member)||!guilds.authorizes(c,actor,g))return Result.DENIED;
            var prev=LEDGER.findByTxId(c,tx).orElse(null);
            if(prev!=null){
                if(!prev.intact()||prev.state()!=ItemTransactionLedger.TxState.DELIVERED||prev.attempt()!=null
                        ||!ACTION.equals(prev.action())||!member.id().equals(prev.ownerUuid())
                        ||member.generation()!=prev.generation()||!tx.toString().equals(prev.requestKey())
                        ||!payload.equals(prev.payloadJson()))throw new SQLException("Conflicting guild receipt");
                return Result.REPLAY;
            }
            String reserve=prefix(g)+id;
            UUID payer=deposit?member.id():g.founder(),receiver=deposit?g.founder():member.id();
            String debit=deposit?id:reserve,credit=deposit?reserve:id;
            if(WALLET.getBalance(c,receiver,credit)>Long.MAX_VALUE-amount)return Result.LIMIT;
            if(!WALLET.debit(c,payer,debit,amount))return Result.INSUFFICIENT;
            try(var scope=GenerationFence.bind(c,receiver,deposit?g.generation():member.generation())){
                WALLET.credit(c,receiver,credit,amount);
            }
            try(var scope=GenerationFence.bind(c,member.id(),member.generation())){
                if(!LEDGER.recordPendingDelivery(c,tx,member.id(),ACTION,payload,tx.toString())
                        ||!LEDGER.markDelivered(c,tx))throw new SQLException("Guild receipt not committed");
            }
            return Result.APPLIED;
        });
    }
}
