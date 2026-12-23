package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.skills.SkillPorts.Life;
import java.util.*;
import net.kyori.adventure.text.Component;
import org.bukkit.Bukkit;
import org.bukkit.entity.Player;

/** Never changes player UUID, list name, scoreboard, entity or player ordering. */
final class PaperDirectory {
    private final PaperCombat combat;
    private final PaperSkills skills;
    final TowerDisplay cache=new TowerDisplay();
    private final Map<Player,Frame> shown=new IdentityHashMap<>();
    private record Frame(Life life,Component top,Component bottom){}
    private boolean warned;
    PaperDirectory(PaperCombat combat,PaperSkills skills){this.combat=combat;this.skills=skills;}

    void tick(int tick){
        if(tick%10!=0)return;
        try{
            if(!combat.dawnwatchEnabled()||!combat.plugin.getConfig().getBoolean("progression.player-directory",false)){
                if(!shown.isEmpty())close();
                else cache.clear();
                return;
            }
            boolean render=!Bukkit.getPluginManager().isPluginEnabled("TAB");
            for(var p:Bukkit.getOnlinePlayers()){
                Life life=skills.admittedLife(p);
                var row=life==null?null:combat.data(p);
                TowerDisplay.Card card=null;
                if(row!=null&&row.generation()>0&&life.session().sessionEpoch()>0
                        &&p.hasPermission("ashenrpg.profile")&&combat.plugin.getResourceManager().hasActiveEntry(life.id())
                        &&!combat.plugin.getResourceManager().isCustodyPending(life.id())
                        &&combat.plugin.getCharacterManager().sessions().isCurrent(life.id(),life.session().sessionEpoch())){
                    var party=skills.party.manager.roster(new PartyManager.Seat(life.session(),row.generation()));
                    card=TowerDisplay.card(life,row,p.getWorld().getName(),party==null?0:party.members().size());
                }
                var access=combat.plugin.sessionAccess(p);
                if(!access.getAsBoolean())card=null;
                cache.put(p,card,System.nanoTime(),access);
                if(card==null||!render){release(p);continue;}
                var current=shown.get(p);
                if(current==null){
                    if(!blank(p.playerListHeader())||!blank(p.playerListFooter()))continue;
                }else if(!owns(p,current)){shown.remove(p);continue;}
                var next=new Frame(life,card.header(),card.footer());
                if(!next.equals(current)){
                    p.sendPlayerListHeaderAndFooter(next.top,next.bottom);
                    shown.put(p,next);
                }
            }
        }catch(RuntimeException failure){
            cache.clear();
            if(!warned){warned=true;combat.plugin.getLogger().warning("Player directory unavailable: "+failure);}
        }
    }
    private static boolean blank(Component value){return value==null||Component.empty().equals(value);}
    private static boolean owns(Player p,Frame frame){
        return frame.top.equals(p.playerListHeader())&&frame.bottom.equals(p.playerListFooter());
    }
    private void release(Player p){
        var frame=shown.remove(p);
        if(frame!=null&&p.isOnline()&&owns(p,frame))p.sendPlayerListHeaderAndFooter(Component.empty(),Component.empty());
    }
    void retire(Life life){
        cache.retire(life);
        for(var p:List.copyOf(shown.keySet()))if(shown.get(p).life.equals(life))release(p);
    }
    void close(){cache.clear();for(var p:List.copyOf(shown.keySet()))release(p);}
}
