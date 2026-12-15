package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.skills.*;
import com.ashenrealms.rpg.skills.SkillPorts.*;
import java.util.function.Consumer;
import java.util.function.Supplier;

/** Common admission path for interaction, entity interaction and damage fallback. */
public final class PaperCastInput {
    private final SkillHotbar.Input clicks=new SkillHotbar.Input();
    public boolean dispatch(int tick,int index,boolean left,boolean main,SkillHotbar.Binding binding,boolean authentic,
                            Supplier<Actor> current,CombatSkillBridge bridge,Consumer<Cast> track,Consumer<Actor> tutorial) {
        if(binding==null || !authentic)return false;
        Actor actor=current.get();
        if(actor==null || !clicks.admit(tick,actor.life().id(),index,left,main,binding,true))return false;
        if(binding.skill().equals("tutorial_blade")) {
            if(index==0 && actor.race()!=null && actor.profession().isEmpty()) tutorial.accept(actor);
        } else bridge.casts().start(actor,index+1,binding.skill()).ifPresent(t->track.accept(t.cast()));
        return true;
    }
}
