package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.CombatLife;
import com.ashenrealms.rpg.resources.*;
import com.ashenrealms.rpg.skills.CombatSkillBridge;
import com.ashenrealms.rpg.skills.SkillPorts.Life;

/** Access the actual package-private listener adapter on the isolated probe classpath. */
public final class RecoveryDriver {
    private final RecoveryPulses pulses;
    private final Life owner;
    private final CombatLife life;
    private final CombatSkillBridge bridge;
    public RecoveryDriver(ResourceManager resources,CombatLife life,CombatSkillBridge bridge,Life owner){
        this.owner=owner;this.bridge=bridge;this.life=life;
        pulses=new RecoveryPulses(resources,life);
        bridge.observeRecovery(pulses::note);
    }
    public void damage(){pulses.note(owner,PassiveRecovery.Event.DEALT_DAMAGE);}
    public void advance(long now){
        pulses.pulse(owner,1,now,life.staggered(owner.session()),life.tagged(owner.session()),
            ()->bridge.current(owner),type->bridge.reserved(owner,type),false);
    }
}
