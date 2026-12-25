package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.items.WeaponCustody;
import java.util.*;
import com.ashenrealms.rpg.database.DeathDurability;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class PinnedWeaponTest {
    @Test void onlyFirstButtonMayHoldPhysicalWeapon() {
        for (int i=-1;i<=40;i++)
            assertEquals(i==0 || i>=7 && i<=35,WeaponCustody.weaponSlot(i));
    }

    @Test void fullBagAllowsSwapButNotUnequip() {
        assertEquals(8,PaperWeapons.returnSlot(8,false,i->false));
        assertEquals(-1,PaperWeapons.returnSlot(0,true,i->false));
        assertEquals(12,PaperWeapons.returnSlot(8,false,i->i==7 || i==12));
        assertEquals(7,PaperWeapons.returnSlot(0,true,i->i==7));
        assertEquals(-1,PaperWeapons.returnSlot(3,false,i->true));
    }

    @Test void resyncNeverMovesOrConsumesPinnedStack() {
        var id=UUID.randomUUID();
        var list=new ArrayList<SkillHotbar.Binding>();
        for(int i=0;i<7;i++)list.add(new SkillHotbar.Binding(id,i,"skill"+i,id,1));
        var stacks=new String[36];
        Arrays.fill(stacks,7,36,"real");
        stacks[0]="weapon";
        SkillHotbar.Bag<String> bag=new SkillHotbar.Bag<>() {
            public String item(int i){return stacks[i];}
            public void set(int i,String s){stacks[i]=s;}
            public boolean marked(String s){return s.startsWith("skill");}
            public boolean matches(String s,SkillHotbar.Binding b){return s.equals(b.skill());}
            public boolean occupiedByWeapon(String s){return s.equals("weapon");}
            public String icon(SkillHotbar.Binding b){return b.skill();}
        };
        assertTrue(SkillHotbar.sync(bag,list));
        assertTrue(SkillHotbar.sync(bag,list));
        assertEquals("weapon",stacks[0]);
        for(int i=1;i<7;i++) assertEquals("skill"+i,stacks[i]);
        assertEquals(29,Collections.frequency(Arrays.asList(stacks),"real"));
        stacks[0]=null;
        assertTrue(SkillHotbar.sync(bag,list));
        assertEquals("skill0",stacks[0]);
    }

    @Test void duplicateDamageAndSwingCannotDoubleCast() {
        var id=UUID.randomUUID();
        var binding=new SkillHotbar.Binding(id,0,"basic_vanguard",UUID.randomUUID(),1);
        var input=new SkillHotbar.Input();
        assertFalse(input.admit(42,id,0,true,true,binding,false));
        assertTrue(input.admit(42,id,0,true,true,binding,true));
        assertFalse(input.admit(42,id,0,true,true,binding,true));
        assertFalse(input.admit(43,id,0,false,true,binding,true));
    }

    @Test void onlyReconciledDeathCanReplaceDisposableButton() {
        var id=UUID.randomUUID();
        var owner=UUID.randomUUID();
        var first=new WeaponCustody(owner,1,2,8,id,"wpn_vanguard_greatsword",3);
        var next=new WeaponCustody(owner,1,2,8,id,"wpn_vanguard_greatsword",4);
        var claim=UUID.randomUUID();
        var death=new DeathDurability.Plan(first,next,null,claim);
        assertTrue(PaperWeapons.restoreButton(8,death,true));
        assertFalse(PaperWeapons.restoreButton(8,death,false));
        assertFalse(PaperWeapons.restoreButton(0,death,true));
        assertFalse(PaperWeapons.restoreButton(8,null,true));
        assertFalse(PaperWeapons.restoreButton(8,new DeathDurability.Plan(first,next,null,null),true));
        assertFalse(PaperWeapons.restoreButton(8,new DeathDurability.Plan(next,next,null,claim),true));
    }
}
