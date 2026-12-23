package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.skills.HitReport;
import com.ashenrealms.rpg.skills.SkillPhase;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import static com.ashenrealms.rpg.listeners.ValtheraTraining.Step.*;
import static com.ashenrealms.rpg.listeners.ValtheraTraining.Result.*;
import java.util.UUID;

public final class Training94 {
    public static void pair(SessionKey key,boolean bladeFirst){
        var trainer=new ValtheraTraining();
        var life=new Life(key,1,UUID.randomUUID());
        var impact=new HitReport.ImpactId(UUID.randomUUID(),SkillPhase.Kind.MELEE,0,UUID.randomUUID());
        var hit=new HitReport(impact,"tutorial_blade",true,life.id(),TargetKind.MOB,"PHYSICAL",
                false,false,false,false,1,0,new StaggerResult(false,0,0,false,0,0),false);
        if(!ValtheraTraining.counts(life,hit) || trainer.advance(life,1,INTRO)!=STARTED
                || trainer.advance(life,1,bladeFirst?BLADE:DODGE)!=(bladeFirst?NEED_DODGE:NEED_BLADE)
                || trainer.advance(life,1,bladeFirst?DODGE:BLADE)!=SUBMIT
                || trainer.advance(life,1,DODGE)!=NONE || trainer.advance(life,1,BLADE)!=NONE)
            throw new AssertionError("training sequence");
        trainer.retire(life);
    }
}
