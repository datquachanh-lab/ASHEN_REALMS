package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.SessionRegistry;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.resources.*;
import com.ashenrealms.rpg.stats.*;
import org.bukkit.entity.*;
import org.bukkit.event.entity.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.EnumSource;

import java.lang.reflect.Proxy;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicInteger;
import static org.junit.jupiter.api.Assertions.*;

class PendingOutgoingTest {
    final SessionRegistry sessions = new SessionRegistry();
    final ResourceManager resources = new ResourceManager(ResourceMaxChangePolicy.CLAMP_CURRENT);
    final CombatLife life = new CombatLife(sessions, resources, new CombatClock(() -> 0L));
    final SessionKey source = open(), target = open();
    final CombatHits hits = new CombatHits(life, resources, new CombatHits.Hooks() {
        public DamageInput.Armor armor(SessionKey key) { return new DamageInput.Armor(0,0,0,0); }
        public void lethal(SessionKey key, boolean exempt) { fail("unexpected lethal"); }
    });

    SessionKey open() {
        var key = sessions.beginSession(UUID.randomUUID());
        resources.initializeOrSync(key.uuid(), new StatManager(null,null,null).recalculateUnassigned(key.uuid()));
        life.enter(key);
        return key;
    }

    static <T> T entity(Class<T> type, UUID id, Player shooter) {
        return type.cast(Proxy.newProxyInstance(type.getClassLoader(), new Class<?>[]{type},
                (proxy, method, args) -> switch (method.getName()) {
                    case "getUniqueId" -> id;
                    case "getShooter" -> shooter;
                    default -> throw new AssertionError(method);
                }));
    }

    @ParameterizedTest
    @EnumSource(value=EntityDamageEvent.DamageCause.class, names={"ENTITY_ATTACK","ENTITY_SWEEP_ATTACK","PROJECTILE"})
    void pendingCancelsBeforeSkillOrVanillaThenReleases(EntityDamageEvent.DamageCause cause) {
        Player player = entity(Player.class, source.uuid(), null);
        Entity damager = cause == EntityDamageEvent.DamageCause.PROJECTILE
                ? entity(Projectile.class, UUID.randomUUID(), player) : player;
        var legacy = new AtomicInteger();
        var owned = new AtomicInteger();
        var listener = new CombatDamageListener(hits, e -> true,
                e -> { owned.incrementAndGet(); return false; }, e -> legacy.incrementAndGet());
        resources.openingSession(source.uuid(),source.sessionEpoch());
        var blocked = new EntityDamageByEntityEvent(damager,null,cause,null,10);
        listener.damage(blocked);
        assertTrue(blocked.isCancelled());
        assertEquals(0,owned.get());
        assertEquals(0,legacy.get());
        var unmanaged = new EntityDamageByEntityEvent(damager,null,cause,null,10);
        new CombatDamageListener(hits,e -> false,e -> fail(),e -> fail()).damage(unmanaged);
        assertFalse(unmanaged.isCancelled());
        assertTrue(resources.finishOpening(source.uuid(),source.sessionEpoch()));
        var released = new EntityDamageByEntityEvent(damager,null,cause,null,10);
        listener.damage(released);
        assertFalse(released.isCancelled());
        assertEquals(1,owned.get());
        assertEquals(1,legacy.get());
    }

    @Test void launchUsesShooterNotProjectileOrAnotherPlayer() {
        var p = entity(Player.class,source.uuid(),null);
        var shot = entity(Projectile.class,UUID.randomUUID(),p);
        resources.openingSession(source.uuid(),source.sessionEpoch());
        assertTrue(CombatDamageListener.blocksOutgoing(hits,shot));
        assertFalse(CombatDamageListener.blocksOutgoing(hits,entity(Projectile.class,source.uuid(),null)));
        assertFalse(CombatDamageListener.blocksOutgoing(hits,entity(Player.class,target.uuid(),null)));
        assertFalse(resources.finishOpening(source.uuid(),source.sessionEpoch()+1));
        assertTrue(CombatDamageListener.blocksOutgoing(hits,shot));
        resources.finishOpening(source.uuid(),source.sessionEpoch());
        assertFalse(CombatDamageListener.blocksOutgoing(hits,shot));
    }

    @ParameterizedTest
    @EnumSource(value=CombatHits.Cause.class, names={"DIRECT","PROJECTILE"})
    void domainDenialPrecedesDamageAndAttackSideEffects(CombatHits.Cause cause) {
        var policy = new CombatHits.Policy(true,false,true,true,false);
        var attack = new CombatHits.Attack(DamageType.PHYSICAL,new DamageInput.Power(10,0,1),
                DamageInput.Critical.disabled(),0,1,1,false,false,null);
        double hp = resources.getCurrent(target.uuid(),ResourceType.HP);
        resources.openingSession(source.uuid(),source.sessionEpoch());
        assertEquals(CombatHits.Outcome.BLOCKED,hits.hit(target,source,cause,policy,false,attack,0));
        assertEquals(hp,resources.getCurrent(target.uuid(),ResourceType.HP));
        assertTrue(resources.finishOpening(source.uuid(),source.sessionEpoch()));
        assertEquals(CombatHits.Outcome.APPLIED,hits.hit(target,source,cause,policy,false,attack,0));
        assertTrue(resources.getCurrent(target.uuid(),ResourceType.HP)<hp);
    }
}
