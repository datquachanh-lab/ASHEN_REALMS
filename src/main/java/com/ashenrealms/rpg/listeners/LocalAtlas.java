package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.Valthera.Giver;
import java.util.*;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.event.ClickEvent;
import static net.kyori.adventure.text.format.NamedTextColor.*;

/** One read-only snapshot per request. No stored target, chunk loads or travel permissions. */
final class LocalAtlas {
    private LocalAtlas() {}
    record Pin(String key,String label,int x,int y,int z,boolean gate) {
        String coords(){return "X "+x+"   Y "+y+"   Z "+z;}
    }
    private static final List<String> COMPASS=List.of("Nam","Tây Nam","Tây","Tây Bắc","Bắc","Đông Bắc","Đông","Đông Nam");
    private static final List<String> VIEW=List.of("phía trước","chéo phải","bên phải","sau phải","phía sau","sau trái","bên trái","chéo trái");
    private static String sector(List<String> names,double degrees){
        return names.get((int)Math.floorMod(Math.round(degrees/45),8L));
    }
    static String bearing(Pin pin,double x,double y,double z,float yaw){
        double dx=pin.x+.5-x,dz=pin.z+.5-z;
        double distance=Math.hypot(dx,dz);
        int dy=pin.y-(int)Math.floor(y);
        if(distance<1 && dy==0)return "Ngay tại mốc";
        String height=dy==0?"":(dy>0?" · cao hơn ":" · thấp hơn ")+Math.abs(dy)+" khối";
        if(distance<1)return "Cùng X/Z"+height;
        double angle=Math.toDegrees(Math.atan2(-dx,dz));
        return sector(COMPASS,angle)+" · "+sector(VIEW,angle-yaw)+" · "+Math.round(distance)+" khối ngang"+height;
    }
    private static String label(String role){
        return switch(role){
            case "guide" -> "Hướng dẫn";
            case "blacksmith" -> "Lò rèn";
            case "auctioneer" -> "Chợ";
            case "guild_registrar" -> "Bang hội";
            case "faction_envoy" -> "Sứ giả";
            case "relic_keeper" -> "Thần Ấn";
            case "portal_master" -> "Dẫn đường";
            case "quest" -> "Nhiệm vụ";
            case "merchant" -> "Thương nhân";
            case "vault" -> "Kho";
            case "gatekeeper" -> "Giữ cổng";
            default -> null;
        };
    }
    static List<Pin> pins(String world,List<Giver> residents){
        var place=TowerPortal.place(world);
        if(place==null)return List.of();
        var pins=new ArrayList<Pin>();
        boolean hub=TowerPortal.HUB.equals(world);
        if(hub || !place.floorNumber().isEmpty()){
            String prefix=hub?"npc_nexus_":"npc_world_0"+place.floorNumber()+"_";
            for(var npc:hub?NexusDesk.ALL:residents){
                if(!npc.id().startsWith(prefix))continue;
                String title=label(npc.id().substring(prefix.length()));
                if(title!=null)pins.add(new Pin(npc.id(),title,npc.x(),npc.y(),npc.z(),false));
            }
        }
        for(var r:TowerPortal.Route.values()){
            var a=r.origin;
            if(!world.equals(a.world()))continue;
            String title=!hub?"Về Nexus":r==TowerPortal.Route.ETERNAL?"Eternal Nexus":
                    "T"+r.destinationFloor()+" "+TowerPortal.floorName(r.destinationFloor());
            pins.add(new Pin("gate_"+r.name().toLowerCase(Locale.ROOT),title,a.x(),a.y(),a.z(),true));
        }
        return List.copyOf(pins);
    }
    private static Component link(String text,String key,String hint){
        return Component.text("["+text+"]",AQUA).hoverEvent(Component.text(hint,YELLOW))
                .clickEvent(ClickEvent.runCommand("/ashen map"+(key.isEmpty()?"":" "+key)));
    }
    static Component render(String world,List<Giver> residents,double x,double y,double z,float yaw,String target){
        var pins=pins(world,residents);
        if(pins.isEmpty())return Component.text("Khu vực này chưa có bản đồ.",YELLOW);
        Component out=Component.text("✦ "+TowerPortal.place(world).label(),GOLD);
        if(!target.isEmpty()){
            var pin=pins.stream().filter(p->p.key.equals(target)).findFirst().orElse(null);
            if(pin==null)return Component.text("Mốc không thuộc khu vực hiện tại. ",YELLOW).append(link("Bản đồ","","Xem lại"));
            return out.append(Component.text(" · "+pin.label,YELLOW))
                    .append(Component.text("\n"+bearing(pin,x,y,z,yaw),WHITE))
                    .append(Component.text("\n"+pin.coords()+"\n",GRAY))
                    .append(link("Đo lại",pin.key,"Cập nhật theo góc nhìn mới"))
                    .append(Component.space()).append(link("Bản đồ","","Xem các mốc ở đây"));
        }
        out=out.append(Component.text("\nChọn mốc để đo hướng và khoảng cách.",GRAY));
        for(boolean gate:List.of(false,true)){
            int i=0;
            for(var p:pins)if(p.gate==gate){
                if(i++%3==0)out=out.append(Component.newline());
                out=out.append(link(p.label,p.key,p.coords()+"\n"+bearing(p,x,y,z,yaw))).append(Component.space());
            }
        }
        if(!TowerPortal.HUB.equals(world))return out.append(Component.text("\nCờ trắng đánh dấu cổng về Nexus.",GRAY));
        return out.append(Component.text("\nCờ trắng là vị trí cổng. ",GRAY))
                .append(Component.text("[Điều kiện]",YELLOW).clickEvent(ClickEvent.runCommand("/ashen tower")));
    }
}
