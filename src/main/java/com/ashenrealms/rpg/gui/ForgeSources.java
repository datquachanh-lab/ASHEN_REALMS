package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.crafting.EnhancementConfig;
import com.ashenrealms.rpg.items.*;
import java.util.*;

/** Read-only hints. The encounter table, wallet and crafting engine remain authoritative. */
public final class ForgeSources {
    private ForgeSources(){}
    public static Tier dropTier(int floor){
        if(floor<1 || floor>7)throw new IllegalArgumentException("floor");
        return Tier.fromKey("T"+Math.min(floor,6)).orElseThrow();
    }
    public static List<String> supplies(ItemRegistry items,int floor){
        if(items==null || floor<1 || floor>7)return List.of();
        var result=new ArrayList<String>();
        items.getMaterials().values().stream().filter(m->m.floor()==floor)
                .sorted(Comparator.comparing(MaterialDefinition::id)).forEach(m->result.add(m.displayName()));
        items.findStone(dropTier(floor)).ifPresent(stone->result.add("Đá nâng cấp "+stone.tier()));
        return List.copyOf(result);
    }
    static String location(int floor){
        for(var gate:TowerDirectory.Gate.values())if(gate.number()==floor&&floor<=7)
            return "Tầng "+floor+" · "+gate.name;
        return "Tầng "+floor;
    }
    public static Optional<Tier> huntStone(ItemRegistry items,String id){
        if(items==null||id==null||!id.matches("stone_t[1-6]"))return Optional.empty();
        return items.findStoneById(id).filter(s->id.equals("stone_t"+s.tier().getValue()))
                .map(EnhancementStoneDefinition::tier);
    }
    public static String stoneSource(Tier t){
        var locations=new ArrayList<String>();
        for(int floor=1;floor<=7;floor++)if(dropTier(floor)==t)locations.add(location(floor));
        return locations.isEmpty()?"Chỉ ghép đá":"Săn quái · "+String.join(" / ",locations);
    }
    static List<String> fusionAdvice(Tier from,EnhancementConfig config){
        Tier dest=from.next().orElseThrow();
        var lines=new ArrayList<String>();
        lines.add(stoneSource(from));
        if(config.getTierUpgrades().values().stream().noneMatch(r->r.stoneTier()==dest)){
            lines.add("Đá "+dest+" chưa dùng để nâng trang bị.");
            config.findUpgradeRule(from).ifPresent(rule->lines.add("Nâng "+from+" → "+rule.toTier()
                    +" cần "+rule.stoneCost()+" đá "+rule.stoneTier()+"."));
        }
        return List.copyOf(lines);
    }
}
