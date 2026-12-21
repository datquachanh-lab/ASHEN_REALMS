package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.stats.*;
import com.ashenrealms.rpg.world.TowerBestiary;
import org.bukkit.configuration.file.YamlConfiguration;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.logging.Logger;

/** Local what-if projections only. No player storage, RNG, server, or combat events. */
public final class EntryRisk {
    static final Path CONFIG=Path.of("src/main/resources/config");
    static final UUID ID=new UUID(0,67);
    static final EquipmentSlot[] SLOTS={EquipmentSlot.CHESTPLATE,EquipmentSlot.LEGGINGS,EquipmentSlot.HELMET,EquipmentSlot.BOOTS,EquipmentSlot.WEAPON};
    static YamlConfiguration config(String name)throws Exception {
        var y=new YamlConfiguration();
        y.load(CONFIG.resolve(name+".yml").toFile());
        return y;
    }
    public static void main(String[] args)throws Exception{
        Locale.setDefault(Locale.ROOT);
        var log=Logger.getAnonymousLogger();
        var stats=new StatManager(StatConfig.fromConfig(config("stats"),log),RaceModifierRegistry.fromConfig(config("races"),log),
                ClassModifierRegistry.fromConfig(config("classes"),log));
        var registry=ItemConfigLoader.loadFromPaths(CONFIG.resolve("items.yml"),CONFIG.resolve("runes.yml"));
        var equipment=new EquipmentManager(registry);
        equipment.bindGeneration(id->ID.equals(id)?1:0);
        var basic=com.ashenrealms.rpg.config.SkillConfigLoader.load(config("skills")).get("basic_vanguard");
        if(basic.hits()!=1||basic.slot()!=1||!basic.element().equals("PHYSICAL")||!basic.scalingStat().equals("STR"))throw new AssertionError();
        double power=registry.requireTemplate("wpn_vanguard_greatsword").scaledWeaponPower(Tier.T7,Rarity.COMMON);
        stats.registerProvider(new EquipmentStatProvider(equipment));
        var book=TowerBestiary.load();
        var floor=new Frontier(book,7,Path.of(args[1]));
        var atlas=floor.atlas();
        if(!atlas.terrainV4())throw new AssertionError();
        var calc=new DamageCalculator();
        try(var out=Files.newBufferedWriter(Path.of(args[0]))){
            out.write("race\tmask\thp\tdef\tres\tzone\tmob\trank\tmobLevel\tmobHp\tbase\tmove\thits\tscale\ttype\tdirect\tpower\tstr\tmultiplier\tmobDef\tprimary\tagi\tcadence\n");
            for(var race:Race.values()){
                var hero=CharacterData.createNew(ID,"RiskPreview",race,7,1L).withIdentity(1,null);
                hero.setLevel(45);
                hero.setPlayerClass(PlayerClass.VANGUARD);
                for(int mask=0;mask<16;mask++){
                    var slots=new EnumMap<EquipmentSlot,ItemInstance>(EquipmentSlot.class);
                    for(int k=0;k<SLOTS.length;k++){
                        var slot=SLOTS[k];
                        var name=k==4?"wpn_vanguard_greatsword":"armor_ashen_"+slot.name().toLowerCase(Locale.ROOT);
                        var template=registry.findTemplate(name).orElseThrow();
                        var tier=k==4||(mask&(1<<k))!=0?Tier.T7:Tier.T6;
                        slots.put(slot,ItemInstance.createNew(new UUID(0,100+k),ID,template,Rarity.COMMON).issuedFor(1).withTier(tier));
                        equipment.validateEquip(hero,slot,slots.get(slot));
                    }
                    var sheet=equipment.previewWithLoadout(hero,new EquipmentLoadout(ID,0,slots),stats);
                    if(!equipment.getEffectiveLoadout(ID).isEmpty()||stats.getStats(ID).isPresent())throw new AssertionError();
                    double hp=sheet.getMaxResource(ResourceType.HP),def=sheet.getFinal(StatType.DEF),res=sheet.getFinal(StatType.RES);
                    for(int i=0;i<2;i++){
                        var z=atlas.zones().get(i);
                        var ids=new ArrayList<>(z.normal());
                        ids.add(z.elite());
                        for(String id:ids){
                            var mob=book.require(floor.worldName(),id).mob();
                            int lo=Math.max(mob.minLevel(),atlas.low(i)),hi=Math.min(mob.maxLevel(),atlas.high(i));
                            var type=id.endsWith("_cultist")?DamageType.MAGICAL:DamageType.PHYSICAL;
                            for(int lvl=lo;lvl<=hi;lvl++){
                                var spec=atlas.huntStats(mob,lvl);
                                double str=sheet.getFinal(StatType.STR);
                                var swing=new DamageInput(DamageType.PHYSICAL,new DamageInput.Power(power,str,basic.multiplier()),
                                        new DamageInput.Armor(spec.defense(),spec.resistance(),0,0),new DamageInput.Element(0,0),
                                        DamageInput.Critical.disabled(),List.of(),List.of(),false,false,false);
                                double agi=sheet.getFinal(StatType.AGI);
                                    double cadence=com.ashenrealms.rpg.skills.BasicAttackRules.cadence(basic,agi);
                                    double primary=calc.calculate(swing,0).finalDamage();
                                for(var move:floor.style(id).moves()){
                                    if(move.damage()==0)continue;
                                    int n=move.area().hits();
                                    var input=new DamageInput(type,new DamageInput.Power(spec.damage()*move.damage()/n,0,1),
                                            new DamageInput.Armor(def,res,0,0),new DamageInput.Element(0,0),
                                            DamageInput.Critical.disabled(),List.of(),List.of(),false,false,false);
                                    double direct=calc.calculate(input,0).finalDamage()*n;
                                    out.write(String.format("%s\t%d\t%.8f\t%.8f\t%.8f\t%d\t%s\t%s\t%d\t%d\t%d\t%s\t%d\t%.8f\t%s\t%.8f\t%.8f\t%.8f\t%.8f\t%.8f\t%.8f\t%.8f\t%.8f%n",
                                            race,mask,hp,def,res,i+1,id,mob.tier(),lvl,spec.hp(),spec.damage(),move.clip(),n,move.damage(),type,direct,
                                            power,str,basic.multiplier(),(double)spec.defense(),primary,agi,cadence));
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
