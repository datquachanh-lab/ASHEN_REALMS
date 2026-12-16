package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.config.SkillConfigLoader;
import com.ashenrealms.rpg.gui.SkillReadout;
import com.ashenrealms.rpg.listeners.*;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.stats.*;
import java.io.InputStreamReader;
import java.math.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.logging.Logger;
import java.util.stream.Stream;
import org.bukkit.configuration.file.YamlConfiguration;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.*;
import static com.ashenrealms.rpg.skills.SkillPorts.*;
import static org.junit.jupiter.api.Assertions.*;

/** No Paper world. Real menu quote, slot input, resource ledger and monotonic cast clock. */
class JournalCastMatrixTest {
    static StatManager stats;
    static SkillCatalog skills;
    static SkillHotbar bar;

    static YamlConfiguration read(String name) throws Exception {
        try (var in=JournalCastMatrixTest.class.getResourceAsStream("/config/"+name+".yml")) {
            var yaml=new YamlConfiguration();
            yaml.load(new InputStreamReader(Objects.requireNonNull(in),StandardCharsets.UTF_8));
            return yaml;
        }
    }
    @BeforeAll static void load() throws Exception {
        var log=Logger.getLogger("skill-readout");
        stats=new StatManager(StatConfig.fromConfig(read("stats"),log),
                RaceModifierRegistry.fromConfig(read("races"),log),
                ClassModifierRegistry.fromConfig(read("classes"),log));
        skills=SkillConfigLoader.load(read("skills"));
        bar=new SkillHotbar(skills);
    }
    static Stream<Arguments> loadouts() {
        return Arrays.stream(Race.values()).flatMap(r->Arrays.stream(PlayerClass.values())
                .map(c->Arguments.of(r,c)));
    }

    @ParameterizedTest(name="{0} / {1}")
    @MethodSource("loadouts")
    void journalMatchesLiveCoreWithoutGear(Race race,PlayerClass role) {
        for (int level:new int[]{1,17,46}) for(int slot=1;slot<=7;slot++)
            exercise(race,role,level,slot);
    }

    private void exercise(Race race,PlayerClass role,int level,int slot) {
        var f=new BridgeFixture();
        try(var bridge=f.bridge) {
            var id=f.owner.id();
            var data=CharacterData.createNew(id,"Offline",race,1,0);
            data.setPlayerClass(role);
            data.setLevel(level);
            var snapshot=stats.recalculate(data);
            f.resources.initializeOrSync(id,snapshot);
            for (var pool:ResourceType.values()) f.resources.restore(id,pool,f.resources.getMax(id,pool));
            var values=new HashMap<String,Double>();
            for(var stat:StatType.values()) values.put(stat.name(),snapshot.getFinal(stat));
            double mp=SkillCostCalculator.baseClassMaxMp(id,role,level,stats.getStatConfig(),stats.getClassModifiers());
            var actor=new Actor(f.owner,role.getId(),race.getId(),level,mp,f.resources.getMax(id,ResourceType.HP),0,values);
            var binding=bar.binding(id,UUID.randomUUID(),race.getId(),role.getId(),slot-1);
            var skill=skills.get(binding.skill());
            String context=skill.id()+" level "+level;
            assertEquals(slot,skill.slot());
            assertEquals(slot==6?race.getId():role.getId(),skill.ownerId());
            assertEquals(skill,KitFixture.CATALOG.get(skill.id()));
            var readout=new SkillReadout(data,stats,true);
            String quote=readout.cost(skill);
            var input=new PaperCastInput();
            List<Cast> casts=new ArrayList<>();
            double mana=f.pool(f.owner,ResourceType.MP), stamina=f.pool(f.owner,ResourceType.STA);
            assertFalse(input.dispatch(1,slot-1,slot!=1,true,binding,true,()->actor,bridge,casts::add,a->fail()));
            assertTrue(input.dispatch(1,slot-1,slot==1,true,binding,true,()->actor,bridge,casts::add,a->fail()));
            assertEquals(1,casts.size(),context);
            assertEquals(skill.id(),casts.getFirst().skill().id());
            assertFalse(input.dispatch(1,slot-1,slot==1,true,binding,true,()->actor,bridge,casts::add,a->fail()));
            f.step(skill.castTimeSec());
            double paidMp=mana-f.pool(f.owner,ResourceType.MP);
            double paidSta=stamina-f.pool(f.owner,ResourceType.STA);
            assertEquals(0,skill.resource()==SkillDefinition.Resource.MP?paidSta:paidMp,1e-8,context);
            long paid=Math.round(paidMp+paidSta);
            assertEquals(paid,paidMp+paidSta,1e-8,context);
            if(slot==1) {
                assertEquals(0,paid);
                assertEquals("Không tốn tài nguyên",quote);
            } else {
                assertTrue(paid>0,context);
                assertEquals("Chi phí cấp "+level+"  "+paid+" "+skill.resource(),quote,context);
            }
            var cooldown=bridge.casts().peekCooldownView(f.owner.session(),skill.id(),slot,f.now);
            assertEquals("",cooldown.castingSkillId());
            if(slot==1){
                double period=cooldown.activeSkillRemainingNanos()/1e9;
                assertTrue(period>0 && period<=skill.cooldownSec(),context);
                String shown=BigDecimal.valueOf(period).setScale(4,RoundingMode.HALF_UP)
                        .stripTrailingZeros().toPlainString().replace('.',',');
                assertEquals("Nhịp đánh  "+shown+" giây • theo AGI",readout.cadence(skill));
            } else if(skill.behavior()==SkillBehaviorId.ELVEN_FOCUS) {
                assertTrue(cooldown.focusReady());
                assertEquals(0,cooldown.activeSkillRemainingNanos());
                f.step(skill.durationSec());
                assertEquals(Math.round(skill.cooldownSec()*1e9),bridge.casts().remaining(id,skill.id()));
            } else assertEquals(Math.round(skill.cooldownSec()*1e9),cooldown.activeSkillRemainingNanos(),context);
            assertTrue(bridge.casts().start(actor,slot,skill.id()).isEmpty(),context);
            assertEquals(mana-paidMp,f.pool(f.owner,ResourceType.MP),1e-8);
            assertEquals(stamina-paidSta,f.pool(f.owner,ResourceType.STA),1e-8);
        }
    }
    @Test void pendingNeverPresentsCachedAgilityAsConfirmed() {
        var data=CharacterData.createNew(UUID.randomUUID(),"Offline",Race.HUMAN,1,0);
        stats.recalculate(data);
        var readout=new SkillReadout(data,stats,false);
        assertTrue(readout.cadence(skills.get("basic_vanguard")).startsWith("Nhịp gốc"));
        assertEquals("Chi phí cấp 1  12 STA",readout.cost(skills.get("human_resolve")));
    }
}
