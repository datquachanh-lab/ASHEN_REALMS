package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.world.HuntingAtlas;
import com.ashenrealms.rpg.world.TowerBestiary;
import java.util.List;
import java.util.random.RandomGenerator;
import static com.ashenrealms.rpg.world.valthera.Valthera.*;

/** Each roster owns exactly one native world. Lairs and roaming districts never overlap. */
public sealed interface UpperHunts permits Sylvaris,Khazrund,Frontier {
    String worldName();
    ValtheraQuests quests();
    List<Giver> givers();
    HuntingAtlas.Floor atlas();
    HuntingAtlas.Site arena();
    boolean inArena(Point point);
    Mob guardian();
    String reinforcement();
    TowerBestiary book();
    HuntingAtlas.Zone zone(Point p);
    HuntingAtlas.Territory territory(Point p);
    List<Lair> lairs();
    int level(Mob mob,Point point,RandomGenerator rng);
    boolean mini(String id);
    boolean roaming(String id);
    ValtheraBehaviour style(String id);
    default boolean habitat(Point p){return territory(p)!=null || zone(p)!=null;}
    default boolean sameHabitat(Point a,Point b){
        var den=territory(a);
        return den!=null?den==territory(b):zone(a)!=null && zone(a)==zone(b);
    }
}
