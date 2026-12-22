package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.GuildManager.Member;
import com.ashenrealms.rpg.character.TradeManager;
import com.ashenrealms.rpg.character.TradeManager.*;
import com.ashenrealms.rpg.combat.SessionKey;
import java.util.*;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;
import org.bukkit.Bukkit;
import org.bukkit.entity.Player;

final class PaperTrade {
    private static final String HELP="§6/trade <tên> <mã đưa> <số> <mã nhận> <số>\n§fVí dụ /trade An stone_t3 2 gold 150 · /trade cancel\n§7/trade history [mã đề nghị]";
    private final TradePreviews offers=new TradePreviews();
    private final Set<Member> pending=new HashSet<>();
    private final Set<Member> reading=new HashSet<>();
    private final PaperCombat combat;
    private final PaperSkills skills;
    PaperTrade(PaperCombat combat,PaperSkills skills){this.combat=combat;this.skills=skills;}

    private Member seat(Player p){
        var member=skills.guild.member(p);
        return member==null||skills.guardianParty(skills.admittedLife(p))!=null?null:member;
    }
    private boolean near(Player a,Player b){
        return a!=null&&b!=null&&a!=b&&a.getWorld()==b.getWorld()&&a.canSee(b)&&b.canSee(a)
                &&a.getLocation().distanceSquared(b.getLocation())<=64;
    }
    private void notify(Member m,String message){
        var p=Bukkit.getPlayer(m.id());
        if(m.equals(skills.guild.member(p)))p.sendMessage(message);
    }
    private void cancel(Agreement agreement){
        if(offers.cancel(agreement))closed(agreement,"Đề nghị giao dịch đã đóng.");
    }
    private void closed(Agreement a,String reason){
        String msg=ChatNotice.TRADE.line(reason+" §7· "+a.offer().id());
        notify(a.offer().left(),msg);
        notify(a.offer().right(),msg);
    }
    void retire(SessionKey key){
        var a=offers.retire(key);
        if(a!=null)closed(a,"Đã hủy đề nghị do một bên đổi thế giới, chết hoặc rời phiên.");
    }
    void expire(int tick){
        for(var a:offers.expire(tick))closed(a,"Đề nghị đã hết hạn.");
    }
    private void preview(Player p,Player peer,Leg give,Leg receive,UUID id){
        p.sendMessage("§7Mã đề nghị · "+id);
        p.sendMessage(ChatNotice.TRADE.timed(peer.getName(),30)
                .append(Component.text("\n  − Bạn đưa  "+give,NamedTextColor.RED))
                .append(Component.text("\n  + Bạn nhận  "+receive,NamedTextColor.GREEN))
                .append(Component.newline())
                .append(ChatNotice.action("Xác nhận","/trade confirm "+id,false))
                .append(Component.text("   "))
                .append(ChatNotice.action("Hủy","/trade cancel "+id,true)));
    }
    private void history(Player p,Member m,String[] args){
        ReceiptLinks.Query query;
        try{query=ReceiptLinks.TRADE.parse(args);}
        catch(IllegalArgumentException bad){p.sendMessage("§eCần mã đầy đủ để tra cứu.");return;}
        boolean recent=query.exact()==null;
        if(!reading.add(m)){p.sendMessage("§eĐang tra biên nhận.");return;}
        var service=new TradeManager(combat.plugin.getDatabaseManager(),combat.plugin.getCharacterManager());
        service.historyPage(m,query.exact(),query.before()).whenComplete((page,error)->{
            if(combat.plugin.isEnabled())Bukkit.getScheduler().runTask(combat.plugin,()->{
                reading.remove(m);
                var viewer=Bukkit.getPlayer(m.id());
                if(!m.equals(seat(viewer)))return;
                if(error!=null || combat.plugin.getDatabaseManager().requiresReconciliation()){
                    viewer.sendMessage("§cChưa xác minh được hai biên nhận. Không gửi lại, hãy báo quản trị viên.");return;
                }
                var rows=page.entries();
                if(recent)viewer.sendMessage("§6Tối đa 5 kết quả trong 64 biên nhận · /trade history <mã>");
                if(rows.isEmpty())viewer.sendMessage("§eKhông thấy giao dịch trong phạm vi tra cứu. Nếu chưa rõ kết quả, đừng gửi lại.");
                for(var row:rows)viewer.sendMessage("§7"+row.id()+"\n§cĐã đưa "+row.given()+" §7· §aĐã nhận "+row.received());
                if(query.before()!=null || page.before()!=null)
                    viewer.sendMessage(ReceiptLinks.TRADE.controls(query,page.before()));
            });
        });
    }
    List<String> suggest(Player p,String[] args){
        var actor=seat(p);
        if(actor==null || pending.contains(actor))return List.of();
        var nearby=new ArrayList<String>();
        if(args.length==1 && offers.get(actor)==null){
            for(var other:p.getWorld().getPlayers()){
                if(!other.getName().regionMatches(true,0,args[0],0,args[0].length()) || !near(p,other))continue;
                var target=seat(other);
                if(target!=null && !pending.contains(target) && offers.get(target)==null)nearby.add(other.getName());
            }
        }
        return MarketSuggestions.trade(args,nearby);
    }
    void command(Player p,String[] args){
        if(args.length>=1 && args[0].equalsIgnoreCase("history")){
            var viewer=seat(p);
            if(viewer==null || pending.contains(viewer)){p.sendMessage("§eĐợi nhân vật sẵn sàng.");return;}
            history(p,viewer,args);return;
        }
        int now=Bukkit.getCurrentTick();
        expire(now);
        var m=seat(p);
        if(m==null||pending.contains(m)){p.sendMessage("§eĐợi nhân vật sẵn sàng.");return;}
        var agreement=offers.get(m);
        if(args.length==5){
            Player other=Bukkit.getPlayerExact(args[0]);
            Member target=seat(other);
            if(target==null||!near(p,other)||agreement!=null||offers.get(target)!=null||pending.contains(target)){
                p.sendMessage("§eCần hai người sẵn sàng trong bán kính 8 khối và chưa có giao dịch.");return;
            }
            try{
                var offer=new Offer(UUID.randomUUID(),m,target,new Leg(args[1],Integer.parseInt(args[2])),
                        new Leg(args[3],Integer.parseInt(args[4])),now);
                agreement=new Agreement(offer);
                offers.add(agreement);
                preview(p,other,offer.give(),offer.receive(),offer.id());
                preview(other,p,offer.receive(),offer.give(),offer.id());
            }catch(IllegalArgumentException bad){p.sendMessage(HELP);}
            return;
        }
        if(agreement==null||args.length==0||args.length>2){p.sendMessage(HELP);return;}
        var o=agreement.offer();
        if(args.length==2&&!args[1].equals(o.id().toString())){p.sendMessage("§ePhiếu không còn hiệu lực.");return;}
        if(args[0].equalsIgnoreCase("cancel")){cancel(agreement);return;}
        if(args.length!=2||!args[0].equalsIgnoreCase("confirm")){p.sendMessage(HELP);return;}
        var a=Bukkit.getPlayer(o.left().id());
        var b=Bukkit.getPlayer(o.right().id());
        if(!near(a,b)||!o.left().equals(seat(a))||!o.right().equals(seat(b))){cancel(agreement);return;}
        if(!agreement.confirm(m,o.id(),now)){p.sendMessage("§eChờ người còn lại xác nhận.");return;}
        if(!offers.detach(agreement))return;
        pending.add(o.left());pending.add(o.right());
        var service=new TradeManager(combat.plugin.getDatabaseManager(),combat.plugin.getCharacterManager());
        service.settle(agreement,now).whenComplete((result,error)->{
            if(combat.plugin.isEnabled())Bukkit.getScheduler().runTask(combat.plugin,()->{
                pending.remove(o.left());pending.remove(o.right());
                String msg=error!=null?"§cCần đối soát. Không gửi lại.":switch(result){
                    case APPLIED -> "§aTrao đổi thành công. Xem /trade history";
                    case REPLAY -> "§eGiao dịch đã xử lý.";
                    case INSUFFICIENT -> "§eMột bên không đủ số dư.";
                    case LIMIT -> "§eVượt giới hạn ví.";
                    case DENIED -> "§ePhiên giao dịch không còn hợp lệ.";
                };
                var tag=error!=null?ChatNotice.WARNING:result==Result.APPLIED?ChatNotice.DONE:ChatNotice.TRADE;
                for(var owner:List.of(o.left(),o.right()))notify(owner,tag.line(msg+" §7· "+o.id()));
            });
        });
    }
}
