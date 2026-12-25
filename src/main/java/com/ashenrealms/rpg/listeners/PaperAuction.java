package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.AuctionManager;
import com.ashenrealms.rpg.character.AuctionManager.*;
import com.ashenrealms.rpg.character.GuildManager.Member;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.TowerPortal;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import java.util.function.Consumer;
import org.bukkit.Bukkit;
import org.bukkit.entity.Player;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.event.ClickEvent;
import net.kyori.adventure.text.format.NamedTextColor;

final class PaperAuction {
    private final PaperCombat combat;
    private final PaperSkills skills;
    private final Set<Member> pending=new HashSet<>();
    private final Map<Member,List<Lot>> visible=new HashMap<>();
    private final Map<Member,Ticket> tickets=new HashMap<>();
    enum Intent{POST,BUY,RETURN}
    record Ticket(UUID key,Lot lot,Intent intent,int tick){}
    boolean publishPage(Member m,Life requested,Life current,List<Lot> lots){
        if(requested==null || requested!=current || !m.session().equals(current.session()))return false;
        visible.put(m,List.copyOf(lots));
        return true;
    }
    Ticket select(Member m,String id,int tick){
        for(var lot:visible.getOrDefault(m,List.of())){
            if(lot.id().toString().equals(id))return issue(m,lot,lot.mine(m)?Intent.RETURN:Intent.BUY,tick);
        }
        return null;
    }
    Ticket posting(Member m,Lot lot,int tick){
        if(!lot.mine(m))throw new IllegalArgumentException("Wrong seller");
        visible.remove(m);
        return issue(m,lot,Intent.POST,tick);
    }
    private Ticket issue(Member m,Lot lot,Intent intent,int tick){
        var ticket=new Ticket(UUID.randomUUID(),lot,intent,tick);
        tickets.put(m,ticket);
        return ticket;
    }
    Ticket confirm(Member member,String key,int now){
        return takeConfirmation(tickets,member,key,now);
    }
    // Main thread. An old chat button must never consume a newer offer.
    static Ticket takeConfirmation(Map<Member,Ticket> tickets,Member member,String key,int now){
        var current=tickets.get(member);
        if(current==null)return null;
        if(Integer.compareUnsigned(now-current.tick,400)>=0){
            tickets.remove(member,current);
            return null;
        }
        if(!current.key.toString().equals(key))return null;
        return tickets.remove(member,current)?current:null;
    }
    private static final String HELP="§6/ah §f· /ah mine · /ah history [mã lô]\n§7/ah sell <mã> <số lượng> <tổng vàng> · Ví dụ /ah sell stone_t3 2 150";
    PaperAuction(PaperCombat combat,PaperSkills skills){this.combat=combat;this.skills=skills;}
    void quit(SessionKey key){
        visible.keySet().removeIf(m->m.session().equals(key));
        tickets.keySet().removeIf(m->m.session().equals(key));
    }
    private Member ready(Player p){
        var m=skills.guild.member(p);
        return m!=null&&skills.travelReady(p,skills.admittedLife(p),TowerPortal.HUB)?m:null;
    }
    private static Component link(String label,String command){
        return Component.text(label,NamedTextColor.GOLD).clickEvent(ClickEvent.runCommand("/ah "+command));
    }
    private static String description(Lot lot){
        String total=lot.count()+" × "+lot.asset()+" · "+lot.price()+" vàng cả lô";
        if(lot.count()==1)return total;
        double unit=(double)lot.price()/lot.count();
        if(unit<0.01)return total+" · <0,01 vàng/món";
        return total+" · "+(lot.price()%lot.count()==0?Long.toString(lot.price()/lot.count()):
                "≈"+String.format(Locale.ROOT,"%.2f",unit).replace('.',','))+" vàng/món";
    }
    private static void filters(Player p){
        p.sendMessage("§6Chọn mã hàng · Đơn giá thấp trước · Mua nguyên lô");
        for(int row=0;row<3;row++){
            Component line=Component.text(row==0?"Đá ":"Liệu ",NamedTextColor.GRAY);
            for(int i=1;i<=7;i++){
                int number=row==2?i+7:i;
                String label=row==0?"T"+i:String.format(Locale.ROOT,"%02d",number);
                String id=row==0?"stone_t"+i:"mat_floor_"+label;
                line=line.append(link(" ["+label+"]","find "+id).hoverEvent(Component.text(id)));
            }
            p.sendMessage(line);
        }
        Component floors=Component.text("Mảnh & hòm ",NamedTextColor.GOLD);
        for(int i=1;i<=7;i++)floors=floors.append(link(" [T"+i+"]","find t"+i));
        p.sendMessage(floors);
        p.sendMessage(link("[Tất cả] ","page").append(link("[Lô của bạn]","mine")));
    }
    static Component stockLine(Stock row){
        String id=row.asset();
        return Component.text(id+" × "+row.quantity()+" ",NamedTextColor.WHITE)
                .append(link("[So giá] ","find "+id))
                .append(Component.text("[Bán]",NamedTextColor.GREEN)
                        .hoverEvent(Component.text("Điền số lượng và tổng vàng cả lô"))
                        .clickEvent(ClickEvent.suggestCommand("/ah sell "+id+" ")));
    }
    private static void showWallet(Player p,Wallet wallet,int page){
        int pages=Math.max(1,(wallet.stock().size()+5)/6);
        int current=Math.min(page,pages);
        p.sendMessage("§6Ví cá nhân · "+wallet.gold()+" vàng · "+current+"/"+pages);
        if(wallet.stock().isEmpty())p.sendMessage("§7Chưa có nguyên liệu, đá, hòm hoặc mảnh để bán.");
        int start=(current-1)*6;
        for(var row:wallet.stock().subList(start,Math.min(start+6,wallet.stock().size())))
            p.sendMessage(stockLine(row));
        Component nav=link("[Tìm hàng] ","find").append(link("[Đang bán] ","mine"));
        if(current>1)nav=nav.append(link("[Trước] ","wallet "+(current-1)));
        if(current<pages)nav=nav.append(link("[Sau]","wallet "+(current+1)));
        p.sendMessage(nav);
        p.sendMessage("§7Bán · Điền số lượng rồi tổng vàng cả lô. Hàng ký gửi và kho bang tính riêng.");
    }
    static Component estimate(Intent intent,Lot lot,Quote quote){
        long gold=quote.gold(),stock=quote.stock();
        String verb=switch(intent){case POST->"Đăng bán";case RETURN->"Rút về ví";case BUY->"Mua";};
        if(quote.state()!=QuoteState.READY){
            String reason=switch(quote.state()){
                case CLOSED->"Lô đã đóng. Làm mới bằng /ah.";
                case SHORT_GOLD->"Có "+gold+" vàng · Thiếu "+(lot.price()-gold)+" vàng để mua cả lô.";
                case SHORT_STOCK->"Có "+stock+" · Thiếu "+(lot.count()-stock)+" "+lot.asset()+" để đăng bán.";
                case FULL->"Đã đủ 10 lô. Xem /ah mine.";
                case OVERFLOW->"Ví không còn đủ chỗ nhận cả lô.";
                default->throw new IllegalStateException();
            };
            return ChatNotice.WARNING.heading(reason);
        }
        long afterStock=intent==Intent.POST?Math.subtractExact(stock,lot.count()):Math.addExact(stock,lot.count());
        var line=ChatNotice.MARKET.heading(verb+" · "+description(lot))
                .append(Component.text("\nVí dự kiến · "+lot.asset()+" "+stock+" → "+afterStock,
                        intent==Intent.POST?NamedTextColor.YELLOW:NamedTextColor.GREEN));
        return line.append(Component.text(switch(intent){
            case BUY->"\nVàng "+gold+" → "+(gold-lot.price());
            case POST->"\nVàng giữ nguyên · Chỉ nhận "+lot.price()+" vàng khi bán được.";
            case RETURN->"\nVàng giữ nguyên · Nhận lại hàng ký gửi.";
        },intent==Intent.BUY?NamedTextColor.GOLD:NamedTextColor.GRAY));
    }
    private void preview(Player p,Member m,AuctionManager market,Lot lot,Intent intent){
        var visit=skills.admittedLife(p);
        tickets.remove(m);
        if(intent==Intent.POST)visible.remove(m);
        if(visit==null)return;
        respond(m,p,market.quote(m,lot,intent==Intent.POST),quote->{
            if(visit!=skills.admittedLife(p) || !visit.session().equals(m.session()))return;
            if(combat.plugin.getDatabaseManager().requiresReconciliation()){
                p.sendMessage(ChatNotice.WARNING.line("Chưa xác minh được ví. Không có phiếu mới."));return;
            }
            p.sendMessage(estimate(intent,lot,quote));
            if(quote.state()!=QuoteState.READY)return;
            var ticket=intent==Intent.POST?posting(m,lot,Bukkit.getCurrentTick())
                    :select(m,lot.id().toString(),Bukkit.getCurrentTick());
            if(ticket==null)return;
            p.sendMessage("§7Mã lô · "+lot.id());
            String label=switch(intent){case POST->"Đăng bán";case RETURN->"Rút về ví";case BUY->"Mua";};
            p.sendMessage(ChatNotice.confirm("Xác nhận "+label.toLowerCase(Locale.ROOT),"/ah confirm "+ticket.key,false));
        });
    }
    void command(Player p,String[] args){
        var m=ready(p);
        if(m==null||pending.contains(m)){p.sendMessage("§eĐến Nexus ngoài giao tranh và đợi nhân vật sẵn sàng.");return;}
        var market=new AuctionManager(combat.plugin.getDatabaseManager(),combat.plugin.getCharacterManager());
        String cmd=args.length==0?"page":args[0].toLowerCase(Locale.ROOT);
        if(cmd.equals("wallet")){
            if(args.length>2||args.length==2&&!args[1].matches("[1-9]|1[0-4]")){
                p.sendMessage("§e/ah wallet [1–14]");return;
            }
            int page=args.length==1?1:Integer.parseInt(args[1]);
            respond(m,p,market.wallet(m),funds->{
                if(combat.plugin.getDatabaseManager().requiresReconciliation()){
                    p.sendMessage("§cChưa xác minh được ví.");return;
                }
                showWallet(p,funds,page);
            });return;
        }
        if(cmd.equals("history")){
            ReceiptLinks.Query query;
            try{query=ReceiptLinks.AUCTION.parse(args);}
            catch(IllegalArgumentException bad){p.sendMessage("§eCần mã đầy đủ để tra cứu.");return;}
            boolean recent=query.exact()==null;
            respond(m,p,market.historyPage(m,query.exact(),query.before()),page->{
                if(combat.plugin.getDatabaseManager().requiresReconciliation()){
                    p.sendMessage("§cCần đối soát giao dịch. Không gửi lại.");return;
                }
                var rows=page.entries();
                if(recent)p.sendMessage("§6Tối đa 5 kết quả trong 64 biên nhận · /ah history <mã lô>");
                if(rows.isEmpty())p.sendMessage("§eKhông thấy lô trong phạm vi tra cứu. Nếu chưa rõ kết quả, đừng gửi lại.");
                for(var r:rows){
                    String title=switch(r.status()){
                        case OPEN->"§eĐang bán · Giá "+r.price()+" vàng";
                        case SOLD->"§aĐã bán · Nhận "+r.price()+" vàng";
                        case BOUGHT->"§bĐã mua · Trả "+r.price()+" vàng";
                        case RETURNED->"§fĐã rút · Nguyên liệu đã về ví";
                    };
                    p.sendMessage(title+" §7· "+r.count()+" × "+r.asset()+"\n§7"+r.id());
                }
                if(query.before()!=null || page.before()!=null)
                    p.sendMessage(ReceiptLinks.AUCTION.controls(query,page.before()));
            });
            return;
        }
        try{
            if(cmd.equals("confirm")){
                var ticket=confirm(m,args.length==2?args[1]:null,Bukkit.getCurrentTick());
                if(ticket==null){
                    p.sendMessage(tickets.containsKey(m)?"§eMã không khớp. Kiểm tra lô trên phiếu mới nhất."
                            :"§ePhiếu không còn hiệu lực. Xem /ah history trước khi thử lại.");
                    return;
                }
                visible.remove(m);
                CompletableFuture<Result> op=switch(ticket.intent){
                    case POST -> market.list(m,ticket.lot);
                    case RETURN -> market.cancel(m,ticket.lot);
                    case BUY -> market.buy(m,ticket.lot);
                };
                respond(m,p,op,result->p.sendMessage((switch(result){
                    case LISTED,RETURNED,BOUGHT->ChatNotice.DONE;
                    case REPLAY->ChatNotice.MARKET;
                    default->ChatNotice.WARNING;
                }).line(switch(result){
                    case LISTED->"Đã đăng bán. Xem /ah mine.";
                    case RETURNED->"Đã trả nguyên liệu vào ví.";
                    case BOUGHT->"Đã nhận hàng vào ví.";
                    case LIMIT->"Ví vượt giới hạn hoặc đã đủ 10 lô.";
                    case INSUFFICIENT->"Không đủ số dư.";
                    case REPLAY->"Mã giao dịch đã được xử lý.";
                    default->"Không thể giao dịch lô này.";
                }+" §7· "+ticket.lot.id())));
                return;
            }
            if(cmd.equals("sell")&&args.length==4){
                var lot=new Lot(UUID.randomUUID(),m.id(),m.generation(),args[1],Integer.parseInt(args[2]),
                        Long.parseLong(args[3]),System.currentTimeMillis());
                preview(p,m,market,lot,Intent.POST);return;
            }
            if(cmd.equals("select")&&args.length==2){
                var selection=visible.getOrDefault(m,List.of()).stream().filter(l->l.id().toString().equals(args[1])).findFirst().orElse(null);
                if(selection==null){p.sendMessage("§eLàm mới danh sách bằng /ah.");return;}
                preview(p,m,market,selection,selection.mine(m)?Intent.RETURN:Intent.BUY);return;
            }
            tickets.remove(m);
            boolean find=cmd.equals("find");
            if(find&&args.length==1){filters(p);return;}
            if(find&&args.length==2&&args[1].matches("[tT][1-7]")){
                int floor=args[1].charAt(1)-'0';
                var visit=skills.admittedLife(p);
                visible.remove(m);
                var read=com.ashenrealms.rpg.world.valthera.BossFragments.request(
                        combat.plugin.getDatabaseManager(),m.id(),m.generation(),floor,-1);
                respond(m,p,read,view->{
                    if(visit==null || visit!=skills.admittedLife(p))return;
                    if(combat.plugin.getDatabaseManager().requiresReconciliation()){
                        p.sendMessage("§eChưa xác minh được ví.");return;
                    }
                    HuntKeyBoard.lines(view,i->skills.bossName(floor,i),true).forEach(p::sendMessage);
                });
                return;
            }
            if((find||cmd.equals("page")||cmd.equals("mine"))&&args.length<=(find?3:2)){
                String asset=find?args[1].toLowerCase(Locale.ROOT):null;
                if(find&&!com.ashenrealms.rpg.character.GuildVault.allowed(asset)){filters(p);return;}
                String index=args.length==(find?3:2)?args[args.length-1]:"1";
                if(!index.matches("[1-9][0-9]{0,3}|10000")){p.sendMessage("§eSố trang từ 1 đến 10000.");return;}
                int page=Integer.parseInt(index);
                String route=find?"find "+asset:cmd;
                visible.remove(m);
                var visit=skills.admittedLife(p);
                respond(m,p,market.catalogue(m,page,cmd.equals("mine"),asset),result->{
                    var lots=result.lots();
                    if(!publishPage(m,visit,skills.admittedLife(p),lots))return;
                    p.sendMessage("§6✦ Chợ Nexus · "+(find?asset+" · Đơn giá tăng dần":cmd.equals("mine")?"Lô của bạn":"Tất cả")+" · "+page);
                    if(lots.isEmpty())p.sendMessage("§7Trang trống.");
                    for(var lot:lots)p.sendMessage(link((lot.mine(m)?"[Rút] ":"[Mua] ")+description(lot),"select "+lot.id()));
                    Component nav=link("[Ví] ","wallet").append(link("[Tìm hàng] ","find"));
                    if(find && com.ashenrealms.rpg.world.valthera.BossFragments.tradable(asset)){
                        String floor=asset.split("_")[1];
                        nav=nav.append(link("[Mảnh T"+floor+"] ","find t"+floor));
                    }
                    if(page>1)nav=nav.append(link("[Trang trước] ",route+" "+(page-1)));
                    if(result.more())nav=nav.append(link("[Trang sau]",route+" "+(page+1)));
                    p.sendMessage(nav);
                    p.sendMessage(HELP);
                });return;
            }
        }catch(IllegalArgumentException invalid){p.sendMessage("§eNguyên liệu, đá, mảnh hoặc hòm · 1–9999 đơn vị · 1–999999999 vàng.");}
        p.sendMessage(HELP);
    }
    private <T> void respond(Member m,Player p,CompletableFuture<T> op,Consumer<T> callback){
        pending.add(m);
        op.whenComplete((result,error)->{
            if(combat.plugin.isEnabled())Bukkit.getScheduler().runTask(combat.plugin,()->{
                pending.remove(m);
                if(!m.equals(ready(p)))return;
                if(error!=null)p.sendMessage(ChatNotice.WARNING.line("Cần đối soát giao dịch. §cKhông gửi lại."));
                else callback.accept(result);
            });
        });
    }
}
