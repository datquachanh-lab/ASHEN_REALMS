package com.ashenrealms.rpg.listeners;

import java.util.*;
import java.util.stream.IntStream;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class HotbarCapacityTest {
    record Stack(UUID instance, int count, int revision, SkillHotbar.Binding icon) {}
    final UUID owner=UUID.randomUUID(), issuance=UUID.randomUUID();
    final List<SkillHotbar.Binding> plan=IntStream.range(0,7)
            .mapToObj(i->new SkillHotbar.Binding(owner,i,"skill"+i,issuance,1)).toList();
    final Stack[] slots=IntStream.range(0,36)
            .mapToObj(i->new Stack(UUID.randomUUID(),i==0?1:64,i,null)).toArray(Stack[]::new);
    int writes;
    final SkillHotbar.Bag<Stack> bag=new SkillHotbar.Bag<>() {
        public Stack item(int i){return slots[i];}
        public void set(int i,Stack s){writes++;slots[i]=s;}
        public boolean marked(Stack s){return s.icon()!=null;}
        public boolean matches(Stack s,SkillHotbar.Binding b){return b.equals(s.icon());}
        public Stack icon(SkillHotbar.Binding b){return new Stack(null,1,0,b);}
    };

    @Test void fullBagNeverEvictsRealStacks() {
        Stack[] before=slots.clone();
        for(int i=0;i<240;i++)assertFalse(SkillHotbar.sync(bag,plan));
        assertEquals(0,writes);
        assertArrayEquals(before,slots);
    }

    @Test void oneVacancyMovesOneWholeStackThenResumesWithoutDuplicates() {
        Stack[] before=slots.clone();
        for(int n=0;n<7;n++){
            slots[10+n]=null;
            assertEquals(n==6,SkillHotbar.sync(bag,plan));
            assertSame(before[n],slots[10+n]);
            assertEquals(plan.get(n),slots[n].icon());
            for(int j=n+1;j<7;j++)assertSame(before[j],slots[j]);
            int prior=writes;
            assertEquals(n==6,SkillHotbar.sync(bag,plan));
            assertEquals(prior,writes);
            assertSame(before[9],slots[9]);
            assertEquals(35-n,Arrays.stream(slots).map(Stack::instance).filter(Objects::nonNull).distinct().count());
        }
    }

    @Test void conflictingRealItemsSurviveProfileChanges() {
        slots[2]=null;
        assertFalse(SkillHotbar.sync(bag,plan));
        assertEquals(plan.get(2),slots[2].icon());
        Stack[] before=slots.clone();
        assertFalse(SkillHotbar.sync(bag,Collections.nCopies(7,null)));
        before[2]=null;
        assertArrayEquals(before,slots);
    }
}
