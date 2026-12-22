package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.utils.ItemBuilder;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.TowerPortal.Route;
import com.ashenrealms.rpg.world.valthera.ValtheraJournal.Directory;
import net.kyori.adventure.text.Component;
import org.bukkit.*;
import net.kyori.adventure.audience.Audience;
import org.bukkit.inventory.Inventory;
import java.util.*;
import java.util.function.Predicate;
import static net.kyori.adventure.text.format.NamedTextColor.*;

/** Read-only Nexus guide. Nothing in an inventory can authorize travel. */
public final class TowerDirectory {
    private TowerDirectory(){}
    public enum Gate {
        VALTHERA(10,Route.DAWNWATCH,"Valthera","Bờ thông và phế tích",Material.SPRUCE_SAPLING),
        SYLVARIS(11,Route.SYLVARIS,"Sylvaris","Rừng cổ",Material.FLOWERING_AZALEA),
        KHAZRUND(12,Route.KHAZRUND,"Khazrund","Hầm mỏ",Material.RAW_IRON),
        DRAKGOR(13,Route.DRAKGOR,"Drak’Gor","Lãnh địa thú chiến",Material.GOAT_HORN),
        NOCTHARIS(14,Route.NOCTHARIS,"Noctharis","Miền trăng tối",Material.AMETHYST_CLUSTER),
        DRACONIS(15,Route.DRACONIS,"Draconis","Lãnh địa rồng",Material.BLAZE_POWDER),
        AETHERION(16,Route.AETHERION,"Aetherion","Vòm sao",Material.NETHER_STAR),
        ETERNAL(31,Route.ETERNAL,"Eternal Nexus","Hội đồng Elarion",Material.END_CRYSTAL);
        final int slot;
        public final Route route;
        final String name,region;
        final Material icon;
        Gate(int slot,Route route,String name,String region,Material icon){
            this.slot=slot;this.route=route;this.name=name;this.region=region;this.icon=icon;
        }
        int number(){return route==Route.ETERNAL?8:route.destinationFloor();}
        String coordinate(){
            var p=route.origin;
            return "X "+p.x()+"   Y "+p.y()+"   Z "+p.z();
        }
    }
    static Gate gate(int slot){
        for(var gate:Gate.values())if(gate.slot==slot)return gate;
        return null;
    }
    static final int COMPASS=22;
    static Gate next(Directory d){
        if(d==null || d.exits()<0 || d.exits()>7)return null;
        for(var g:Gate.values())if(g.number()==d.exits()+1)return g;
        return null;
    }
    public record Selection(Gate target,String warning){}
    public static final List<String> DESTINATIONS=List.of("1","2","3","4","5","6","7","eternal","next");
    public static Component floorLink(int floor){
        if(floor<1 || floor>7)throw new IllegalArgumentException("Not a Tower floor");
        return Component.text("[Dẫn tới cổng tầng "+floor+"]",AQUA)
                .clickEvent(net.kyori.adventure.text.event.ClickEvent.runCommand("/ashen tower "+floor));
    }
    public static Selection direct(Directory d,String destination,Predicate<Route> available){
        if(destination==null || !DESTINATIONS.contains(destination))return null;
        Gate chosen=switch(destination){
            case "next" -> next(d);
            case "eternal" -> Gate.ETERNAL;
            default -> gate(9+Integer.parseInt(destination));
        };
        return select(d,chosen,g->available.test(g.route));
    }
    static Selection select(AshenGuiHolder holder,int slot){
        var d=holder.tower();
        return select(d,slot==COMPASS?next(d):gate(slot),holder::offers);
    }
    private static Selection select(Directory d,Gate selected,Predicate<Gate> available){
        var current=next(d);
        if(current==null)return null;
        if(selected==null)return null;
        if(!available.test(selected))return new Selection(null,selected.name+" · Cổng chưa hoạt động.");
        if(!d.proved(selected.number()))
            return new Selection(null,selected.name+" chưa mở · "+reason(selected,d)
                    +". "+(available.test(current)?"Chọn la bàn trong /ashen tower để tìm cổng "+current.name+".":"Cổng "+current.name+" chưa hoạt động."));
        return new Selection(selected,null);
    }
    static String reason(Gate g,Directory d){
        if(d.proved(g.number()))return "Đủ điều kiện tiến độ";
        int floor=d.exits()+1;
        if(d.requiredLevel()==0)return "Chưa mở tuyến tiếp theo";
        if(d.steps()<4)return "Tầng "+floor+" · Nhiệm vụ "+d.steps()+"/5";
        if(!d.guardian())return "Hạ Guardian tầng "+floor;
        if(d.steps()<5)return "Gặp người giữ cổng tầng "+floor;
        if(d.level()<d.requiredLevel())return "Cần cấp "+d.requiredLevel()+" · Hiện tại "+d.level();
        return "Xác nhận ấn tại cổng tầng "+floor;
    }
    public static Inventory create(Directory d,Predicate<Route> available){
        return create(d,available,null);
    }
    public static Inventory create(Directory d,Predicate<Route> available,com.ashenrealms.rpg.items.ItemRegistry items){
        var holder=new AshenGuiHolder(AshenGuiHolder.GuiType.TOWER);
        holder.tower(d);
        var inv=Bukkit.createInventory(holder,45,Component.text("✦ Cổng Tháp Thất Giới",DARK_RED));
        holder.setInventory(inv);
        for(int i=0;i<45;i++){
            if(i<9 || i>=36 || i%9==0 || i%9==8)
                inv.setItem(i,ItemBuilder.of(i%9==4?Material.ORANGE_STAINED_GLASS_PANE:Material.BROWN_STAINED_GLASS_PANE)
                        .name(Component.space()).build());
        }
        for(var g:Gate.values()){
            boolean ready=available.test(g.route),proved=d.proved(g.number());
            if(ready)holder.available(g);
            String label=g==Gate.ETERNAL?g.name:"Tầng "+g.number()+" · "+g.name;
            List<Component> lore=new ArrayList<>();
            lore.add(Component.text(g.region,AQUA));
            lore.add(Component.text(reason(g,d),proved?GREEN:YELLOW));
            lore.add(Component.text(ready?g.coordinate():"Cổng chưa hoạt động",ready?WHITE:RED));
            var drops=ForgeSources.supplies(items,g.number());
            if(!drops.isEmpty()){
                lore.add(Component.text("Có thể rơi khi săn quái",GOLD));
                for(String item:drops)lore.add(Component.text(" • "+item,WHITE));
            }
            if(ready)lore.add(Component.text(proved?"Chọn để xem hướng tới cổng":"Chưa mở · Xem la bàn ở giữa bảng",GRAY));
            inv.setItem(g.slot,ItemBuilder.of(g.icon).name(Component.text(label,ready && proved?GOLD:GRAY))
                    .lore(lore).build());
        }
        var current=next(d);
        boolean active=current!=null && holder.offers(current);
        var compass=new ArrayList<Component>();
        compass.add(Component.text("Đã xác minh "+d.exits()+"/7 lối ra",WHITE));
        if(current!=null)compass.add(Component.text(current.name+" · "+(active?"Nhấn để xem hướng":"Cổng chưa hoạt động"),active?YELLOW:RED));
        compass.add(Component.text(d.exits()==7?"Dùng /ashen quest tại Hội đồng.":"Dùng /ashen quest sau khi qua cổng.",AQUA));
        compass.add(Component.text("Kiểm lại quyền khi qua cổng.",GRAY));
        inv.setItem(COMPASS,ItemBuilder.of(Material.COMPASS).name(Component.text("Nexus · Cấp "+d.level(),GOLD))
                .lore(compass).build());
        return inv;
    }
    public static boolean point(Audience p,Gate g,Predicate<Route> available){
        if(!available.test(g.route)){
            p.sendMessage(Component.text("Cổng chưa hoạt động.",YELLOW));
            return false;
        }
        p.sendMessage(Component.text(g.name+" · "+g.coordinate()+" · Kiểm tra quyền khi qua cổng.",GOLD));
        return true;
    }
}
