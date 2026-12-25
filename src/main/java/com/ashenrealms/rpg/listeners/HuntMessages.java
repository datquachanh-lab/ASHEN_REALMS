package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.items.ItemRegistry;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.valthera.ValtheraLoot.*;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.event.ClickEvent;
import java.util.*;
import java.util.function.BiConsumer;
import static net.kyori.adventure.text.format.NamedTextColor.*;

/** Transient feedback only. A receipt is never a request for inventory delivery. */
final class HuntMessages {
    record Award(UUID receipt,long generation,long xp,long sharedXp,long gold,Map<String,Integer> drops) {
        Award { drops=Map.copyOf(drops); }
    }

    static void distribute(Map<UUID,Life> audience,Kill kill,PaidHunt paid,BiConsumer<Life,Award> post) {
        var result=paid.finisher();
        if(!result.creditedNow() || !kill.matches(result))return;
        var finisher=audience.get(kill.owner());
        if(finisher==null || !finisher.id().equals(kill.owner()))return;
        post.accept(finisher,new Award(result.receipt(),kill.generation(),result.xp(),0,result.gold(),result.materials()));
        for(var share:paid.shares()){
            var life=audience.get(share.recipient());
            if(life!=null && life.id().equals(share.recipient()) && !life.id().equals(kill.owner())
                    && life.world().equals(finisher.world()) && (share.xp()>0 || share.gold()>0 || !share.materials().isEmpty()))
                post.accept(life,new Award(result.receipt(),share.generation(),0,share.xp(),share.gold(),share.materials()));
        }
    }

    static final class Total {
        private final long generation;
        private final int start;
        private final Set<UUID> seen=new HashSet<>();
        private final Map<String,Long> drops=new TreeMap<>();
        private long xp,shared,gold;
        Total(long generation,int start){this.generation=generation;this.start=start;}
        long generation(){return generation;}

        private void add(Award award){
            if(!seen.add(award.receipt()))return;
            xp+=award.xp();
            shared+=award.sharedXp();
            gold+=award.gold();
            award.drops().forEach((id,count)->drops.merge(id,count.longValue(),Long::sum));
        }

        Component message(ItemRegistry items){
            var line=ChatNotice.REWARD.heading("Săn quái");
            if(xp>0)line=line.append(Component.text("  +"+xp+" XP",GREEN));
            if(shared>0)line=line.append(Component.text("  +"+shared+" XP đội",AQUA));
            if(gold>0)line=line.append(Component.text("  +"+gold+" vàng",GOLD));
            var list=new ArrayList<String>();
            drops.forEach((id,count)->{
                String label=items==null?id:items.findMaterial(id).map(m->m.displayName())
                        .orElseGet(()->items.findStoneById(id).map(s->"Đá "+s.tier()).orElse(id));
                if(com.ashenrealms.rpg.world.valthera.BossFragments.tradable(id)){
                    var parts=id.split("_");
                    label=(parts[0].equals("chest")?"Hòm săn":(parts[0].equals("key")?"Mảnh chìa B":"Mảnh triệu hồi B")+parts[2])+" T"+parts[1];
                }
                list.add(label+" ×"+count);
            });
            if(!list.isEmpty())line=line.append(Component.newline())
                    .append(Component.text("  ◆ "+String.join(" · ",list),YELLOW));
            if(drops.keySet().stream().anyMatch(com.ashenrealms.rpg.world.valthera.BossFragments::tradable))
                line=line.append(Component.text(" [Mảnh & hòm]",GOLD).clickEvent(ClickEvent.runCommand("/ashen hunt keys")));
            return line.append(Component.text(" [Nhật ký]",AQUA)
                    .hoverEvent(Component.text("Xem các phần thưởng đã lưu",YELLOW))
                    .clickEvent(ClickEvent.runCommand("/ashen hunt history")));
        }
    }

    private final Map<Life,Total> pending=new HashMap<>();
    void offer(Life life,Award award,int tick){
        if(award.generation()<=0 || award.xp()<0 || award.sharedXp()<0 || award.gold()<0
                || award.xp()==0 && award.sharedXp()==0 && award.gold()==0 && award.drops().isEmpty())return;
        var total=pending.computeIfAbsent(life,l->new Total(award.generation(),tick));
        if(total.generation==award.generation())total.add(award);
    }

    void flush(int tick,BiConsumer<Life,Total> send){
        if(pending.isEmpty())return;
        List<Life> due=null;
        for(var entry:pending.entrySet()){
            if(tick-entry.getValue().start<40)continue;
            if(due==null)due=new ArrayList<>();
            due.add(entry.getKey());
        }
        if(due!=null)for(var life:due){
            var total=pending.remove(life);
            if(total!=null)send.accept(life,total);
        }
    }
    void retire(Life life){pending.remove(life);}
    void clear(){pending.clear();}
}
