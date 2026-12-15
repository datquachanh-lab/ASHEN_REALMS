package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.resources.*;
import java.util.*;
import static com.ashenrealms.rpg.skills.SkillPorts.*;

/** Shared real S3 pipeline and virtual entities for adapter event tests. */
public class PaperBridgeHarness extends BridgeFixture {
    protected final Life caster=owner,defender=victim;
    protected final CombatSkillBridge skills=bridge;
    protected final CombatLife combatLife=life;
    protected final List<HitReport> events=reports;
    protected final List<Effect> outputs=applied;
    protected final CombatClock time=clock;
    protected final ResourceManager pools=resources;
    protected final CombatHits pipeline=hits;
    protected final SkillCatalog catalog=KitFixture.CATALOG;
    protected final NonPlayerCombatRegistry mobPools=registry;
    protected final void targetPlayer(Life who) { aim(target(who.id())); }
    protected final CombatTarget.NonPlayerTarget targetMob() {
        var m=spawn(UUID.randomUUID(),1,TargetKind.MOB,900,120);aim(m);return m;
    }
    protected final void ticks(double seconds) { step(seconds); }
    protected final double value(Life who,ResourceType t) { return pool(who,t); }
    protected final CombatHits.Outcome legacy(Life who,double hp,double poise) { return vanilla(who,hp,poise); }
    protected final void critical() { roll=0; }
    protected final void delayed(double distance) { range=distance; }
    protected final void renew(Life old,Life replacement) {
        bridge.clearSession(old);lives.put(old.id(),replacement);
        identities.put(old.id(),new CombatTarget.PlayerTarget(replacement.session(),replacement.world().toString()));
    }
}
