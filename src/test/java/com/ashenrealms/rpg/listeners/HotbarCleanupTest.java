package com.ashenrealms.rpg.listeners;

import java.util.*;
import java.lang.reflect.Proxy;
import org.bukkit.NamespacedKey;
import org.bukkit.persistence.PersistentDataContainer;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import static org.junit.jupiter.api.Assertions.*;

class HotbarCleanupTest {
    final PaperHotbar bar=new PaperHotbar("ashenrpg");
    final Map<Object,Object> tags=new HashMap<>();
    final PersistentDataContainer data=(PersistentDataContainer)Proxy.newProxyInstance(
            getClass().getClassLoader(),new Class[]{PersistentDataContainer.class},(p,m,a)->switch(m.getName()){
                case "set" -> tags.put(a[0],a[2]);
                case "get" -> tags.get(a[0]);
                case "has" -> tags.containsKey(a[0]);
                default -> throw new AssertionError(m);
            });
    NamespacedKey key(String name){return new NamespacedKey("ashenrpg",name);}
    SkillHotbar.Binding binding(int slot){
        return new SkillHotbar.Binding(UUID.randomUUID(),slot,slot==0?"tutorial_blade":"shield_bash",UUID.randomUUID());
    }
    @ParameterizedTest @ValueSource(ints={0,1,2,3,4,5,6})
    void oldIconsExpireWithoutGrantingNewSession(int slot){
        var b=binding(slot);bar.stamp(data,b);
        assertTrue(bar.disposable(data));
        assertTrue(bar.authentic(data,b));
        assertFalse(bar.authentic(data,new SkillHotbar.Binding(b.owner(),slot,b.skill(),UUID.randomUUID())));
        assertTrue(bar.disposable(data));
    }
    @ParameterizedTest @ValueSource(strings={"item_owner","item_instance_id","item_template_id","item_revision"})
    void conflictingFieldNeverDestroyedOrCast(String field){
        var b=binding(0);bar.stamp(data,b);
        tags.put(key(field),17);
        var before=Map.copyOf(tags);
        assertFalse(bar.disposable(data));
        assertFalse(bar.authentic(data,b));
        assertEquals(before,tags);
    }
    @ParameterizedTest @ValueSource(strings={"protected","owner_uuid","skill_id","issuance","hotbar_slot","skill_icon"})
    void incompleteIconPreserved(String field){
        bar.stamp(data,binding(1));tags.remove(key(field));
        assertFalse(bar.disposable(data));
    }
    @ParameterizedTest @ValueSource(ints={0,1,2,3,4,5,6})
    void onlyThisSessionsIconAtItsBoundPositionCanChangeTooltip(int slot) {
        var basic=binding(slot);
        var b=new SkillHotbar.Binding(basic.owner(),slot,basic.skill(),basic.issuance(),1);
        assertTrue(PaperHotbar.currentIcon(b,b.owner(),b.issuance(),slot));
        assertFalse(PaperHotbar.currentIcon(b,UUID.randomUUID(),b.issuance(),slot));
        assertFalse(PaperHotbar.currentIcon(b,b.owner(),UUID.randomUUID(),slot));
        assertFalse(PaperHotbar.currentIcon(b,b.owner(),b.issuance(),slot+1));
        assertFalse(PaperHotbar.currentIcon(basic,b.owner(),b.issuance(),slot));
        assertFalse(PaperHotbar.currentIcon(null,b.owner(),b.issuance(),slot));
        assertFalse(PaperHotbar.currentIcon(b,b.owner(),null,slot));
        assertFalse(bar.tooltipTarget(null,b,b.owner(),b.issuance(),slot));
    }

    @Test void protectionAloneNeverGrantsCleanup(){
        tags.put(key("protected"),(byte)1);
        assertFalse(bar.disposable(data));
        bar.stamp(data,binding(0));
        tags.put(key("issuance"),"not-an-id");
        assertFalse(bar.disposable(data));
    }
}
