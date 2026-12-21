package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.valthera.GuardianTrial;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.Contribution;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.Member;
import org.bukkit.Bukkit;
import org.bukkit.boss.*;
import java.util.*;

/** Private encounter feedback. No writes to combat, roster or reward state. */
final class GuardianContributionHud {
    private final Map<Member,BossBar> bars=new HashMap<>();
    private int ticks;
    void tick(GuardianTrial trial,List<Member> present){
        bars.entrySet().removeIf(e->{
            if(present.contains(e.getKey()))return false;
            e.getValue().removeAll();
            return true;
        });
        if(ticks++%5!=0)return;
        for(var member:present){
            var p=Bukkit.getPlayer(member.owner());
            if(p==null || !p.isOnline())continue;
            trial.contribution(member).ifPresent(c->{
                var bar=bars.computeIfAbsent(member,k->Bukkit.createBossBar("",BarColor.YELLOW,BarStyle.SOLID));
                render(bar,c);
                if(!bar.getPlayers().contains(p))bar.addPlayer(p);
            });
        }
    }
    static void render(BossBar bar,Contribution c){
        var title=title(c);
        var progress=Math.min(1.0,c.credited()/c.required());
        var color=c.enough()?BarColor.GREEN:BarColor.YELLOW;
        if(!title.equals(bar.getTitle()))bar.setTitle(title);
        if(color!=bar.getColor())bar.setColor(color);
        if(progress!=bar.getProgress())bar.setProgress(progress);
    }
    static String title(Contribution c){
        if(c.enough())return "Đủ đóng góp · Ở lại trong sân";
        long earned=(long)c.credited();
        String pending=c.pendingAid()>0?" · Hỗ trợ chờ "+(c.pendingAid()<1?"<1":Long.toString((long)c.pendingAid())):"";
        return "Đóng góp "+earned+"/"+c.required()+" · Còn "+(c.required()-earned)+pending;
    }
    void clear(){
        bars.values().forEach(BossBar::removeAll);
        bars.clear();
        ticks=0;
    }
}
