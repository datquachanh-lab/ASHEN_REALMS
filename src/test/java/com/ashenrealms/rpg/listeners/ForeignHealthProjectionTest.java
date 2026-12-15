package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.hud.HudSnapshotCollector;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.skills.PaperBridgeHarness;
import java.lang.reflect.Proxy;
import org.bukkit.attribute.AttributeInstance;
import org.bukkit.entity.Player;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import static org.junit.jupiter.api.Assertions.*;

class ForeignHealthProjectionTest extends PaperBridgeHarness {
    private double base=20, add, factor=1, raw=10, scale=24;
    private boolean scaled;
    private int writes;
    private double max(){return Math.max(1,(base+add)*factor);}
    private final AttributeInstance attr=(AttributeInstance)Proxy.newProxyInstance(getClass().getClassLoader(),
            new Class[]{AttributeInstance.class},(o,m,a)->switch(m.getName()){
                case "getValue" -> max();
                case "getBaseValue" -> base;
                case "setBaseValue" -> {base=(double)a[0];yield null;}
                default -> throw new AssertionError(m);
            });
    private final Player player=(Player)Proxy.newProxyInstance(getClass().getClassLoader(),
            new Class[]{Player.class},(o,m,a)->switch(m.getName()){
                case "getUniqueId" -> caster.id();
                case "getWorld" -> null;
                case "isOnline" -> true;
                case "isDead" -> raw==0;
                case "getHealthScale" -> scale;
                case "isHealthScaled" -> scaled;
                case "setHealthScaled" -> {scaled=(boolean)a[0];yield null;}
                case "setHealthScale" -> {scale=(double)a[0];scaled=true;yield null;}
                case "getAbsorptionAmount" -> 0.;
                case "getHealth" -> raw;
                case "setHealth" -> {
                    double next=(float)(double)a[0];
                    assertTrue(next>0 && next<=max(),"unsafe health "+next+" / "+max());
                    raw=next;writes++;yield null;
                }
                default -> throw new AssertionError(m);
            });
    private final VanillaHealthBridge bridge=new VanillaHealthBridge(w->true,id->player,p->attr);
    private void sync(){
        bridge.setBridgeReady(caster,true);
        bridge.sync(player,new HudSnapshotCollector(pools,combatLife,skills).collect(caster,true,"",0,0).orElseThrow());
    }
    private double hearts(){return scaled?raw*scale/max():raw;}

    @ParameterizedTest @ValueSource(doubles={19,20,35,80.12345})
    void largeBonusKeepsFullAndHalfDisplay(double modifier){
        add=modifier;
        sync();
        assertEquals(20,hearts(),1e-5);
        double hp=pools.getMax(caster.id(),ResourceType.HP)/2;
        pools.applyLossUpToCurrent(caster.id(),ResourceType.HP,hp);
        sync();
        assertEquals(10,hearts(),1e-5);
        int n=writes;sync();assertEquals(n,writes);
        bridge.close();
        assertEquals(hp,pools.getCurrent(caster.id(),ResourceType.HP));
        assertEquals(20,base);assertEquals(modifier,add);
        assertEquals(24,scale);assertFalse(scaled);
        assertTrue(raw<=10.00001,"do not export projection surplus");
    }
    @Test void changingModifierReprojectsWithoutBaseDrift(){
        sync();double activated=base;
        factor=1.75;sync();assertEquals(20,hearts(),1e-5);
        factor=.6;sync();assertEquals(20,hearts(),1e-5);
        assertEquals(activated,base);
        bridge.deactivate(player);assertTrue(raw<=max());
    }
    @Test void restoringLowBaseCapsToRestoredMaximum(){
        base=8;raw=8;sync();assertEquals(20,hearts());
        bridge.retire(caster.id(),player);
        assertEquals(8,base);assertEquals(8,raw);
        int n=writes;bridge.close();assertEquals(n,writes);
    }
    @Test void exitDoesNotUndoInjuryOrRevive(){
        add=28;sync();raw=3;bridge.deactivate(player);assertEquals(3,raw);
        sync();raw=0;bridge.close();assertEquals(0,raw);
    }
}
