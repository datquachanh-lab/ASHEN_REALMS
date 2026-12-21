package com.ashenrealms.rpg.skills;
import com.ashenrealms.rpg.combat.TargetKind;

import java.util.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.*;
import static org.junit.jupiter.api.Assertions.*;

class DivineAscensionTest {
    static class Arena extends BridgeFixture {
        boolean active;
        @Override public boolean ascended(){return active;}
        void engage(boolean player){
            aim(player?target(victim.id()):spawn(UUID.randomUUID(),1,TargetKind.MOB,1000,500));
        }
    }

    @Test void onlyCatalogElements(){
        for(String s:List.of("FIRE","FROST","ARCANE","HOLY","SHADOW")){
            assertEquals(.05,SkillExecutor.divineBonus(s,true));
            assertEquals(0,SkillExecutor.divineBonus(s,false));
        }
        for(String s:List.of("NONE","PHYSICAL","OTHER"))assertEquals(0,SkillExecutor.divineBonus(s,true));
    }

    @ParameterizedTest @ValueSource(booleans={false,true})
    void oneBonusOnProjectileLockedAtCommit(boolean player){
        var base=new Arena();
        var blessed=new Arena();
        for(var a:List.of(base,blessed)){
            a.engage(player);
            a.range=14;
            a.active=a==blessed;
            a.cast(a.owner,"arcane_bolt");
            a.active=!a.active;
            a.step(.5);
            assertEquals(1,a.reports.size());
            assertTrue(a.reports.getFirst().appliedHp()>0);
        }
        assertEquals(base.reports.getFirst().appliedHp()*1.05,blessed.reports.getFirst().appliedHp(),1e-8);
    }

    @ParameterizedTest @ValueSource(booleans={false,true})
    void noPhysicalBonusAndNoExtraPoise(boolean player){
        var base=new Arena();
        var blessed=new Arena();
        for(var a:List.of(base,blessed)){
            a.engage(player);
            a.active=a==blessed;
            a.cast(a.owner,"shield_bash");
            assertEquals(1,a.reports.size());
        }
        assertEquals(15.75,blessed.reports.getFirst().appliedHp(),1e-8);
        assertEquals(base.reports.getFirst().appliedPoise(),blessed.reports.getFirst().appliedPoise());
    }

    @Test void burnKeepsSameSnapshotAsInitialImpact(){
        var base=new Arena();
        var blessed=new Arena();
        for(var a:List.of(base,blessed)){
            a.engage(false);
            a.active=a==blessed;
            a.cast(a.owner,"flame_burst");
            a.active=!a.active;
            a.step(1);
            assertEquals(2,a.reports.size());
        }
        for(int i=0;i<2;i++){
            var original=base.reports.get(i);
            assertTrue(original.appliedHp()>0);
            assertEquals(original.appliedHp()*1.05,blessed.reports.get(i).appliedHp(),1e-8);
            assertEquals(original.appliedPoise(),blessed.reports.get(i).appliedPoise());
        }
    }
}
