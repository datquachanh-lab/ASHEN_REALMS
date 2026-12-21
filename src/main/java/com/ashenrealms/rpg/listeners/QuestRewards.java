package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.ValtheraJournal.RewardHistory;
import com.ashenrealms.rpg.world.valthera.ValtheraQuests.Reward;
import java.util.*;

final class QuestRewards {
    private QuestRewards(){}
    private static final Map<String,String> RELICS=Map.of(
            "solar_heart","Solar Heart","verdant_seed","Verdant Seed","tidal_crown","Tidal Crown",
            "ember_core","Ember Core","soul_prism","Soul Prism","moon_fragment","Moon Fragment",
            "celestial_sigil","Celestial Sigil");

    static String describe(int floor,Reward reward){
        var parts=new ArrayList<String>();
        parts.add("§e+"+reward.gold()+" vàng");
        new TreeMap<>(reward.stones()).forEach((id,n)->parts.add("§b+"+n+" "+
                (id.matches("stone_t[1-6]")?"đá T"+id.substring(7):id)));
        for(String proof:new TreeSet<>(reward.proofs())){
            if(proof.equals("challenge_key_world_0"+floor))parts.add("§6+ Chìa khóa thử thách");
            else if(proof.equals("floor_0"+floor+"_seal"))parts.add("§6+ Ấn "+TowerPortal.floorName(floor));
            else parts.add("§a+ "+RELICS.getOrDefault(proof,proof));
        }
        return String.join("  ",parts);
    }

    static List<String> lines(int floor,List<RewardHistory> history){
        if(history.isEmpty())return List.of("§eTầng này chưa mở sổ thưởng.");
        var lines=new ArrayList<String>();
        lines.add("§6Thưởng chính tuyến đã nhận §7· Không phải số dư hiện tại");
        for(var entry:history){
            var rewards=entry.rewards();
            String title="§6"+entry.floor()+" · "+TowerPortal.floorName(entry.floor())+" §f· "+rewards.size()+"/5";
            if(floor==0){
                long gold=rewards.stream().mapToLong(Reward::gold).sum();
                lines.add(title+" §e· "+gold+" vàng");
            }else{
                lines.add(title);
                for(int i=0;i<rewards.size();i++)
                    lines.add("§fBước "+(i+1)+" · "+describe(floor,rewards.get(i)));
                if(rewards.isEmpty())lines.add("§7Chưa có phần thưởng chính tuyến tại tầng này.");
            }
        }
        if(floor==0)lines.add("§b/ashen quest rewards <tầng> §7· Xem từng bước");
        return List.copyOf(lines);
    }
}
