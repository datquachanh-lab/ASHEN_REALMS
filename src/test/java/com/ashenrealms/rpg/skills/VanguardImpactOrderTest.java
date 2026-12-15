package com.ashenrealms.rpg.skills;

import java.util.*;
import java.util.stream.Stream;
import com.ashenrealms.rpg.combat.*;
import static com.ashenrealms.rpg.skills.SkillPorts.*;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.MethodSource;
import static org.junit.jupiter.api.Assertions.*;

class VanguardImpactOrderTest extends BridgeFixture {
    static Stream<String> permutations(String prefix,String rest) {
        if(rest.isEmpty())return Stream.of(prefix);
        return rest.chars().mapToObj(i->String.valueOf((char)i))
                .flatMap(s->permutations(prefix+s,rest.replace(s,"")));
    }
    static Stream<String> orders(){return permutations("","abcd");}
    final Map<UUID,Character> kinds=new HashMap<>();
    public CombatCandidate inspect(Cast cast,CombatTarget target,SkillPhase.Kind phase,int n) {
        char k=kinds.get(target.id());
        double dist=switch(k){case 'a','b'->2;case 'c'->2.3;case 'd'->2.6;default->1;};
        return new CombatCandidate(target,dist,k=='n',k=='s',false,false,false,false,true,k!='w',k!='o');
    }
    void check(String order,boolean heavy) {
        Map<Character,CombatTarget> mobs=new HashMap<>();
        for(char k:"abcdnwso".toCharArray()){
            UUID id=new UUID(k=='a'?Long.MIN_VALUE:0,k);
            kinds.put(id,k);
            mobs.put(k,spawn(id,1,TargetKind.MOB,900,120));
        }
        String stream="nw"+order.charAt(0)+"s"+order.substring(1)+"oa";
        aim(stream.chars().mapToObj(k->mobs.get((char)k)).toArray(CombatTarget[]::new));
        var token=start(owner,heavy?"heavy_strike":"basic_vanguard");
        step(heavy?.55:0);
        assertEquals(CastArbiter.State.COMMITTED,token.state());
        assertEquals(heavy?2:3,reports.size());
        for(int i=0;i<reports.size();i++){
            var report=reports.get(i);
            assertEquals(mobs.get("abc".charAt(i)).id(),report.targetId());
            assertEquals(token.cast().id(),report.castId());
            assertFalse(report.crit());
            assertEquals(heavy?29.75:i==0?9:5,report.appliedHp(),1e-7);
        }
    }
    @ParameterizedTest @MethodSource("orders") void basic(String order){check(order,false);}
    @ParameterizedTest @MethodSource("orders") void heavy(String order){check(order,true);}
}