package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.skills.*;
import com.ashenrealms.rpg.stats.*;
import java.util.OptionalDouble;

/** Read-only pricing at menu open. AGI belongs to the confirmed stat snapshot only. */
public final class SkillReadout {
    private final int level;
    private final double classMp;
    private final OptionalDouble agility;

    public SkillReadout(CharacterData data, StatManager stats, boolean admitted) {
        level = data.getLevel();
        classMp = SkillCostCalculator.baseClassMaxMp(data.getUuid(), data.getPlayerClass(),
                level, stats.getStatConfig(), stats.getClassModifiers());
        agility = admitted ? stats.getStats(data.getUuid())
                .filter(s -> data.getUuid().equals(s.getOwnerUuid()))
                .map(s -> OptionalDouble.of(s.getFinal(StatType.AGI))).orElseGet(OptionalDouble::empty)
                : OptionalDouble.empty();
    }

    public String cost(SkillDefinition skill) {
        long price = SkillCostCalculator.quote(skill, level, classMp).amount();
        return price == 0 ? "Không tốn tài nguyên"
                : "Chi phí cấp " + level + "  " + price + " " + skill.resource();
    }

    public String cadence(SkillDefinition basic) {
        if (agility.isEmpty()) return PlayerJournal.timing(basic);
        double interval = BasicAttackRules.cadence(basic, agility.getAsDouble());
        return "Nhịp đánh  " + PlayerJournal.number(interval) + " giây • theo AGI";
    }
}
