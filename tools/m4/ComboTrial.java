package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.combat.CombatTarget.NonPlayerTarget;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.stats.*;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.Valthera;
import org.bukkit.configuration.file.YamlConfiguration;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.logging.Logger;

/** Offline, stationary contacts only. Core owns casts, resource holds, impacts and mob life. */
public class ComboTrial extends BridgeFixture {
    static final Path CFG=Path.of("src/main/resources/config");
    static final Logger LOG=Logger.getAnonymousLogger();
    static YamlConfiguration read(String name)throws Exception{
        var config=new YamlConfiguration();
        config.load(CFG.resolve(name+".yml").toFile());
        return config;
    }
    record Rules(StatConfig stats,RaceModifierRegistry races,ClassModifierRegistry classes,ItemRegistry items){}
    final List<NonPlayerTarget> all=new ArrayList<>();
    final List<CastArbiter.Token> used=new ArrayList<>();
    final Map<String,Integer> casts=new TreeMap<>();
    Random crit;
    @Override public double roll(){return crit.nextDouble();}
    static void check(boolean ok,String msg){if(!ok)throw new AssertionError(msg);}
    SkillPorts.Actor setup(Rules r,PlayerClass job,int f,int level){
        var hero=CharacterData.createNew(owner.id(),"Combo",Race.HUMAN,f,1L).withIdentity(1,null);
        hero.setLevel(level);
        hero.setPlayerClass(job);
        var eq=new EquipmentManager(r.items);
        eq.bindGeneration(id->id.equals(owner.id())?1:0);
        var sm=new StatManager(r.stats,r.races,r.classes);
        sm.registerProvider(new EquipmentStatProvider(eq));
        var weapon="wpn_"+job.getId()+"_"+switch(job){
            case VANGUARD->"greatsword";case ARCANIST->"staff";case RANGER->"longbow";case WARDEN->"tower_mace";};
        for(String name:List.of(weapon,"armor_ashen_helmet","armor_ashen_chestplate","armor_ashen_leggings","armor_ashen_boots")){
            var t=r.items.requireTemplate(name);
            var item=ItemInstance.createNew(new UUID(f,t.slot().ordinal()+1),owner.id(),t,Rarity.COMMON).issuedFor(1).withTier(Tier.fromValue(f));
            eq.equip(hero,t.slot(),item);
        }
        var sheet=sm.calculateSnapshotOnly(hero);
        admit(hero,sheet);
        Map<String,Double> values=new TreeMap<>();
        for(var stat:StatType.values())values.put(stat.name(),sheet.getFinal(stat));
        var actor=new SkillPorts.Actor(owner,job.getId(),"human",level,
            SkillCostCalculator.baseClassMaxMp(owner.id(),job,level,r.stats,r.classes),sheet.getMaxResource(ResourceType.HP),0,values,1);
        var weaponPower=new WeaponPowerBridge(eq,r.items);
        bridge.casts().setWeaponPowerBridge(weaponPower);
        check(weaponPower.resolve(actor,KitFixture.CATALOG.get("basic_"+job.getId())).state()==WeaponPowerBridge.WeaponState.EQUIPPED_VALID,"weapon");
        return actor;
    }
    boolean live(){return all.stream().anyMatch(registry::alive);}
    void admit(CharacterData hero,CharacterStats sheet){
        resources.remove(owner.id());
        resources.initializeOrSync(owner.id(),sheet);
    }
    void interval(){for(int i=0;i<300;i++)step(.05);}
    void fight(PrintWriter out,PrintWriter repeated,Rules rules,PlayerClass job,int f,int level,Valthera.Mob m,int n,int mode,int seed){
        var actor=setup(rules,job,f,level);
        crit=new Random(72113L+seed);
        range=1.4;
        int waves=n==3&&m.tier()==Valthera.Tier.NORMAL?5:1;
        for(int wave=1;wave<=waves;wave++){
            if(wave>1){
                for(var t:all){
                    check(!registry.alive(t),"despawn living");
                    registry.despawn(t);
                    identities.remove(t.id());
                }
                all.clear();
                interval();
            }
            used.clear();casts.clear();reports.clear();
            round(out,repeated,actor,job,f,level,m,n,mode,seed,wave,waves>1);
        }
        bridge.close();
    }
    void round(PrintWriter out,PrintWriter repeated,SkillPorts.Actor actor,PlayerClass job,int f,int level,Valthera.Mob m,int n,int mode,int seed,int wave,boolean series){
        for(int i=0;i<n;i++){
            var t=new NonPlayerTarget(new UUID(0,200+i+10*(wave-1)),realm.toString(),1,TargetKind.MOB);
            registry.spawn(t,m.hp(),m.poise(),m.defense(),m.resistance());
            identities.put(t.id(),t);
            all.add(t);
        }
        var priority=switch(job){
            case VANGUARD->List.of(2,3);
            case ARCANIST->List.of(2,3,4);
            case RANGER->List.of(4,2,3);
            case WARDEN->List.of(4);};
        List<Integer> order=new ArrayList<>();
        if(mode==2)order.add(7);
        if(mode>0)order.addAll(priority);
        order.add(1);
        var keys=new HashMap<Integer,String>();
        for(var skill:KitFixture.CATALOG.definitions())if(skill.ownerId().equals(job.getId()))keys.put(skill.slot(),skill.id());
        int ticks=0;
        double mp=pool(owner,ResourceType.MP),sta=pool(owner,ResourceType.STA);
        if(wave==1)check(mp==resources.getMax(owner.id(),ResourceType.MP)&&sta==resources.getMax(owner.id(),ResourceType.STA),"not full");
        while(live()){
            check(ticks<12000,"timeout "+job+" "+m.id()+" "+casts);
            candidates.clear();
            all.stream().filter(registry::alive).forEach(candidates::add);
            if(bridge.casts().windup(owner.session())==null){
                for(int slot:order){
                    String id=Objects.requireNonNull(keys.get(slot));
                    if(bridge.casts().remaining(owner.id(),id)>0)continue;
                    var attempt=bridge.casts().start(actor,slot,id);
                    if(attempt.isPresent()){
                        used.add(attempt.orElseThrow());
                        break;
                    }
                }
            }
            if(!live())break;
            step(.05);
            ticks++;
        }
        int clearTick=ticks;
        candidates.clear();
        while(bridge.casts().windup(owner.session())!=null&&ticks<clearTick+60){step(.05);ticks++;}
        double spentMp=0,spentSta=0;
        for(var token:used){
            check(token.state()==CastArbiter.State.COMMITTED,"cast "+token.state());
            var s=token.cast().skill();
            casts.merge(Integer.toString(s.slot()),1,Integer::sum);
            if(s.resource()==SkillDefinition.Resource.MP)spentMp+=token.quote();
            if(s.resource()==SkillDefinition.Resource.STA)spentSta+=token.quote();
        }
        check(!bridge.reserved(owner,ResourceType.MP)&&!bridge.reserved(owner,ResourceType.STA),"hold");
        var impactIds=new HashSet<HitReport.ImpactId>();
        double primary=0,other=0;
        for(var hit:reports){
            check(hit.sourceId().equals(owner.id())&&hit.targetKind()==TargetKind.MOB&&impactIds.add(hit.impactId()),"impact");
            if(hit.isBasic())primary+=hit.appliedHp();else other+=hit.appliedHp();
        }
        check(Math.abs(primary+other-m.hp()*n)<1e-6,"damage "+primary+" "+other+" "+m.hp()*n);
        double endMp=pool(owner,ResourceType.MP),endSta=pool(owner,ResourceType.STA);
        check(endMp>=0&&endSta>=0&&mp-spentMp<=endMp+1e-6&&sta-spentSta<=endSta+1e-6,"resources");
        var line=String.format(Locale.ROOT,"%s\t%d\t%d\t%s\t%s\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%.5f\t%.5f\t%.5f\t%.5f\t%.5f\t%.5f\t%.5f\t%.5f\t%s",
                job,f,level,m.tier(),m.id(),m.hp(),n,mode,seed,clearTick,used.size(),reports.size(),primary,other,mp,spentMp,endMp,sta,spentSta,endSta,casts);
        if(wave==1)out.println(line);
        if(series)repeated.println(line+"\t"+wave);
    }
    public static void main(String[] args)throws Exception{
        var rules=new Rules(StatConfig.fromConfig(read("stats"),LOG),RaceModifierRegistry.fromConfig(read("races"),LOG),
            ClassModifierRegistry.fromConfig(read("classes"),LOG),ItemConfigLoader.loadFromPaths(CFG.resolve("items.yml"),CFG.resolve("runes.yml")));
        var book=TowerBestiary.load();
        Path dir=Path.of(args[1]);
        var first=Valthera.load(dir.resolve("valthera-layout.yml"));
        try(var out=new PrintWriter(args[0],java.nio.charset.StandardCharsets.UTF_8);
            var repeated=new PrintWriter(args[0]+".waves",java.nio.charset.StandardCharsets.UTF_8)){
            String header="job floor level rank mob hp targets mode seed ticks casts reports basic extra mp mpCost mpEnd sta staCost staEnd slots".replace(' ','\t');
            out.println(header);
            repeated.println(header+"\twave");
            for(int f=1;f<=7;f++){
                var a=f==1?first.atlas():HuntingAtlas.upper(f,dir);
                var world=TowerPortal.FLOORS.get(f-1);
                int level=a.high(4);
                var z=a.zones().get(4);
                for(String id:List.of(z.normal().getFirst(),z.elite())){
                    var base=f==1?first.registry().get(id):book.require(world,id).mob();
                    check(level>=base.minLevel()&&level<=base.maxLevel(),"mob level "+id);
                    var m=a.huntStats(base,level);
                    for(var job:PlayerClass.values())for(int n:new int[]{1,3})for(int mode=0;mode<3;mode++)for(int seed=0;seed<5;seed++)
                        new ComboTrial().fight(out,repeated,rules,job,f,level,m,n,mode,seed);
                }
            }
            check(!out.checkError()&&!repeated.checkError(),"output");
        }
    }
}
