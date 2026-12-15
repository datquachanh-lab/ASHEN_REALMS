package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.resources.*;
import com.ashenrealms.rpg.stats.*;
import java.nio.file.Path;
import java.util.UUID;

public final class DeadJoinFixture implements AutoCloseable {
    private final GenerationIdentityTest f=new GenerationIdentityTest();
    public final UUID id=f.u;
    public final ResourceManager resources;
    public final CharacterStats stats;

    public DeadJoinFixture(Path dir,int hp) throws Exception {
        f.dir=dir;
        f.open();
        var row=f.fresh(id);
        if(!f.db.forCharacter(id,c->f.players.insert(c,row)).join())throw new AssertionError();
        var repo=new ResourceRepository();
        f.db.forGeneration(id,1,c->{
            repo.upsert(c,new StoredResources(id,hp,20,20,20,54321,1));
            return null;
        }).join();
        resources=new ResourceManager(ResourceMaxChangePolicy.CLAMP_CURRENT,f.db,repo,f.logger);
        stats=new StatManager(null,null,null).recalculate(row,14);
    }
    public ResourceManager.Deferred read(ResourceManager.Custody gate){
        return f.db.forGeneration(id,1,c->resources.readCustody(c,gate)).join();
    }
    public void close(){f.close();}
}
