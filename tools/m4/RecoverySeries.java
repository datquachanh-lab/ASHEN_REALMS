package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.database.*;
import com.ashenrealms.rpg.items.ItemConfigLoader;
import com.ashenrealms.rpg.listeners.RecoveryDriver;
import com.ashenrealms.rpg.resources.*;
import com.ashenrealms.rpg.stats.*;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.Valthera;
import java.io.*;
import java.nio.file.*;
import java.util.Locale;

public final class RecoverySeries extends ComboTrial {
    static DatabaseManager db;
    static final CharacterRepository players=new CharacterRepository();
    static ResourceManager freshResources(){
        return new ResourceManager(ResourceMaxChangePolicy.CLAMP_CURRENT,db,new ResourceRepository(),LOG);
    }
    RecoveryDriver recovery;
    boolean enabled;
    int pause;
    double mpGain,staGain;
    @Override void admit(CharacterData hero,CharacterStats sheet){
        resources.remove(owner.id());
        var row=CharacterData.createNew(owner.id(),"FarmTrial",hero.getRace(),1,1);
        row.setLevel(hero.getLevel());
        row.setPlayerClass(hero.getPlayerClass());
        check(db.forCharacter(owner.id(),c->players.insert(c,row)).join(),"create");
        check(db.generation(owner.id())==1,"generation");
        long epoch=owner.session().sessionEpoch();
        var gate=resources.beginCustody(owner.id(),1,epoch);
        var deferred=db.forGeneration(owner.id(),1,c->resources.readCustody(c,gate)).join();
        check(deferred.stored()==null&&resources.completeCustody(deferred,epoch,sheet),"custody");
        check(resources.recoveryPools(owner.id(),1,epoch).isPresent(),"resource admission");
        if(!enabled)return;
        recovery=new RecoveryDriver(resources,life,bridge,owner);
        hits.observe(r->{
            if(r.landed()&&!r.parried()&&owner.id().equals(r.sourceId())&&(r.appliedHp()>0||r.appliedPoise()>0))recovery.damage();
        });
        recovery.advance(now);
    }
    @Override void step(double seconds){
        super.step(seconds);
        if(!enabled)return;
        double mp=pool(owner,ResourceType.MP),sta=pool(owner,ResourceType.STA);
        boolean heldMp=bridge.reserved(owner,ResourceType.MP),heldSta=bridge.reserved(owner,ResourceType.STA);
        recovery.advance(now);
        double dm=pool(owner,ResourceType.MP)-mp,ds=pool(owner,ResourceType.STA)-sta;
        check(dm>=0&&ds>=0&&(!heldMp||dm==0)&&(!heldSta||ds==0),"gain crossed hold");
        mpGain+=dm;staGain+=ds;
    }
    @Override void interval(){
        for(int i=0;i<pause;i++)step(.05);
    }
    public static void main(String[] args)throws Exception{
        var dir=Path.of(args[1]);
        var dbFile=Path.of(args[0]+".db");
        check(!Files.exists(dbFile)&&dbFile.getParent().getFileName().toString().startsWith("recovery_"),"sandbox only");
        var rules=new Rules(StatConfig.fromConfig(read("stats"),LOG),RaceModifierRegistry.fromConfig(read("races"),LOG),
            ClassModifierRegistry.fromConfig(read("classes"),LOG),ItemConfigLoader.loadFromPaths(CFG.resolve("items.yml"),CFG.resolve("runes.yml")));
        var first=Valthera.load(dir.resolve("valthera-layout.yml"));
        var book=TowerBestiary.load();
        db=new DatabaseManager(dbFile.toFile(),DatabaseManager.identityMigrations(),LOG);
        db.initialize();
        try(var out=new PrintWriter(args[0],java.nio.charset.StandardCharsets.UTF_8);
            var sink=new PrintWriter(Writer.nullWriter())){
            out.println("enabled\tpause\tmpGain\tstaGain\tjob\tfloor\tlevel\trank\tmob\thp\ttargets\tmode\tseed\tticks\tcasts\treports\tbasic\textra\tmp\tmpCost\tmpEnd\tsta\tstaCost\tstaEnd\tslots\twave");
            for(int f=1;f<=7;f++){
                var atlas=f==1?first.atlas():HuntingAtlas.upper(f,dir);
                var id=atlas.zones().get(4).normal().getFirst();
                var base=f==1?first.registry().get(id):book.require(TowerPortal.FLOORS.get(f-1),id).mob();
                int level=atlas.high(4);
                var mob=atlas.huntStats(base,level);
                for(var job:PlayerClass.values())for(int mode=0;mode<3;mode++)for(int seed=0;seed<5;seed++)
                for(int pause:new int[]{300,40})for(boolean enabled:new boolean[]{false,true}){
                    var run=new RecoverySeries();
                    run.enabled=enabled;run.pause=pause;
                    var buffer=new StringWriter();
                    run.fight(sink,new PrintWriter(buffer),rules,job,f,level,mob,3,mode,seed);
                    for(String line:buffer.toString().lines().toList())
                        out.printf(Locale.ROOT,"%d\t%d\t%.6f\t%.6f\t%s%n",enabled?1:0,pause,run.mpGain,run.staGain,line);
                }
            }
            check(!out.checkError(),"output");
        }finally{db.shutdown();}
    }
}
