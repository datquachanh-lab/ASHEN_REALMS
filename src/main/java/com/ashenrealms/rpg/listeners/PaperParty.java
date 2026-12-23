package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.listeners.PartyManager.*;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.commands.AshenCommand;
import com.ashenrealms.rpg.gui.TowerDirectory;
import com.ashenrealms.rpg.world.TowerPortal;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;
import org.bukkit.Bukkit;
import org.bukkit.boss.*;
import org.bukkit.entity.Player;
import java.util.*;

final class PaperParty {
    final PartyManager manager=new PartyManager();
    private final PartyMessages messages=new PartyMessages();
    private final PartyReadiness readiness=new PartyReadiness();
    private final PaperCombat combat;
    private final PaperSkills skills;
    private final Map<Seat,BossBar> bars=new HashMap<>();
    PaperParty(PaperCombat combat,PaperSkills skills){this.combat=combat;this.skills=skills;}
    Seat seat(Player p){
        if(p==null || !p.isOnline() || p.isDead())return null;
        var data=combat.data(p);
        var life=skills.admittedLife(p);
        if(life==null || data==null || !data.hasPlayerClass() || data.generation()<=0
                || combat.plugin.getResourceManager().isCustodyPending(p.getUniqueId()))return null;
        return new Seat(life.session(),data.generation());
    }
    Player resolve(Seat s){
        Player p=Bukkit.getPlayer(s.id());
        return s.equals(seat(p))?p:null;
    }
    UUID supportLink(Life owner,Player ally){
        Player caster=Bukkit.getPlayer(owner.id());
        var a=seat(caster);
        var b=seat(ally);
        if(a==null || b==null || caster==ally || caster.getWorld()!=ally.getWorld()
                || !caster.canSee(ally) || !ally.canSee(caster))return null;
        var to=skills.admittedLife(ally);
        if(!skills.fieldSupport(caster,owner) || !skills.fieldSupport(ally,to)
                || combat.extensions().duel(caster,ally) || combat.extensions().duel(ally,caster))return null;
        return manager.supportLink(a,owner,b,to);
    }
    List<Life> fieldAllies(Life owner){
        var a=seat(Bukkit.getPlayer(owner.id()));
        var r=a==null?null:manager.roster(a);
        if(r==null)return List.of();
        List<Life> result=new ArrayList<>();
        for(var member:r.members()){
            if(member.equals(a))continue;
            var p=resolve(member);
            if(supportLink(owner,p)!=null)result.add(skills.admittedLife(p));
        }
        return List.copyOf(result);
    }
    private static boolean visible(Player sender,Player viewer){
        return viewer!=null && viewer.hasPermission(AshenCommand.PERM_PROFILE)
                && sender.canSee(viewer) && viewer.canSee(sender);
    }
    private void broadcast(Player sender,Roster group,String msg){
        if(group==null)return;
        for(var s:group.members()){
            var p=resolve(s);
            if(p!=sender && visible(sender,p))p.sendMessage(ChatNotice.PARTY.line(msg));
        }
    }
    private void share(Player p,Seat actor,Roster group,String text){
        if(group==null || group.members().size()<2){p.sendMessage("§eCần có đồng đội để gửi tin.");return;}
        if(text!=null && !PartyMessages.valid(text)){p.sendMessage("§eNhập tin nhắn một dòng, tối đa 160 ký tự, không kèm mã màu.");return;}
        var at=p.getLocation();
        var point=new PartyMessages.Rally(p.getWorld().getName(),at.getBlockX(),at.getBlockY(),at.getBlockZ());
        if(text==null && TowerPortal.place(point.world())==null){p.sendMessage("§eChỉ gửi điểm tập hợp trong Tháp và Nexus.");return;}
        var audience=PartyMessages.audience(manager,actor,group,this::resolve,viewer->visible(p,viewer)
                && (text!=null || TowerPortal.place(viewer.getWorld().getName())!=null));
        if(audience.isEmpty()){p.sendMessage("§eChưa có đồng đội sẵn sàng nhận tin.");return;}
        if(!messages.allow(actor,Bukkit.getCurrentTick())){p.sendMessage("§eĐợi một giây trước khi gửi tiếp.");return;}
        var prefix=Component.text("[Tổ đội] "+p.getName()+" › ",NamedTextColor.GOLD);
        for(var viewer:audience){
            var loc=viewer.getLocation();
            var body=text!=null?text:point.describe(viewer.getWorld().getName(),loc.getBlockX(),loc.getBlockY(),loc.getBlockZ());
            viewer.sendMessage(prefix.append(Component.text(body,text==null?NamedTextColor.AQUA:NamedTextColor.WHITE)));
        }
        p.sendMessage(prefix.append(Component.text(text!=null?text:"Đã báo điểm tập hợp cho "+audience.size()+" đồng đội.",NamedTextColor.WHITE)));
    }
    private void announceReady(Player player,Seat actor,Roster group){
        if(group==null){player.sendMessage("§eCần có tổ đội để báo sẵn sàng.");return;}
        var life=skills.admittedLife(player);
        var arena=skills.readinessArena(player,life);
        if(arena==null){
            player.sendMessage("§eHãy kiểm tra tại tầng muốn đánh Guardian thường, ngoài giao tranh và trước khi đăng ký.");
            return;
        }
        var request=readiness.begin(actor,life,group,Bukkit.getCurrentTick());
        if(request==null){player.sendMessage("§eChờ 5 giây giữa hai lần kiểm tra.");return;}
        skills.checkPartyKey(arena,request,(ok,error)->{
            if(resolve(actor)!=player || skills.readinessArena(player,life)!=arena)return;
            boolean verified=error==null && Boolean.TRUE.equals(ok);
            if(!readiness.finish(request,seat(player),skills.admittedLife(player),manager.roster(actor),
                    Bukkit.getCurrentTick(),verified))return;
            if(error!=null || ok==null){player.sendMessage("§eChưa đọc được sổ chìa khóa. Hãy thử lại sau.");return;}
            if(!verified){player.sendMessage(arena.missingKey());return;}
            player.sendMessage("§aCó chìa khóa Guardian thường · Đã báo sẵn sàng trong 60 giây. Vẫn cần tự đăng ký tại sân.");
            for(var other:PartyMessages.audience(manager,actor,group,this::resolve,
                    p->p.getWorld()==player.getWorld() && visible(player,p)))
                other.sendMessage(ChatNotice.PARTY.line(player.getName()+" sẵn sàng đánh Guardian thường. Kiểm tra bằng §b/ashen party list"));
        });
    }
    private void announceStage(Player player,Seat actor,Roster group){
        if(group==null){player.sendMessage("§eCần có tổ đội để báo chặng.");return;}
        if(!skills.endlessActive()){player.sendMessage("§eTháp Vô Tận chưa mở.");return;}
        var life=skills.admittedLife(player);
        if(!skills.canReportStage(player,life)){
            player.sendMessage("§eCần cấp 50, chế độ Sinh tồn và ngoài giao tranh tại Nexus hoặc một tầng Tháp.");
            return;
        }
        var request=readiness.begin(actor,life,group,Bukkit.getCurrentTick(),true);
        if(request==null){player.sendMessage("§eChờ 5 giây giữa hai lần kiểm tra.");return;}
        skills.checkPartyStage(request,(step,error)->{
            if(resolve(actor)!=player || !skills.canReportStage(player,life))return;
            Long stage=error==null && step!=null?step.number():null;
            if(!readiness.finishStage(request,seat(player),skills.admittedLife(player),manager.roster(actor),
                    Bukkit.getCurrentTick(),stage))return;
            if(stage==null){
                player.sendMessage("§eChưa xác minh được chặng. Kiểm tra đủ bảy ấn và tiến độ tại Eternal Nexus.");
                return;
            }
            String world=TowerPortal.FLOORS.get(step.floor()-1);
            player.sendMessage("§d"+step.label()+" · "+TowerPortal.place(world).label());
            if(world.equals(player.getWorld().getName()))player.sendMessage("§b/ashen hunt endless để tìm ô giữa.");
            else{
                if(!TowerPortal.HUB.equals(player.getWorld().getName()))player.sendMessage("§bGõ /ashen tower để về Nexus trước.");
                player.sendMessage(TowerDirectory.floorLink(step.floor())
                        .append(Component.text(" · Qua cổng rồi gõ /ashen hunt endless.",NamedTextColor.GRAY)));
            }
            for(var other:PartyMessages.audience(manager,actor,group,this::resolve,
                    p->p.getWorld()==player.getWorld() && visible(player,p)))
                other.sendMessage("§6✦ Tổ đội §f· "+player.getName()+" · "+step.label()+" · /ashen party list");
        });
    }
    private static final String HELP="§e/ashen party create | invite <tên> | accept <tên> | decline <tên> | rejoin | leave | promote <tên> | kick <tên> | list | chat <tin> | rally | ready | endless";
    private void manage(Player p,Seat actor,Roster group,String name,Leadership action){
        if(group==null || !group.leader().equals(actor)){
            p.sendMessage("§eChỉ đội trưởng được quản lý thành viên.");return;
        }
        Player other=Bukkit.getPlayerExact(name);
        var target=visible(p,other) && other!=p?seat(other):null;
        var result=manager.manage(group,actor,target,action,member->{
            var viewer=resolve(member);
            return visible(p,viewer) && visible(other,viewer) && skills.partyChangeReady(viewer);
        });
        if(result!=Result.OK){
            p.sendMessage(result==Result.BUSY
                    ?"§eChờ cả đội sẵn sàng, ngoài giao tranh và không đăng ký Guardian."
                    :"§eHãy chọn đồng đội khác trong /ashen party list.");return;
        }
        String message=other.getName()+(action==Leadership.PROMOTE?" là đội trưởng mới.":" đã được đưa ra khỏi đội.");
        p.sendMessage("§a"+message+" §7Lời mời đang chờ đã hủy.");
        broadcast(p,group,message+" Cần báo sẵn sàng lại.");
    }
    void command(Player p,String[] args){
        var actor=seat(p);
        if(actor==null){p.sendMessage("§eChọn lớp và đợi nhân vật sẵn sàng.");return;}
        var group=manager.roster(actor);
        String action=args.length==1?"list":args[1].toLowerCase(Locale.ROOT);
        if(action.equals("chat") && args.length>=3){
            share(p,actor,group,String.join(" ",Arrays.copyOfRange(args,2,args.length)));return;
        }
        if(action.equals("rally") && args.length==2){share(p,actor,group,null);return;}
        if(action.equals("ready") && args.length==2){announceReady(p,actor,group);return;}
        if(action.equals("aetherion") && args.length==2){skills.joinAetherion(p);return;}
        if(action.equals("endless") && args.length==2){announceStage(p,actor,group);return;}
        if(action.equals("list") && args.length<=2){
            if(group==null){
                if(manager.returnTarget(actor,Bukkit.getCurrentTick())!=null){
                    p.sendMessage("§eBạn vừa ngắt kết nối. §fGõ /ashen party rejoin để trở lại đội cũ.");
                    return;
                }
                p.sendMessage("§eBạn chưa có tổ đội. §fGõ /ashen party create để lập đội hoặc /ashen party accept <tên> để nhận lời mời.");
                return;
            }
            p.sendMessage("§6Tổ đội "+group.members().size()+"/5 · Mỗi người phải tự đăng ký tại sân Guardian.");
            if(actor.equals(group.leader()) && group.members().size()>1)
                p.sendMessage("§7/ashen party promote <tên> · Chuyển đội trưởng · /ashen party kick <tên> · Mời ra khỏi đội");
            p.sendMessage("§7/ashen party chat <tin> · /ashen party rally để báo điểm tập hợp");
            p.sendMessage("§7/ashen party ready · Kiểm chìa khóa và báo sẵn sàng cùng tầng trong 60 giây.");
            boolean seasonal=skills.endlessActive();
            if(seasonal)p.sendMessage("§7/ashen party endless · Chia sẻ chặng Vô Tận trong 60 giây thay cho báo sẵn sàng thường.");
            var stages=new ArrayList<Long>();
            for(var s:group.members()){
                var member=resolve(s);
                String label="Đang vắng";
                if(member==p || visible(p,member)){
                    label=member.getName();
                    if(member.getWorld()!=p.getWorld())label+=" §7· Khác thế giới";
                    else if(readiness.reported(s,skills.admittedLife(member),group,Bukkit.getCurrentTick()))
                        label+=" §a· Đã báo sẵn sàng";
                    else if(seasonal){
                        var stage=readiness.stage(s,skills.admittedLife(member),group,Bukkit.getCurrentTick());
                        if(stage!=null){
                            stages.add(stage);
                            label+=" §d· Vô Tận · Vòng "+((stage-1)/7+1)+" · Tầng "+((stage-1)%7+1);
                        }
                    }
                }
                p.sendMessage((s.equals(group.leader())?"§6★ ":"§f• ")+label);
            }
            if(!stages.isEmpty())p.sendMessage(PartyReadiness.comparison(group.members().size(),stages));
            return;
        }
        if(skills.guardianParty(skills.admittedLife(p))!=null){
            p.sendMessage("§eĐợi trận Guardian kết thúc để đổi đội.");return;
        }
        Result result;
        if(args.length==3 && (action.equals("promote") || action.equals("kick"))){
            manage(p,actor,group,args[2],action.equals("promote")?Leadership.PROMOTE:Leadership.KICK);
            return;
        }
        if(args.length==2 && action.equals("rejoin")){
            if(group!=null){p.sendMessage("§eBạn đã ở trong đội. Dùng /ashen party list để xem thành viên.");return;}
            int tick=Bukkit.getCurrentTick();
            var previous=manager.returnTarget(actor,tick);
            if(previous==null){
                p.sendMessage("§eKhông còn lượt trở lại đội. Hãy xin lời mời mới.");return;
            }
            for(var member:previous.members()){
                var other=resolve(member);
                if(!visible(p,other) || skills.guardianParty(skills.admittedLife(other))!=null){
                    p.sendMessage("§eĐội cũ chưa sẵn sàng.");return;
                }
            }
            if(manager.rejoin(actor,previous,tick)){
                p.sendMessage(ChatNotice.PARTY.line("Đã trở lại tổ đội."));
                broadcast(p,manager.roster(actor),p.getName()+" đã trở lại đội.");
            }else p.sendMessage("§eĐội đã thay đổi. Hãy xin lời mời mới.");
            return;
        }else if(args.length==2 && action.equals("create")){
            result=manager.create(actor);
            if(result==Result.OK)p.sendMessage("§aĐã lập đội riêng. Dùng /ashen party invite <tên> hoặc đăng ký một mình.");
        }else if(args.length==2 && action.equals("leave")){
            result=manager.leave(actor);
            if(result==Result.OK){
                p.sendMessage("§eĐã rời tổ đội.");
                broadcast(p,group,p.getName()+" đã rời đội. Xem đội trưởng bằng /ashen party.");
            }
        }else if((args.length==3 && action.equals("invite"))
                || ((args.length==3 || args.length==4) && (action.equals("accept") || action.equals("decline")))){
            var other=Bukkit.getPlayerExact(args[2]);
            if(other==null || other==p || !p.canSee(other) || !other.canSee(p) || other.getWorld()!=p.getWorld()
                    || !other.hasPermission(com.ashenrealms.rpg.commands.AshenCommand.PERM_PROFILE)){
                p.sendMessage("§eCần một người chơi khác trong cùng thế giới.");return;
            }
            var target=seat(other);
            if(target==null || skills.guardianParty(skills.admittedLife(other))!=null){
                p.sendMessage("§eNgười chơi chưa sẵn sàng.");return;
            }
            int now=Bukkit.getCurrentTick();
            if(action.equals("invite")){
                result=manager.invite(actor,target,now);
                if(result==Result.OK){
                    p.sendMessage("§aĐã mời "+other.getName()+".");
                    other.sendMessage(InviteMessage.party(p.getName(),manager.tokenFor(target)));
                }
            }else{
                boolean accept=action.equals("accept");
                result=manager.answer(actor,target,now,accept,args.length==4?args[3]:null);
                if(result==Result.OK){
                    if(accept){
                        p.sendMessage(ChatNotice.PARTY.line("Đã vào đội. Dùng §b/ashen party chat <tin> §fhoặc §b/ashen party rally"));
                        broadcast(p,manager.roster(actor),p.getName()+" đã vào đội.");
                    }
                    else p.sendMessage("§eĐã từ chối lời mời.");
                }
            }
        }else{p.sendMessage(HELP);return;}
        if(result!=Result.OK)p.sendMessage("§e"+switch(result){
            case NOT_LEADER -> "Chỉ đội trưởng được mời. Tạo đội bằng /ashen party create.";
            case FULL -> "Đội đã đủ năm người.";
            case EXPIRED -> "Không có lời mời hợp lệ từ người này.";
            case BUSY -> "Đã có đội hoặc đang có lời mời khác.";
            default -> "Bạn chưa có đội.";
        });
    }
    static int percent(double hp,double max){
        if(!Double.isFinite(hp)||!Double.isFinite(max)||max<=0||hp<0)return -1;
        return hp==0?0:Math.clamp((int)Math.round(hp/max*100),1,100);
    }
    record Vital(String name,int hp){}

    static String healthTitle(List<Vital> shown){
        int limit=switch(shown.size()){case 1->16;case 2->13;case 3->9;default->6;};
        String[] labels=new String[shown.size()];
        for(int i=0;i<labels.length;i++){
            String name=shown.get(i).name();
            labels[i]=name.length()<=limit?name:name.substring(0,limit-3)+"…"+name.substring(name.length()-2);
        }
        var line=new StringJoiner("  ","§6✦ ","");
        for(int i=0;i<labels.length;i++){
            String label=labels[i];
            for(int j=0;j<labels.length;j++){
                if(i!=j && label.equalsIgnoreCase(labels[j])){
                    label=label.substring(0,Math.min(limit-2,label.length()))+"#"+(i+1);
                    break;
                }
            }
            int hp=shown.get(i).hp();
            line.add((hp<30?"§c":hp<60?"§e":"§a")+label+" "+hp+"%");
        }
        return line.toString();
    }

    void tick(int tick){
        if(tick%10!=0)return;
        manager.prune(tick);
        readiness.prune(tick);
        var resources=combat.plugin.getResourceManager();
        var visible=new HashSet<Seat>();
        for(var roster:manager.teams()){
            if(roster.members().size()<2)continue;
            for(var s:roster.members()){
                Player viewer=resolve(s);
                if(viewer==null)continue;
                var shown=new ArrayList<Vital>(4);
                int lowest=100;
                for(var mate:roster.members()){
                    if(mate.equals(s))continue;
                    Player p=resolve(mate);
                    if(p==null || viewer.getWorld()!=p.getWorld() || !visible(p,viewer) || !resources.hasActiveEntry(mate.id()))continue;
                    int hp=percent(resources.getCurrent(mate.id(),ResourceType.HP),resources.getMax(mate.id(),ResourceType.HP));
                    if(hp<0)continue;
                    lowest=Math.min(lowest,hp);
                    shown.add(new Vital(p.getName(),hp));
                }
                if(shown.isEmpty())continue;
                visible.add(s);
                String title=healthTitle(shown);
                BossBar bar=bars.computeIfAbsent(s,k->Bukkit.createBossBar(title,BarColor.GREEN,BarStyle.SOLID));
                if(!title.equals(bar.getTitle()))bar.setTitle(title);
                var color=lowest<30?BarColor.RED:lowest<60?BarColor.YELLOW:BarColor.GREEN;
                if(bar.getColor()!=color)bar.setColor(color);
                if(bar.getProgress()!=lowest/100.0)bar.setProgress(lowest/100.0);
                if(!bar.getPlayers().contains(viewer))bar.addPlayer(viewer);
            }
        }
        bars.entrySet().removeIf(e->{if(visible.contains(e.getKey()))return false;e.getValue().removeAll();return true;});
    }
    void signed(SessionKey key){readiness.quit(key);}
    void quit(SessionKey key){
        readiness.quit(key);
        messages.quit(key);
        manager.disconnect(key,Bukkit.getCurrentTick());
        bars.entrySet().removeIf(e->{if(!e.getKey().session().equals(key))return false;e.getValue().removeAll();return true;});
    }
    void close(){bars.values().forEach(BossBar::removeAll);bars.clear();manager.clear();messages.clear();readiness.clear();}
}
