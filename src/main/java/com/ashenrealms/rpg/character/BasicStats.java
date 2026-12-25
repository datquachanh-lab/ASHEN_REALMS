package com.ashenrealms.rpg.character;

import com.ashenrealms.rpg.race.Race;

/**
 * Snapshot of the 9 core RPG attributes and 4 combat resources defined in MASTER_BLUEPRINT.md (Phần II.1),
 * applying racial passive modifiers defined in Phần II.6.
 */
public record BasicStats(
        int str,
        int intel,
        int vit,
        int agi,
        int dex,
        int wis,
        int def,
        int crit,
        int res,
        int maxHp,
        int maxMp,
        int maxSta,
        int poise
) {

    /**
     * Computes basic Milestone 1 stats for a character using base values and racial passives.
     *
     * @param data   character snapshot (may be null-safe for race)
     * @param config progression/base stat configuration
     * @return computed {@link BasicStats}
     */
    public static BasicStats compute(CharacterData data, ProgressionRuleConfig config) {
        ProgressionRuleConfig cfg = config != null ? config : ProgressionRuleConfig.defaults();

        int str = cfg.baseStr();
        int intel = cfg.baseInt();
        int vit = cfg.baseVit();
        int agi = cfg.baseAgi();
        int dex = cfg.baseDex();
        int wis = cfg.baseWis();
        int def = cfg.baseDef();
        int crit = cfg.baseCrit();
        int res = cfg.baseRes();
        int maxHp = cfg.baseHp();
        int maxMp = cfg.baseMp();
        int maxSta = cfg.baseSta();
        int poise = cfg.basePoise();

        Race race = data != null ? data.getRace() : null;
        if (race != null) {
            switch (race) {
                case HUMAN -> {
                    // +3% chỉ số phụ
                    def = scale(def, 1.03);
                    crit = scale(crit, 1.03);
                    res = scale(res, 1.03);
                }
                case HIGH_ELF -> {
                    // +5% Max MP, -2% Max HP
                    maxMp = scale(maxMp, 1.05);
                    maxHp = scale(maxHp, 0.98);
                }
                case DWARF -> {
                    // +5% DEF, giảm nhẹ tốc chạy
                    def = scale(def, 1.05);
                }
                case BEASTFOLK -> {
                    // +4% Tốc chạy, -2% DEF
                    def = scale(def, 0.98);
                }
                case SERAPHIM -> {
                    // +4% Kháng phép, -3% CRIT DMG
                    res = scale(res, 1.04);
                }
                case DRAKARI, UMBRAKIN -> {
                    // Racial passives affect Fire DMG / Frost RES or Dodge / Healing Received (Milestone 2 combat).
                }
            }
        }

        return new BasicStats(str, intel, vit, agi, dex, wis, def, crit, res, maxHp, maxMp, maxSta, poise);
    }

    private static int scale(int base, double factor) {
        return (int) Math.round(base * factor);
    }
}
