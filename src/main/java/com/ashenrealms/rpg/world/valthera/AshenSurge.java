package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.database.DatabaseManager;
import static com.ashenrealms.rpg.world.valthera.EternalCouncil.Ending.SHATTERED_REBIRTH;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import java.util.random.RandomGenerator;

/** Loot view of the same committed season used by combat. */
public final class AshenSurge {
    private final CouncilSeason season;

    public AshenSurge(DatabaseManager db,EternalCouncil.Cycle cycle){
        this(new CouncilSeason(db,cycle,Set.of(SHATTERED_REBIRTH)));
    }
    public AshenSurge(CouncilSeason season){this.season=Objects.requireNonNull(season);}

    public boolean active(){return season.active(SHATTERED_REBIRTH);}

    public CompletableFuture<Boolean> refresh(){
        return season.refresh().thenApply(v->active());
    }

    /** Conditional second chance, only after an ordinary miss. Never increases a successful stack. */
    static Map<String,Integer> roll(Map<String,Integer> original,int floor,Valthera.Tier tier,
                                    double multiplier,RandomGenerator rng){
        if(floor<1 || floor>7 || !Double.isFinite(multiplier) || multiplier<0)
            throw new IllegalArgumentException("Invalid ash event");
        double chance=switch(tier){
            case NORMAL -> 0.02;
            case ELITE -> 0.05;
            default -> 0;
        };
        if(chance==0 || multiplier==0 || original.keySet().stream().anyMatch(k->k.startsWith("stone_"))
                || rng.nextDouble()>=chance*Math.min(1,multiplier))return original;
        var result=new LinkedHashMap<>(original);
        result.put("stone_t"+Math.min(6,floor),1);
        return Map.copyOf(result);
    }
}
