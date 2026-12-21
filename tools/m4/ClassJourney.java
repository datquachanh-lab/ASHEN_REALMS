package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.config.SkillConfigLoader;
import com.ashenrealms.rpg.crafting.*;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.skills.*;
import com.ashenrealms.rpg.stats.*;
import java.nio.file.*;
import java.io.*;
import java.util.*;
import java.util.logging.Logger;

/** Single-target slot 1 only. Equipment, stat sheets and RNG are isolated in memory. */
public final class ClassJourney extends ArmorJourney {
    record Gear(int floor,int level,int weapon,int chest,int legs,int helmet,int boots){}
    record Sheet(double power,double scale,double chance,double cadence){}
    record Target(Gear gear,String id,int level){}
    record Duel(int hp,double normal,double critical,double chance,int cadence){}
    static final Logger LOG=Logger.getAnonymousLogger();
    static final UUID ID=EntryRisk.ID;
    static final class Scenario {
        final PlayerClass job;
        final SkillDefinition skill;
        final String weapon;
        final StatManager stats;
        final EquipmentManager equipment;
        final WeaponPowerBridge bridge;
        final DamageCalculator calc=new DamageCalculator();
        final Map<Gear,Sheet> sheets=new HashMap<>();
        final Map<Target,Duel> duels=new HashMap<>();
        Scenario(PlayerClass job,String weapon)throws Exception{
            this.job=job;
            this.weapon=weapon;
            skill=SkillConfigLoader.load(EntryRisk.config("skills")).get("basic_"+job.getId());
            if(skill.hits()!=1||skill.slot()!=1||!skill.phases().getFirst().canCrit())throw new AssertionError();
            stats=new StatManager(StatConfig.fromConfig(EntryRisk.config("stats"),LOG),
                RaceModifierRegistry.fromConfig(EntryRisk.config("races"),LOG),ClassModifierRegistry.fromConfig(EntryRisk.config("classes"),LOG));
            var registry=ItemConfigLoader.loadFromPaths(EntryRisk.CONFIG.resolve("items.yml"),EntryRisk.CONFIG.resolve("runes.yml"));
            equipment=new EquipmentManager(registry);
            equipment.bindGeneration(id->ID.equals(id)?1:0);
            bridge=new WeaponPowerBridge(equipment,registry);
            stats.registerProvider(new EquipmentStatProvider(equipment));
        }
        Sheet sheet(Gear g){
            var hero=CharacterData.createNew(ID,"FarmPreview",Race.HUMAN,g.floor,1L).withIdentity(1,null);
            hero.setLevel(g.level);
            hero.setPlayerClass(job);
            int[] levels={g.chest,g.legs,g.helmet,g.boots,g.weapon};
            for(int i=0;i<levels.length;i++){
                var slot=EntryRisk.SLOTS[i];
                if(levels[i]==0){equipment.unequip(ID,slot);continue;}
                var name=i==4?weapon:"armor_ashen_"+slot.name().toLowerCase(Locale.ROOT);
                var template=equipment.getRegistry().requireTemplate(name);
                equipment.equip(hero,slot,ItemInstance.createNew(new UUID(i+1,levels[i]),ID,template,Rarity.COMMON)
                        .issuedFor(1).withTier(Tier.fromValue(levels[i])));
            }
            var sheet=stats.calculateSnapshotOnly(hero);
            var life=new SkillPorts.Life(new SessionKey(ID,1),1,new UUID(1,g.floor));
            var actor=new SkillPorts.Actor(life,job.getId(),"human",g.level,0,sheet.getMaxResource(com.ashenrealms.rpg.resources.ResourceType.HP),0,Map.of(),1);
            var result=bridge.resolve(actor,skill);
            if(!result.allowed()||result.state()!=(g.weapon==0?WeaponPowerBridge.WeaponState.UNEQUIPPED:WeaponPowerBridge.WeaponState.EQUIPPED_VALID))throw new AssertionError(result);
            return new Sheet(result.weaponPower(),sheet.getFinal(StatType.valueOf(skill.scalingStat())),
                    RaceModifierResolver.critChance(sheet.getFinal(StatType.CRIT),false,0),BasicAttackRules.cadence(skill,sheet.getFinal(StatType.AGI)));
        }
        Duel duel(Target t,Valthera.Mob m){
            var s=sheets.computeIfAbsent(t.gear,this::sheet);
            var type=skill.element().equals("PHYSICAL")?DamageType.PHYSICAL:DamageType.MAGICAL;
            var input=new DamageInput(type,new DamageInput.Power(s.power,s.scale,skill.multiplier()),
                    new DamageInput.Armor(m.defense(),m.resistance(),0,0),new DamageInput.Element(0,0),
                    new DamageInput.Critical(true,s.chance,RaceModifierResolver.critMultiplier("human"),0),
                    List.of(),List.of(),false,false,false);
            double d=calc.calculate(input,Math.nextDown(1d)).finalDamage(),crit=calc.calculate(input,0).finalDamage();
            if(!(s.chance>0&&s.chance<100&&crit>d&&d>=1))throw new AssertionError();
            return new Duel(m.hp(),d,crit,s.chance/100,(int)Math.ceil(s.cadence*20));
        }
    }
    final Scenario scenario;
    Random damage;
    int miniKills,guardianKills;
    @Override void encounter(String id,Valthera.Point point,boolean mini,boolean guardian){
        if(mini)miniKills++;
        if(guardian)guardianKills++;
        super.encounter(id,point,mini,guardian);
    }
    HuntPace.Clock clock;
    int swings,critical,normal,elite,unarmed,normalTicks,eliteTicks;
    ClassJourney(TowerJourney tower,CraftingRecipe[] recipes,int mode,int seed,Scenario scenario){
        super(tower,recipes,mode,seed);
        this.scenario=scenario;
    }
    void begin(int f){
        miniKills=guardianKills=0;
        swings=critical=normal=elite=unarmed=normalTicks=eliteTicks=0;
        clock=new HuntPace.Clock(tower.rules,8791L+sample*10L+f);
        damage=new Random(1728163L+sample*10L+f);
    }
    @Override void observeHunt(Valthera.Mob m,int lvl){
        var key=new Target(new Gear(floor.q().floor(),level,tier,tiers[0],tiers[1],tiers[2],tiers[3]),m.id(),lvl);
        Duel d=scenario.duels.computeIfAbsent(key,t->scenario.duel(t,floor.atlas().huntStats(m,lvl)));
        double left=d.hp;
        int ticks=0;
        while(left>0){
            boolean crit=damage.nextDouble()<d.chance;
            if(crit)critical++;
            left-=crit?d.critical:d.normal;
            ticks+=d.cadence;
            swings++;
        }
        if(tier==0)unarmed++;
        if(m.tier()==Valthera.Tier.NORMAL){normal++;normalTicks+=ticks;}
        else if(m.tier()==Valthera.Tier.ELITE){elite++;eliteTicks+=ticks;}
        else throw new AssertionError();
        clock.fight(ticks);
    }
    public static void main(String[] args)throws Exception{
        var registry=CraftingConfigLoader.loadRecipes(EntryRisk.CONFIG.resolve("recipes.yml"));
        var recipes=List.of("chestplate","leggings","helmet","boots").stream()
                .map(id->registry.findByTemplateId("armor_ashen_"+id).orElseThrow()).toArray(CraftingRecipe[]::new);
        try(var out=new PrintWriter(args[0],java.nio.charset.StandardCharsets.UTF_8);
            var sink=new PrintWriter(Writer.nullWriter())){
            out.println("job policy sample floor start end count ordinary elite unarmed swings crit ticks busy wait normalTicks eliteTicks armor armorWait minis guardians".replace(' ','\t'));
            for(var job:PlayerClass.values()){
                var weapon="wpn_"+job.getId()+"_"+switch(job){
                    case VANGUARD->"greatsword";case ARCANIST->"staff";case RANGER->"longbow";case WARDEN->"tower_mace";};
                var scenario=new Scenario(job,weapon);
                var tower=new TowerJourney(Path.of(args[1]),weapon);
                for(int mode=0;mode<2;mode++)for(int seed=0;seed<100;seed++){
                    var run=new ClassJourney(tower,recipes,mode,seed,scenario);
                    for(int f=1;f<=7;f++){
                        int start=run.level;
                        run.begin(f);
                        run.travel(sink,f);
                        if(run.guardianKills!=1||run.miniKills!=run.floor.q().objectives().get(2).required())throw new AssertionError();
                        var c=run.clock;
                        out.println(String.join("\t",List.of(job,mode,seed,f,start,run.level,run.count,run.normal,run.elite,run.unarmed,
                            run.swings,run.critical,c.now,c.busy,c.wait,run.normalTicks,run.eliteTicks,run.atExit,run.waits,run.miniKills,run.guardianKills)
                            .stream().map(Object::toString).toList()));
                    }
                    if(run.tier!=7||Arrays.stream(run.tiers).anyMatch(t->t!=7)||run.level!=50)throw new AssertionError();
                }
            }
            if(out.checkError())throw new IOException();
        }
    }
}
