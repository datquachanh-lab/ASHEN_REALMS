package com.ashenrealms.rpg.listeners;

import java.lang.reflect.Proxy;
import org.bukkit.GameMode;
import org.bukkit.entity.Player;
import org.bukkit.event.entity.*;
import org.bukkit.damage.DamageSource;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class RpgHungerTest {
    int food=2,writes;
    float exhaustion=3;
    boolean managed=true;
    GameMode mode=GameMode.SURVIVAL;
    final RpgHunger policy=new RpgHunger(w->managed);
    final Player player=(Player)Proxy.newProxyInstance(getClass().getClassLoader(),new Class[]{Player.class},
            (p,m,args)->switch(m.getName()){
                case "getGameMode"->mode;
                case "getWorld"->null;
                case "isDead"->false;
                case "getFoodLevel"->food;
                case "setFoodLevel"->{writes++;food=(int)args[0];yield null;}
                case "getExhaustion"->exhaustion;
                case "setExhaustion"->{writes++;exhaustion=(float)args[0];yield null;}
                default->throw new AssertionError(m);
            });

    @Test void restoresOnceWithoutTouchingHealth(){
        policy.refresh(player);
        policy.refresh(player);
        assertEquals(20,food);
        assertEquals(0f,exhaustion);
        assertEquals(2,writes);
    }

    void events(boolean blocked){
        var drain=new FoodLevelChangeEvent(player,food-1);
        policy.food(drain);
        assertEquals(blocked,drain.isCancelled());
        var gain=new FoodLevelChangeEvent(player,food+1);
        policy.food(gain);
        assertFalse(gain.isCancelled());
        for(var reason:EntityExhaustionEvent.ExhaustionReason.values()){
            var e=new EntityExhaustionEvent(player,reason,1);
            policy.exhaust(e);
            assertEquals(blocked,e.isCancelled());
        }
        var src=(DamageSource)Proxy.newProxyInstance(getClass().getClassLoader(),new Class[]{DamageSource.class},
                (p,m,args)->{throw new AssertionError(m);});
        for(var cause:EntityDamageEvent.DamageCause.values()){
            var e=new EntityDamageEvent(player,cause,src,1.0);
            policy.starve(e);
            assertEquals(blocked && cause==EntityDamageEvent.DamageCause.STARVATION,e.isCancelled());
        }
    }
    @Test void protectsBothGameModes(){
        events(true);
        mode=GameMode.ADVENTURE;
        events(true);
    }
    @Test void unmanagedCreativeAndSpectatorUnaffected(){
        managed=false;
        events(false);
        policy.refresh(player);
        managed=true;
        for(var m:new GameMode[]{GameMode.CREATIVE,GameMode.SPECTATOR}){
            mode=m;
            events(false);
            policy.refresh(player);
        }
        assertEquals(0,writes);
    }
}
