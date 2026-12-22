package com.ashenrealms.rpg.character;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.database.*;
import com.ashenrealms.rpg.world.valthera.ValtheraLoot;
import com.ashenrealms.rpg.world.valthera.FactionReputation;
import com.ashenrealms.rpg.world.valthera.EternalCouncil.Faction;
import java.sql.*;
import java.text.Normalizer;
import java.util.*;
import java.util.concurrent.CompletableFuture;

/** Membership is the single durable guild record. The last founder leaving dissolves the guild. */
public final class GuildManager {
    public record Member(SessionKey session,long generation){
        public UUID id(){return session.uuid();}
    }
    public record Guild(UUID founder,long generation,UUID nonce,String name){
        public String key(){return "ar1:"+founder+":"+generation+":"+nonce+":"+name;}
        public boolean leads(Member m){return founder.equals(m.id()) && generation==m.generation();}
    }
    public static final class Invitation {
        private final UUID token=UUID.randomUUID();
        public UUID token(){return token;}
        private final Member leader,guest;
        private final Guild guild;
        private final int issued;
        private final java.util.concurrent.atomic.AtomicBoolean used=new java.util.concurrent.atomic.AtomicBoolean();
        private Invitation(Member leader,Member guest,Guild guild,int tick){
            this.leader=leader;this.guest=guest;this.guild=guild;issued=tick;
        }
        public Member leader(){return leader;}
        public boolean valid(int now){return Integer.compareUnsigned(now-issued,600)<0;}
    }
    public static final class Removal {
        private final Member leader;
        private final Guild guild;
        private final UUID target;
        private final String name;
        private final long generation;
        private final SessionRegistry.OfflineStamp stamp;
        private final int issued;
        private final UUID token=UUID.randomUUID();
        private final java.util.concurrent.atomic.AtomicBoolean used=new java.util.concurrent.atomic.AtomicBoolean();
        private Removal(Member leader,Guild guild,UUID target,String name,long generation,SessionRegistry.OfflineStamp stamp,int tick){
            this.leader=leader;this.guild=guild;this.target=target;this.name=name;this.generation=generation;
            this.stamp=stamp;issued=tick;
        }
        public UUID token(){return token;}
        public String name(){return name;}
        public UUID target(){return target;}
    }
    private final DatabaseManager db;
    private final CharacterManager people;
    private final CharacterRepository repo=new CharacterRepository();
    public GuildManager(DatabaseManager db,CharacterManager people){this.db=db;this.people=people;}
    public static String clean(String input){
        if(input==null)return null;
        String text=Normalizer.normalize(input,Normalizer.Form.NFC);
        return text.matches("[\\p{L}0-9]{3,20}")?text:null;
    }
    public static Guild parse(String key){
        if(key==null || !key.startsWith("ar1:"))return null;
        String[] parts=key.split(":",-1);
        if(parts.length!=5 || clean(parts[4])==null)return null;
        try{
            var g=new Guild(UUID.fromString(parts[1]),Long.parseLong(parts[2]),UUID.fromString(parts[3]),clean(parts[4]));
            return g.generation()>0 && g.key().equals(key)?g:null;
        }catch(IllegalArgumentException invalid){return null;}
    }
    private boolean live(Member m){
        return m.generation()>0 && people.sessions().isCurrent(m.id(),m.session().sessionEpoch());
    }
    public Invitation invite(Member leader,Member guest,int tick){
        if(!live(leader)||!live(guest)||leader.id().equals(guest.id()))return null;
        var a=people.getCached(leader.id()).orElse(null);
        var b=people.getCached(guest.id()).orElse(null);
        if(a==null||b==null||a.generation()!=leader.generation()||b.generation()!=guest.generation()||b.getGuildId()!=null)return null;
        var guild=parse(a.getGuildId());
        return guild!=null && guild.leads(leader)?new Invitation(leader,guest,guild,tick):null;
    }
    public CompletableFuture<Boolean> create(Member m,String raw){
        var name=clean(raw);
        if(name==null)return CompletableFuture.completedFuture(false);
        Guild g=new Guild(m.id(),m.generation(),UUID.randomUUID(),name);
        return change(m,null,g.key(),c->{
            try(var s=c.prepareStatement("SELECT DISTINCT guild_id FROM players WHERE guild_id LIKE 'ar1:%'");var r=s.executeQuery()){
                while(r.next()){
                    var other=parse(r.getString(1));
                    if(other==null || other.name().equalsIgnoreCase(name))return false;
                }
                return true;
            }
        });
    }
    public CompletableFuture<Boolean> accept(Member member,Invitation offer,int now){
        if(offer==null||!offer.guest.equals(member)||!offer.valid(now)||!offer.used.compareAndSet(false,true))return CompletableFuture.completedFuture(false);
        return change(member,null,offer.guild.key(),c->{
            var roster=roster(c,offer.guild);
            return live(offer.leader) && !roster.isEmpty() && roster.size()<30;
        });
    }
    public CompletableFuture<Removal> previewRemoval(Member leader,String name,int tick){
        var guild=parse(people.getCached(leader.id()).map(CharacterData::getGuildId).orElse(null));
        if(guild==null||!guild.leads(leader)||name==null||!name.matches("[A-Za-z0-9_]{1,16}"))
            return CompletableFuture.completedFuture(null);
        return db.forGeneration(leader.id(),leader.generation(),c->{
            if(!authorizes(c,leader,guild))return null;
            try(var s=c.prepareStatement("""
                    SELECT p.uuid,p.username,g.generation_id FROM players p JOIN character_generations g
                    ON p.uuid=g.uuid WHERE p.guild_id=? AND p.username=? COLLATE NOCASE LIMIT 2
                    """)){
                s.setString(1,guild.key());s.setString(2,name);
                try(var r=s.executeQuery()){
                    if(!r.next())return null;
                    var target=UUID.fromString(r.getString(1));
                    var exact=r.getString(2);
                    long gen=r.getLong(3);
                    if(r.next()||gen<=0||target.equals(leader.id()))return null;
                    var stamp=people.sessions().watchOffline(target);
                    return stamp==null?null:new Removal(leader,guild,target,exact,gen,stamp,tick);
                }
            }
        });
    }
    public CompletableFuture<Boolean> removeOffline(Member leader,Removal preview,String token,int tick){
        if(preview==null||!preview.leader.equals(leader)||!preview.guild.leads(leader)
                ||!preview.token.toString().equals(token)||Integer.compareUnsigned(tick-preview.issued,400)>=0
                ||!live(leader)||!preview.used.compareAndSet(false,true))return CompletableFuture.completedFuture(false);
        return ValtheraLoot.atomicOwners(db,leader.id(),leader.generation(),preview.target,preview.generation,c->{
            if(!authorizes(c,leader,preview.guild)||!people.sessions().stillOffline(preview.target,preview.stamp))return false;
            try(var s=c.prepareStatement("""
                    UPDATE players SET guild_id=NULL WHERE uuid=? AND username=? AND guild_id=?
                      AND ashen_expected(uuid)=? AND (SELECT count(*) FROM players
                        WHERE guild_id=? AND username=? COLLATE NOCASE)=1
                    """)){
                s.setString(1,preview.target.toString());s.setString(2,preview.name);s.setString(3,preview.guild.key());
                s.setLong(4,preview.generation);s.setString(5,preview.guild.key());s.setString(6,preview.name);
                return s.executeUpdate()==1;
            }
        },ok->{if(ok)people.publishGuild(preview.target,preview.generation,null);});
    }
    public enum Closure { READY, MEMBERS, STOCK, UNVERIFIED }
    private Closure closure(Connection c,Guild guild)throws SQLException{
        var rows=roster(c,guild);
        if(rows.isEmpty())return Closure.UNVERIFIED;
        if(rows.size()>1)return Closure.MEMBERS;
        return GuildVault.contents(c,guild).isEmpty()?Closure.READY:Closure.STOCK;
    }
    public CompletableFuture<Closure> inspectClosure(Member m,Guild guild){
        if(guild==null || !guild.leads(m) || !live(m))return CompletableFuture.completedFuture(Closure.UNVERIFIED);
        return db.forGeneration(m.id(),m.generation(),c->
                authorizes(c,m,guild)?closure(c,guild):Closure.UNVERIFIED);
    }
    public CompletableFuture<Boolean> leave(Member m){
        return leave(m,parse(people.getCached(m.id()).map(CharacterData::getGuildId).orElse(null)));
    }
    public CompletableFuture<Boolean> leave(Member m,Guild guild){
        if(guild==null || !live(m))return CompletableFuture.completedFuture(false);
        return change(m,guild.key(),null,c->{
            if(guild.leads(m))return closure(c,guild)==Closure.READY;
            return !roster(c,guild).isEmpty();
        });
    }
    private CompletableFuture<Boolean> change(Member m,String old,String next,DatabaseManager.SqlFunction<Connection,Boolean> allowed){
        return ValtheraLoot.atomic(db,m.id(),m.generation(),c->{
            var row=repo.findByUuid(c,m.id()).orElse(null);
            if(!CharacterManager.dawnwatchEligible(row,m.generation()) || !Objects.equals(old,row.getGuildId())
                    || !allowed.apply(c) || !live(m))return false;
            try(var s=c.prepareStatement("UPDATE players SET guild_id=? WHERE uuid=? AND guild_id IS ? AND ashen_expected(uuid)=?")){
                s.setString(1,next);s.setString(2,m.id().toString());s.setString(3,old);s.setLong(4,m.generation());
                return s.executeUpdate()==1;
            }
        },ok->{if(ok)people.publishGuild(m.id(),m.generation(),next);});
    }
    public CompletableFuture<List<String>> list(Member m){
        return db.forGeneration(m.id(),m.generation(),c->{
            var row=repo.findByUuid(c,m.id()).orElseThrow();
            Guild guild=parse(row.getGuildId());
            return !live(m)||row.generation()!=m.generation()||guild==null?List.of():roster(c,guild);
        });
    }
    boolean authorizes(Connection c,Member m,Guild guild)throws SQLException{
        var row=repo.findByUuid(c,m.id()).orElse(null);
        return live(m) && CharacterManager.dawnwatchEligible(row,m.generation()) && guild.key().equals(row.getGuildId());
    }
    public record Contribution(int members,long points){}
    public record Reputation(int members,int unpledged,Map<Faction,Contribution> factions){}

    /** The open roster cursor keeps all member reads on one SQLite snapshot. */
    public CompletableFuture<Reputation> reputation(Member viewer,Guild guild){
        return db.supplyAsync(c->{
            if(!live(viewer)||guild==null||db.requiresReconciliation()||!GenerationFence.enabled(c))
                throw new SQLException("Guild unavailable");
            var rep=new FactionReputation(db);
            long day=rep.snapshotDay();
            var totals=new EnumMap<Faction,Contribution>(Faction.class);
            int members=0,unpledged=0;
            boolean founder=false,authorized=false;
            try(var s=c.prepareStatement("""
                SELECT p.uuid,g.generation_id FROM players p LEFT JOIN character_generations g
                ON g.uuid=p.uuid WHERE p.guild_id=? LIMIT 31
                """)){
                s.setString(1,guild.key());
                try(var rows=s.executeQuery()){
                    while(rows.next()){
                        UUID id=UUID.fromString(rows.getString(1));
                        if(members==0){
                            try(var scope=GenerationFence.bind(c,viewer.id(),viewer.generation())){
                                if(!authorizes(c,viewer,guild))throw new SQLException("Not a current guild member");
                            }
                        }
                        long gen=rows.getLong(2);
                        if(++members>30||gen<=0)throw new SQLException("Invalid guild roster");
                        founder|=id.equals(guild.founder())&&gen==guild.generation();
                        if(id.equals(viewer.id())){
                            if(gen!=viewer.generation())throw new SQLException("Stale viewer");
                            authorized=true;
                        }
                        try(var scope=GenerationFence.bind(c,id,gen)){
                            var standing=rep.standing(c,id,gen,day);
                            if(standing.faction()==null){unpledged++;continue;}
                            totals.merge(standing.faction(),new Contribution(1,standing.points()),
                                (a,b)->new Contribution(a.members()+1,Math.addExact(a.points(),b.points())));
                        }
                    }
                }
            }
            if(!founder||!authorized||!live(viewer))throw new SQLException("Membership changed");
            return new Reputation(members,unpledged,Map.copyOf(totals));
        });
    }
    public GuildVault vault(){return new GuildVault(db,this);}
    private List<String> roster(Connection c,Guild guild)throws SQLException{
        var names=new ArrayList<String>();
        boolean founder=false;
        try(var s=c.prepareStatement("""
            SELECT p.uuid,g.generation_id,p.username FROM players p JOIN character_generations g
            ON p.uuid=g.uuid WHERE p.guild_id=? ORDER BY p.username,p.uuid
            """)){
            s.setString(1,guild.key());
            try(var r=s.executeQuery()){
                while(r.next()){
                    if(r.getString(1).equals(guild.founder().toString()) && r.getLong(2)==guild.generation()){
                        names.addFirst("★ "+r.getString(3));founder=true;
                    }else names.add(r.getString(3));
                }
            }
        }
        return founder?List.copyOf(names):List.of();
    }
}
