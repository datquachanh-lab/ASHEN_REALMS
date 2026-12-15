package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.TargetKind;
import com.ashenrealms.rpg.skills.HitReport;
import com.ashenrealms.rpg.skills.SkillPorts.Life;

import java.util.HashMap;
import java.util.Map;

/** One attempt per admitted life. Only completion is durable. Owner thread only. */
final class ValtheraTraining {
    enum Step { INTRO, BLADE, DODGE }
    enum Result { NONE, STARTED, NEED_BLADE, NEED_DODGE, SUBMIT }
    private final Map<Life, Attempt> attempts = new HashMap<>();

    private static final class Attempt {
        final long generation;
        boolean blade, dodge;
        Attempt(long generation) { this.generation = generation; }
    }

    static boolean counts(Life life, HitReport hit) {
        return hit != null && life.id().equals(hit.sourceId()) && hit.targetKind() == TargetKind.MOB
                && "tutorial_blade".equals(hit.skillId()) && hit.isBasic() && hit.landed()
                && !hit.parried() && Double.isFinite(hit.appliedHp()) && hit.appliedHp() > 0;
    }

    Result advance(Life life, long generation, Step step) {
        if (generation <= 0) return Result.NONE;
        Attempt attempt = attempts.get(life);
        if (attempt == null) {
            attempt = new Attempt(generation);
            attempts.put(life, attempt);
            if (step == Step.INTRO) return Result.STARTED;
        }
        if (generation != attempt.generation || step == Step.INTRO) return Result.NONE;
        if (step == Step.BLADE) {
            if (attempt.blade) return Result.NONE;
            attempt.blade = true;
        } else {
            if (attempt.dodge) return Result.NONE;
            attempt.dodge = true;
        }
        if (!attempt.blade) return Result.NEED_BLADE;
        if (!attempt.dodge) return Result.NEED_DODGE;
        return Result.SUBMIT;
    }

    void retire(Life life) { attempts.remove(life); }
}
