package com.ashenrealms.rpg.world.valthera;

import java.util.*;

/** A prefix of consecutive worlds. Never infer earlier passages from a destination alone. */
public record FrontierRoute(Sylvaris forest,Khazrund mines,List<Frontier> floors) {
    public FrontierRoute {
        Objects.requireNonNull(forest);
        Objects.requireNonNull(mines);
        floors=List.copyOf(floors);
        for(int i=0;i<floors.size();i++)
            if(floors.get(i).floor()!=4+i)throw new IllegalArgumentException("Non-consecutive world");
    }
    public Frontier world(String name){
        for(var f:floors)if(f.worldName().equals(name))return f;
        return null;
    }
    public Frontier species(String id){
        for(var f:floors)if(f.roaming(id)||f.mini(id)||f.guardian().id().equals(id))return f;
        return null;
    }
    public Frontier floor(int n){
        if(n<4 || n>=4+floors.size())throw new IllegalArgumentException("Inactive world");
        return floors.get(n-4);
    }
}
