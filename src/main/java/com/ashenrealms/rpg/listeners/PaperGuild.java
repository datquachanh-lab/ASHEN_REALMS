package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.GuildManager;
import com.ashenrealms.rpg.character.GuildVault;
import com.ashenrealms.rpg.character.GuildManager.*;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.commands.AshenCommand;
import org.bukkit.Bukkit;
import org.bukkit.entity.Player;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import net.kyori.adventure.text.Component;

final class PaperGuild {
    private final PaperCombat combat;
    private final PaperSkills skills;
    private final Map<Member,Invitation> offers=new HashMap<>();
    static Invitation takeOffer(Map<Member,Invitation> inbox,Member guest,String token,int tick){
        var offer=inbox.get(guest);
        if(offer==null || token!=null && !offer.token().toString().equals(token))return null;
        inbox.remove(guest);
        return offer.valid(tick)?offer:null;
    }
    private final Map<Member,Integer> sent=new HashMap<>();
    private final Set<Member> pending=new HashSet<>();
    sealed interface Preview permits Transfer,Kick,Dissolve {
        UUID id();
        Guild guild();
        int tick();
    }
    record Transfer(UUID id,Guild guild,Member target,boolean deposit,String material,int count,int tick) implements Preview {}
    record Dissolve(UUID id,Guild guild,int tick) implements Preview {}
    record Kick(Removal review,Guild guild,int tick) implements Preview {
        public UUID id(){return review.token();}
    }
    // Main thread only. A superseded chat button cannot consume the current action.
    static final class Confirmations {
        private final Map<Member,Preview> previews=new HashMap<>();
        void put(Member actor,Preview preview){previews.put(actor,preview);}
        boolean publishKick(Member actor,Life requested,Life current,Kick kick,int tick){
            return publish(actor,requested,current,kick,tick);
        }
        boolean publish(Member actor,Life requested,Life current,Preview preview,int tick){
            if(requested==null || requested!=current || !actor.session().equals(current.session())
                    || !preview.guild().leads(actor)
                    || Integer.compareUnsigned(tick-preview.tick(),400)>=0)return false;
            put(actor,preview);
            return true;
        }
        void clear(Member actor){previews.remove(actor);}
        void quit(SessionKey key){
            previews.entrySet().removeIf(e->e.getKey().session().equals(key)
                    ||e.getValue() instanceof Transfer t && t.target().session().equals(key));
        }
        <T extends Preview> T take(Member actor,Guild guild,Class<T> type,String token,int tick){
            var current=previews.get(actor);
            if(current==null)return null;
            if(!current.guild().equals(guild)||Integer.compareUnsigned(tick-current.tick(),400)>=0){
                clear(actor);
                return null;
            }
            if(!type.isInstance(current)||!current.id().toString().equals(token))return null;
            clear(actor);
            return type.cast(current);
        }
    }
    private final Confirmations confirmations=new Confirmations();
    private GuildManager guilds;
    private static final String HELP="§6/ashen guild §fcreate <tên> | invite <người> | accept | decline | list | reputation | chat <tin> | vault | kick <tên offline> | leave";
    PaperGuild(PaperCombat combat,PaperSkills skills){this.combat=combat;this.skills=skills;}
    Member member(Player p){
        if(p==null||!p.isOnline()||p.isDead()||!p.hasPermission(AshenCommand.PERM_PROFILE))return null;
        var life=skills.admittedLife(p);
        var row=combat.data(p);
        if(life==null||row==null||!row.hasPlayerClass()||!row.isTutorialCompleted()
                ||combat.plugin.getResourceManager().isCustodyPending(p.getUniqueId()))return null;
        return new Member(life.session(),row.generation());
    }
    void retireVisit(SessionKey key){
        confirmations.quit(key);
    }
    void quit(SessionKey key){
        offers.entrySet().removeIf(e->e.getKey().session().equals(key)||e.getValue().leader().session().equals(key));
        sent.keySet().removeIf(m->m.session().equals(key));
        pending.removeIf(m->m.session().equals(key));
        retireVisit(key);
    }
    void command(Player p,String[] args){
        Member m=member(p);
        if(m==null||pending.contains(m)){p.sendMessage("§eĐợi nhân vật sẵn sàng.");return;}
        if(guilds==null)guilds=new GuildManager(combat.plugin.getDatabaseManager(),combat.plugin.getCharacterManager());
        var guild=GuildManager.parse(combat.data(p).getGuildId());
        String action=args.length<2?"list":args[1].toLowerCase(Locale.ROOT);
        int tick=Bukkit.getCurrentTick();
        if(action.equals("chat")&&args.length>=3&&guild!=null){
            String msg=String.join(" ",Arrays.copyOfRange(args,2,args.length));
            if(msg.isBlank()||msg.length()>160||msg.indexOf('§')>=0||msg.chars().anyMatch(Character::isISOControl)
                    ||Integer.compareUnsigned(tick-sent.getOrDefault(m,tick-20),20)<0){
                p.sendMessage("§eTối đa 160 ký tự và một tin mỗi giây.");return;
            }
            sent.put(m,tick);
            Component text=Component.text("["+guild.name()+"] "+p.getName()+" › "+msg);
            for(var viewer:Bukkit.getOnlinePlayers()){
                if(member(viewer)!=null && viewer.canSee(p) && guild.key().equals(combat.data(viewer).getGuildId()))
                    viewer.sendMessage(text);
            }
            return;
        }
        if(action.equals("reputation")&&args.length==2){
            if(guild==null){p.sendMessage("§eBạn chưa có bang.");return;}
            var cfg=combat.plugin.getConfig();
            if(!cfg.getBoolean("eternal-council.enabled",false)||!cfg.getBoolean("eternal-council.reputation",false)){
                p.sendMessage("§eSổ danh vọng chưa mở.");return;
            }
            respond(p,m,guilds.reputation(m,guild).exceptionally(error->null),summary->{
                if(!guild.key().equals(combat.data(p).getGuildId()))return;
                if(summary==null){p.sendMessage("§eChưa xác minh được danh vọng của bang.");return;}
                p.sendMessage("§6"+guild.name()+" · Danh vọng của "+summary.members()+" thành viên hiện tại");
                for(var faction:com.ashenrealms.rpg.world.valthera.EternalCouncil.Faction.values()){
                    var row=summary.factions().get(faction);
                    if(row!=null)p.sendMessage("§b"+faction.title+" §7· "+row.members()+" người §f· "+row.points()+" điểm");
                }
                p.sendMessage("§7Chưa chọn phe · "+summary.unpledged()+" người. Điểm cá nhân gồm cả trước khi vào bang.");
            });
            return;
        }
        if(action.equals("list")&&args.length<=2&&guild!=null){
            reply(p,m,guilds.list(m).thenApply(names->names.isEmpty()?"§eChưa xác minh bang.":
                    "§6"+guild.name()+" · "+names.size()+"/30 §f"+String.join(", ",names)));return;
        }
        if(skills.guardianParty(skills.admittedLife(p))!=null){p.sendMessage("§eĐợi trận Guardian kết thúc.");return;}
        if(action.equals("leave")){
            if(guild==null){p.sendMessage("§eBạn chưa có bang đã xác minh.");return;}
            if(guild.leads(m)){disband(p,m,guild,args,tick);return;}
            if(args.length!=2){p.sendMessage(HELP);return;}
            confirmations.clear(m);
            reply(p,m,guilds.leave(m,guild).thenApply(ok->ok?"§aĐã rời bang.":"§eChưa thể rời bang. Hãy kiểm tra lại danh sách."));
            return;
        }
        if(action.equals("kick")&&guild!=null&&guild.leads(m)){
            if(args.length==4&&args[2].equalsIgnoreCase("confirm")){
                var kick=confirmations.take(m,guild,Kick.class,args[3],tick);
                if(kick==null){p.sendMessage("§eXác nhận đã hết hạn hoặc không khớp với phiếu mới nhất.");return;}
                var previous=kick.review();
                reply(p,m,guilds.removeOffline(m,previous,args[3],tick).thenApply(ok->ok?
                        "§aĐã loại "+previous.name()+" khỏi bang. Kho bang giữ nguyên.":"§eXác nhận hết hạn hoặc thành viên đã thay đổi."));
            }else if(args.length==3){
                confirmations.clear(m);
                pending.add(m);
                var visit=skills.admittedLife(p);
                guilds.previewRemoval(m,args[2],tick).whenComplete((review,error)->{
                    if(combat.plugin.isEnabled())Bukkit.getScheduler().runTask(combat.plugin,()->{
                        pending.remove(m);
                        if(!m.equals(member(p)) || visit!=skills.admittedLife(p))return;
                        if(error!=null||review==null){p.sendMessage("§eCần đúng một thành viên khác đang offline trong bang.");return;}
                        if(!confirmations.publishKick(m,visit,skills.admittedLife(p),new Kick(review,guild,tick),Bukkit.getCurrentTick())){
                            p.sendMessage("§ePhiếu đã hết hạn. Hãy kiểm tra lại thành viên.");return;
                        }
                        p.sendMessage("§6"+guild.name()+" · Loại "+review.name()+" · "+review.target()+" · Kho bang giữ nguyên.");
                        p.sendMessage(ChatNotice.confirm("Loại thành viên","/ashen guild kick confirm "+review.token(),true));
                    });
                });
            }else p.sendMessage(HELP);
            return;
        }
        if(guild!=null && action.equals("vault")){
            vault(p,m,guild,args,tick);return;
        }
        if((action.equals("accept")||action.equals("decline"))&&(args.length==2||args.length==3)){
            var offer=takeOffer(offers,m,args.length==3?args[2]:null,tick);
            if(offer==null){p.sendMessage("§eLời mời không còn hiệu lực. Hãy xem tin mời mới nhất.");return;}
            if(action.equals("decline")){p.sendMessage("§eĐã từ chối lời mời vào bang.");return;}
            reply(p,m,guilds.accept(m,offer,tick).thenApply(ok->ok?"§aĐã vào bang.":"§eKhông thể gia nhập. Hãy kiểm tra lại lời mời và sĩ số bang."));
            return;
        }
        confirmations.clear(m);
        if(action.equals("invite")&&args.length==3){
            var other=Bukkit.getPlayerExact(args[2]);
            Member guest=member(other);
            var offer=guest==null?null:guilds.invite(m,guest,tick);
            if(offer==null||!p.canSee(other)||!other.canSee(p)||offers.containsKey(guest)&&offers.get(guest).valid(tick)){
                p.sendMessage("§eKhông thể gửi lời mời lúc này.");return;
            }
            offers.put(guest,offer);
            other.sendMessage(InviteMessage.guild(p.getName(),guild.name(),offer.token()));
            p.sendMessage("§aĐã gửi lời mời.");return;
        }
        CompletableFuture<Boolean> op;
        String ok;
        if(action.equals("create")&&args.length==3){
            if(GuildManager.clean(args[2])==null){p.sendMessage("§eTên bang gồm 3–20 chữ hoặc số.");return;}
            op=guilds.create(m,args[2]);ok="Đã lập bang.";
        }else{p.sendMessage(HELP);return;}
        reply(p,m,op.thenApply(result->result?"§a"+ok:"§eKhông thể lập bang. Hãy kiểm tra tên và tư cách thành viên."));
    }
    private void disband(Player p,Member actor,Guild guild,String[] args,int tick){
        if(args.length==4 && args[2].equalsIgnoreCase("confirm")){
            var preview=confirmations.take(actor,guild,Dissolve.class,args[3],tick);
            if(preview==null){p.sendMessage("§ePhiếu giải tán đã hết hạn hoặc không khớp.");return;}
            respond(p,actor,guilds.leave(actor,preview.guild()),ok->{
                if(!ok){p.sendMessage("§eBang hoặc kho đã thay đổi. Kiểm tra lại trước khi giải tán.");return;}
                offers.values().removeIf(i->i.leader().equals(actor));
                p.sendMessage("§aĐã giải tán bang "+guild.name()+".");
            });
            return;
        }
        if(args.length!=2){p.sendMessage(HELP);return;}
        confirmations.clear(actor);
        var visit=skills.admittedLife(p);
        respond(p,actor,guilds.inspectClosure(actor,guild),status->{
            if(status!=Closure.READY){
                p.sendMessage(switch(status){
                    case MEMBERS -> "§eBang còn thành viên. Xem /ashen guild list trước khi giải tán.";
                    case STOCK -> "§eKho bang còn tài sản. Xem /ashen guild vault và phân phát hết trước khi giải tán.";
                    default -> "§eChưa xác minh được quyền bang chủ.";
                });
                return;
            }
            var current=skills.admittedLife(p);
            int now=Bukkit.getCurrentTick();
            var ticket=new Dissolve(UUID.randomUUID(),guild,now);
            if(!guild.key().equals(combat.data(p).getGuildId()) || skills.guardianParty(current)!=null
                    || !confirmations.publish(actor,visit,current,ticket,now))return;
            p.sendMessage(ChatNotice.WARNING.line("Giải tán bang "+guild.name()+"? Chỉ còn bạn và kho trống. §cKhông thể hoàn tác."));
            p.sendMessage(ChatNotice.confirm("Xác nhận giải tán","/ashen guild leave confirm "+ticket.id(),true));
        });
    }
    private static final String STORAGE="§6/ashen guild vault §fdeposit <mã> <số> | give <người> <mã> <số> | history [mã phiếu]";
    private void vault(Player p,Member actor,Guild guild,String[] args,int tick){
        if(args.length>=3 && args[2].equalsIgnoreCase("history")){
            ReceiptLinks.Query query;
            try{query=ReceiptLinks.VAULT.parse(args);}
            catch(IllegalArgumentException bad){p.sendMessage("§eCần mã đầy đủ để tra cứu.");return;}
            respond(p,actor,guilds.vault().historyPage(guild,actor,query.exact(),query.before()),page->{
                var entries=page.entries();
                var lines=new StringJoiner("\n");
                lines.add("§6Kho "+guild.name()+(query.exact()==null?" · Cá nhân · tối đa 5 trong 64 biên nhận":" · Đối chiếu"));
                if(entries.isEmpty())lines.add("§7Chưa thấy phiếu trong phạm vi tra cứu. Không tự chuyển lại.");
                for(var entry:entries)lines.add((entry.deposit()?"§aGóp vào kho":"§bPhát từ kho")
                        +" · "+entry.material()+" × "+entry.quantity()+" §7"+entry.tx());
                p.sendMessage(lines.toString());
                if(query.before()!=null || page.before()!=null)
                    p.sendMessage(ReceiptLinks.VAULT.controls(query,page.before()));
            });return;
        }
        if(args.length==2){
            confirmations.clear(actor);
            reply(p,actor,guilds.vault().view(guild,actor).thenApply(stock->{
                var lines=new StringJoiner("\n");
                lines.add("§6Kho "+guild.name()+(stock.isEmpty()?" · Trống":""));
                stock.forEach((id,count)->lines.add("§f"+id+" × "+count));
                return lines+"\n"+STORAGE+"\n§7mat_floor_01–14 · stone_t1–7 · mảnh và hòm săn · Chỉ bang chủ được phân phát.";
            }));return;
        }
        if(args[2].equalsIgnoreCase("confirm")){
            var old=confirmations.take(actor,guild,Transfer.class,args.length==4?args[3]:null,tick);
            if(old==null){
                p.sendMessage("§ePhiếu đã hết hạn hoặc thay đổi.");return;
            }
            var player=Bukkit.getPlayer(old.target.id());
            if(!old.target.equals(member(player))||!p.canSee(player)||skills.guardianParty(skills.admittedLife(player))!=null){
                p.sendMessage("§eNgười nhận chưa sẵn sàng.");return;
            }
            reply(p,actor,guilds.vault().move(old.id,guild,actor,old.target,old.deposit,old.material,old.count)
                    .thenApply(result->switch(result){
                        case APPLIED -> "§aĐã chuyển "+old.count+" "+old.material+" · "+old.id;
                        case REPLAY -> "§eĐã xử lý trước đó.";
                        case DENIED -> "§eThành viên hoặc quyền đã thay đổi.";
                        case INSUFFICIENT -> "§eSố dư không đủ.";
                        case LIMIT -> "§eSố dư vượt giới hạn.";
                    }));return;
        }
        confirmations.clear(actor);
        boolean deposit=args.length==5&&args[2].equalsIgnoreCase("deposit");
        if(!deposit && !(args.length==6&&args[2].equalsIgnoreCase("give")&&guild.leads(actor))){
            p.sendMessage(STORAGE);return;
        }
        var player=deposit?p:Bukkit.getPlayerExact(args[3]);
        var target=member(player);
        String id=args[args.length-2],qty=args[args.length-1];
        if(target==null||!p.canSee(player)||!guild.key().equals(combat.data(player).getGuildId())
                ||!GuildVault.allowed(id)||!qty.matches("[1-9][0-9]{0,3}")){
            p.sendMessage("§eCần thành viên online cùng bang, mã hợp lệ và số lượng 1–9999.");return;
        }
        var preview=new Transfer(UUID.randomUUID(),guild,target,deposit,id,Integer.parseInt(qty),tick);
        confirmations.put(actor,preview);
        p.sendMessage("§7Mã phiếu "+preview.id);
        p.sendMessage("§6"+guild.name()+" · "+(deposit?"Đóng góp vào kho":"Phân phát cho "+player.getName())+" · "+id+" × "+qty);
        p.sendMessage(ChatNotice.confirm(deposit?"Gửi vào kho":"Phân phát","/ashen guild vault confirm "+preview.id,false));
    }
    private void reply(Player p,Member m,CompletableFuture<String> op){
        respond(p,m,op,p::sendMessage);
    }
    private <T> void respond(Player p,Member m,CompletableFuture<T> op,java.util.function.Consumer<T> display){
        pending.add(m);
        op.whenComplete((msg,error)->{
            if(combat.plugin.isEnabled())Bukkit.getScheduler().runTask(combat.plugin,()->{
                pending.remove(m);
                if(!m.equals(member(p)))return;
                if(error==null)display.accept(msg);
                else p.sendMessage(ChatNotice.WARNING.line("Chưa xác minh kết quả. Dừng giao dịch và đối soát trước khi thử lại."));
            });
        });
    }
}
