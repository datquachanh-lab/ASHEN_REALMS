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
        boolean blade, dodge, unconfirmed;
        Attempt(long generation) { this.generation = generation; }
    }

    static boolean counts(Life life, HitReport hit) {
        return hit != null && life.id().equals(hit.sourceId()) && hit.targetKind() == TargetKind.MOB
                && "tutorial_blade".equals(hit.skillId()) && hit.isBasic() && hit.landed()
                && !hit.parried() && Double.isFinite(hit.appliedHp()) && hit.appliedHp() > 0;
    }

    enum Progress { START, NEED_BLADE, NEED_DODGE, VERIFYING, UNCONFIRMED }

    Progress progress(Life life, long generation) {
        if (life == null || generation <= 0) return null;
        Attempt attempt = attempts.get(life);
        if (attempt == null) return Progress.START;
        if (attempt.generation != generation) return null;
        if (attempt.blade && attempt.dodge)
            return attempt.unconfirmed ? Progress.UNCONFIRMED : Progress.VERIFYING;
        if (attempt.blade) return Progress.NEED_DODGE;
        if (attempt.dodge) return Progress.NEED_BLADE;
        return Progress.START;
    }

    void unconfirmed(Life life, long generation) {
        if (progress(life, generation) == Progress.VERIFYING) attempts.get(life).unconfirmed = true;
    }

    // Reading the journal must never allocate an attempt or consume INTRO.
    String hint(Life life, long generation) {
        if (life == null || generation <= 0) return null;
        Attempt attempt = attempts.get(life);
        if (attempt != null && attempt.generation != generation) return null;
        if (attempt == null || !attempt.blade && !attempt.dodge)
            return "Valthera 0/2 • Dùng kiếm ô 1 đánh trúng quái thường và nhấn F để né trước khi chết, đổi thế giới hoặc thoát.";
        if (!attempt.blade) return "Valthera 1/2 • Đã né. Dùng kiếm ô 1 đánh trúng quái thường.";
        if (!attempt.dodge) return "Valthera 1/2 • Đã đánh trúng quái. Chọn ô 1 và nhấn F để né.";
        return "Valthera 2/2 • Chưa xác nhận lưu tiến độ. Chỉ mở lớp sau khi lưu thành công.";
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

    String fieldHint(Life life,long generation,boolean safe,String direction){
        String progress=hint(life,generation);
        if(progress==null)return null;
        Attempt attempt=attempts.get(life);
        if(attempt!=null && attempt.blade && attempt.dodge)return progress;
        if(safe)progress+=" Ra khỏi vùng an toàn để luyện tập.";
        if((attempt==null||!attempt.blade)&&direction!=null)progress+="\n"+direction+" · /ashen hunt để tra lại.";
        return progress;
    }
}
