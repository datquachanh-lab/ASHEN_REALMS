package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.crafting.EnhancementConfig;
import com.ashenrealms.rpg.database.CraftingBalances;
import com.ashenrealms.rpg.items.ItemInstance;
import com.ashenrealms.rpg.items.Tier;
import com.ashenrealms.rpg.world.valthera.ValtheraJournal.ForgeBudget;
import net.kyori.adventure.text.Component;

import java.util.*;
import static net.kyori.adventure.text.format.NamedTextColor.*;

/** Selected-tier advisory only. No reservation or change to fusion eligibility. */
public final class FusionBudget {
    private FusionBudget() {}

    private static List<ItemInstance> usable(UUID owner,long generation,Collection<ItemInstance> worn) {
        var seen=new HashSet<UUID>();
        return worn.stream().filter(i->i.isOwnedBy(owner) && i.generation()==generation && !i.isBroken()
                && seen.add(i.instanceId())).toList();
    }

    /** Reserves one attempt at this floor's transition, including items still below that tier. */
    public static List<String> departure(int floor,UUID owner,long generation,Collection<ItemInstance> worn,
                                         ForgeBudget budget) {
        if(floor<1 || floor>=7 || generation<=0 || budget==null)return List.of();
        var rule=budget.rule();
        var tier=rule.stoneTier();
        if(tier!=ForgeSources.dropTier(floor) || rule.fromTier().getValue()!=floor)return List.of();
        int now=0,later=0;
        for(var item:usable(owner,generation,worn)){
            if(item.tier()==rule.fromTier())now++;
            else if(item.tier().getValue()<floor)later++;
        }
        int pieces=now+later;
        if(pieces==0 || rule.stoneCost()>Long.MAX_VALUE/pieces)return List.of();
        long need=pieces*rule.stoneCost();
        long missing=Math.max(0,need-budget.stones());
        var lines=new ArrayList<String>();
        lines.add("§6Đá "+tier+" §f· Ví "+budget.stones()+"/"+need+" §7· Thử nâng "+rule.fromTier()+" → "+rule.toTier()
                +" một lần cho mỗi món ("+pieces+").");
        if(later>0)lines.add("§7Trong đó "+later+" món cần nâng các bậc trước.");
        if(missing>0){
            lines.add("§eThiếu "+missing+" đá "+tier+". §b/ashen hunt → Tìm đá");
            lines.add(floor==6?"§7Aetherion cũng có đá T6.":"§7Khi vượt cấp quái, tỉ lệ rơi giảm.");
        }else lines.add("§aĐủ đá cho lượt thử này. §7Giữ lại "+need+" viên trước khi ghép.");
        return List.copyOf(lines);
    }

    static List<Component> describe(UUID owner, long generation, Collection<ItemInstance> worn,
                                    Tier tier, EnhancementConfig config, CraftingBalances balance) {
        if (balance == null || tier.isMax() || generation <= 0) return List.of();
        var fusion = config.getStoneFusion();
        var lines = new ArrayList<Component>();
        long have = balance.first();
        var dest = tier.next().orElseThrow();
        lines.add(Component.text("Trong ví • "+tier+" ×"+have+" · "+dest+" ×"+balance.second(), WHITE));
        long reserve = 0;
        int count = 0;
        for (var item : usable(owner,generation,worn)) {
            var rule = config.findUpgradeRule(item.tier()).orElse(null);
            if (rule == null || rule.stoneTier()!=tier) continue;
            count++;
            reserve = Math.addExact(reserve,rule.stoneCost());
        }
        boolean shortGold = balance.gold()<fusion.goldCost();
        if (shortGold)
            lines.add(Component.text("Thiếu "+(fusion.goldCost()-balance.gold())+" vàng để ghép.", RED));
        if (reserve>0) {
            lines.add(Component.text("Đang dùng "+count+" món cần đá "+tier+".", YELLOW));
            lines.add(Component.text("Giữ "+reserve+" đá để thử nâng mỗi món 1 lần.", YELLOW));
        }
        if (have<fusion.ratio()) {
            lines.add(Component.text("Thiếu "+(fusion.ratio()-have)+" đá "+tier+" để ghép.", RED));
        } else if (!shortGold) {
            long left = have-fusion.ratio();
            lines.add(Component.text("Sau ghép còn "+left+" đá "+tier+".", WHITE));
            if (left<reserve)
                lines.add(Component.text("Sẽ thiếu "+(reserve-left)+" đá "+tier+" để nâng.", RED));
        }
        if (have<fusion.ratio() || have-fusion.ratio()<reserve)
            lines.add(Component.text("/ashen hunt → Tìm đá tại tầng nguồn", AQUA));
        return List.copyOf(lines);
    }
}
