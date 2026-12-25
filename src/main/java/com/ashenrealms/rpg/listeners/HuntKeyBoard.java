package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.valthera.BossFragments;
import com.ashenrealms.rpg.world.valthera.BossFragments.View;
import java.util.*;
import java.util.function.IntFunction;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.event.ClickEvent;
import static net.kyori.adventure.text.format.NamedTextColor.*;

/** Personal snapshot only. Links never authorize a purchase or bypass the wallet checks. */
final class HuntKeyBoard {
    private HuntKeyBoard(){}

    private static Component link(String label,String command,String hint){
        return Component.text(label,AQUA).hoverEvent(Component.text(hint,YELLOW))
                .clickEvent(ClickEvent.runCommand(command));
    }

    static long needed(View view,int slot,boolean key){
        if(view.bound().contains(key?0:slot))return 0;
        String code=key?BossFragments.key(view.floor(),slot):BossFragments.shard(view.floor(),slot);
        return Math.max(0,(key?1:BossFragments.COST)-view.count(code));
    }

    private static Component asset(View view,int slot,boolean key,boolean market){
        int floor=view.floor();
        String code=key?BossFragments.key(floor,slot):BossFragments.shard(floor,slot);
        long need=needed(view,slot,key);
        boolean bound=view.bound().contains(key?0:slot);
        String label=key?"Chìa":"Gọi";
        String status=bound?(key?"đã ghép":"đã mở"):need==0?"đủ":"thiếu "+need;
        String hint=code+" ×"+view.count(code)+" · "+(key?"Mảnh chìa Guardian":"Mảnh triệu hồi B"+slot)
                +(market?"\nXem lô trên chợ, chưa mua.":"\nTra giá ở Nexus bằng /ah find t"+floor);
        if(!market && !key && !bound && need==0)
            return link("[Ghép B"+slot+"]","/ashen hunt bind "+slot+" "+floor,
                    hint+"\nDùng "+BossFragments.COST+" mảnh để mở sân vĩnh viễn cho nhân vật này.");
        var text=Component.text("["+label+" "+status+"]",need>0?YELLOW:bound?DARK_GREEN:GREEN)
                .hoverEvent(Component.text(hint,WHITE));
        return market?text.clickEvent(ClickEvent.runCommand("/ah find "+code)):text;
    }

    static boolean walletAction(int action){ return action==-1 || action==5; }

    private static Component stock(View view,int slot,boolean key,boolean market){
        String code=key?BossFragments.key(view.floor(),slot):BossFragments.shard(view.floor(),slot);
        var text=Component.text((key?"Chìa":"Mảnh")+" ×"+view.count(code),key?YELLOW:AQUA)
                .hoverEvent(Component.text(code+(market?" · Nhấp để so giá":" · Tra giá tại Nexus"),WHITE));
        return market?text.clickEvent(ClickEvent.runCommand("/ah find "+code)):text;
    }

    static List<Component> lines(View view,IntFunction<String> names,boolean market){
        int floor=view.floor();
        var rows=new ArrayList<Component>();
        rows.add(Component.text((market?"◆ CHỢ MẢNH":"◆ VÍ SĂN") + " · Tầng "+floor,GOLD)
                .append(Component.text(market?" · Nhấp để so giá":" · Sân mở, không tốn mảnh",GRAY))
                .hoverEvent(Component.text("Quái thường / tinh anh · Mảnh "+(int)BossFragments.NORMAL_SHARD_PERCENT
                        +"% / "+(int)BossFragments.ELITE_SHARD_PERCENT+"% · Hòm "+(int)BossFragments.NORMAL_CHEST_PERCENT
                        +"% / "+(int)BossFragments.ELITE_CHEST_PERCENT+"% trước giảm theo cấp.\nMini-boss · "
                        +BossFragments.KEY_PERCENT+"% rơi phần chìa tương ứng.",WHITE)));
        for(int i=1;i<=4;i++){
            rows.add(Component.text("B"+i+" "+names.apply(i)+" ",GOLD)
                    .append(stock(view,i,false,market)).append(Component.space()).append(stock(view,i,true,market)));
        }
        rows.add(Component.text("Guardian · Hoàn tất bước 4, không cần ghép mảnh.",GREEN));
        return withChest(view,market,rows);
    }

    /** Historical receipt-gated rules, kept separate from the open playtest. */
    static List<Component> bindingLines(View view,IntFunction<String> names,boolean market){
        int floor=view.floor();
        var rows=new ArrayList<Component>();
        var missing=new StringJoiner(", ");
        rows.add(Component.text((market?"◆ CHỢ MẢNH":"◆ SĂN THỦ LĨNH")+" · Tầng "+floor,GOLD)
                .append(Component.text(market?" · Nhấp để so giá":" · Rê chuột để xem số dư",GRAY))
                .hoverEvent(Component.text("Quái thường / tinh anh · Mảnh "+(int)BossFragments.NORMAL_SHARD_PERCENT+"% / "+(int)BossFragments.ELITE_SHARD_PERCENT+"% · Hòm 3% / 10% trước giảm theo cấp.\nMini-boss · "
                        +BossFragments.KEY_PERCENT+"% rơi phần chìa tương ứng.",WHITE)));
        for(int i=1;i<=4;i++){
            if(needed(view,i,true)>0)missing.add("B"+i);
            rows.add(Component.text("B"+i+" "+names.apply(i)+" ",GOLD)
                    .append(asset(view,i,false,market)).append(Component.space()).append(asset(view,i,true,market)));
        }
        boolean bound=view.bound().contains(0);
        var status=bound?Component.text("Guardian · Đã ghép chìa",GREEN):
                missing.length()>0?Component.text("Guardian · Thiếu phần "+missing,YELLOW):
                market?Component.text("Đủ 4 phần · Ghép tại tầng "+floor+" bằng /ashen hunt keys",GREEN):
                link("[Ghép chìa Guardian]","/ashen hunt bind boss "+floor,"Dùng 1 mảnh mỗi loại B1–B4. Vẫn cần hoàn tất nhiệm vụ bước 4.");
        rows.add(status);
        return withChest(view,market,rows);
    }

    private static List<Component> withChest(View view,boolean market,List<Component> rows){
        int floor=view.floor();
        String chest=BossFragments.chest(floor);
        long count=view.count(chest);
        var box=Component.text("Hòm ×"+count+" ",LIGHT_PURPLE)
                .hoverEvent(Component.text(chest+" · 1–2 mảnh triệu hồi cùng loại và 1 nguyên liệu tầng",WHITE));
        if(market)rows.add(box.append(link("[So giá]","/ah find "+chest,"Chỉ xem lô hòm tầng "+floor))
                .append(link(" [Ví & bán]","/ah wallet","Chọn hàng trong ví để đăng bán")));
        else{
            if(count>0)box=box.append(link("[Mở 1] ","/ashen hunt open "+floor,"Dùng một hòm tầng "+floor));
            rows.add(box.append(link("[Nhiệm vụ]","/ashen quest","Xem tiến độ nhiệm vụ trên tầng hiện tại"))
                    .append(Component.text(" · Chợ Nexus /ah find t"+floor,GRAY)));
        }
        return List.copyOf(rows);
    }

    static Component quest(Boolean verified){
        if(verified==null)return Component.text("Chưa xác minh nhiệm vụ · Kiểm tra lại trước khi vào sân.",YELLOW);
        return verified?Component.text("Đủ điều kiện chìa và nhiệm vụ · Đăng ký lại tại sân Guardian.",GREEN)
                :link("[Kiểm tra nhiệm vụ và quyền vào tầng]","/ashen quest","Kiểm tra bước 4 và điều kiện đăng ký.");
    }
}
