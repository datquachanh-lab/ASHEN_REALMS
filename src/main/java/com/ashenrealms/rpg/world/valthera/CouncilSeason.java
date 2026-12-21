package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.database.GenerationFence;
import com.ashenrealms.rpg.world.valthera.EternalCouncil.Ending;
import java.sql.SQLException;
import java.util.*;
import java.util.concurrent.CompletableFuture;

/** One verified outcome for this plugin lifecycle. Only the DB worker publishes a winner. */
public final class CouncilSeason {
    private final DatabaseManager db;
    private final EternalCouncil.Cycle cycle;
    private final Set<Ending> enabled;
    private volatile Ending winner;

    public CouncilSeason(DatabaseManager db,EternalCouncil.Cycle cycle,Set<Ending> enabled){
        this.db=Objects.requireNonNull(db);
        this.cycle=Objects.requireNonNull(cycle);
        this.enabled=Set.copyOf(enabled);
    }

    public boolean enabled(Ending ending){return enabled.contains(ending);}
    EternalCouncil.Cycle cycle(){return cycle;}
    public boolean active(Ending ending){
        return ending!=null && winner==ending && enabled.contains(ending) && !db.requiresReconciliation();
    }

    /** Ballot returned by the journal is scoped to the querying character generation. */
    public Optional<String> title(EternalCouncil.Result result){
        return active(Ending.DIVINE_ASCENSION) && result.winner()==Ending.DIVINE_ASCENSION
                && result.vote()==Ending.DIVINE_ASCENSION ? Optional.of("Người Kế Thừa Thần Lực") : Optional.empty();
    }

    public CompletableFuture<Ending> refresh(){
        return db.supplyAsync(c->{
            winner=null;
            if(!c.getAutoCommit() || db.requiresReconciliation() || !GenerationFence.enabled(c))
                throw new SQLException("Council unavailable");
            var result=EternalCouncil.outcome(c,cycle);
            if(result!=null && enabled.contains(result))winner=result;
            return winner;
        });
    }
}
