package com.ashenrealms.rpg.gui;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.ValtheraJournal.Directory;
import org.junit.jupiter.api.Test;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;
class TowerDirectoryTest {
    @Test void commandAndMenuAgreeAcrossAllUnlocksAndOutages(){
        for(int exits=0;exits<=7;exits++)for(int mask=0;mask<256;mask++){
            int flags=mask;
            var data=new Directory(50,exits,4,false,50);
            var menu=new AshenGuiHolder(AshenGuiHolder.GuiType.TOWER);
            menu.tower(data);
            var online=EnumSet.noneOf(TowerPortal.Route.class);
            for(var g:TowerDirectory.Gate.values())if((flags & (1<<g.ordinal()))!=0){
                menu.available(g);online.add(g.route);
            }
            for(var g:TowerDirectory.Gate.values()){
                String token=g.number()==8?"eternal":String.valueOf(g.number());
                var route=TowerDirectory.direct(data,token,online::contains);
                assertEquals(TowerDirectory.select(menu,g.slot),route);
                assertEquals(g.number()<=exits+1 && online.contains(g.route)?g:null,route.target());
            }
            assertEquals(TowerDirectory.select(menu,22),TowerDirectory.direct(data,"next",online::contains));
        }
    }
    @Test void endlessLinksExplicitlyReturnToFloorEvenAfterSeventhSeal(){
        var completed=new Directory(50,7,5,true,50);
        assertSame(TowerDirectory.Gate.ETERNAL,TowerDirectory.direct(completed,"next",r->true).target());
        for(int floor=1;floor<=7;floor++){
            var click=TowerDirectory.floorLink(floor).clickEvent();
            assertEquals(net.kyori.adventure.text.event.ClickEvent.runCommand("/ashen tower "+floor),click);
            var selected=TowerDirectory.direct(completed,click.value().split(" ")[2],r->true).target();
            assertSame(TowerPortal.entryFor(TowerPortal.FLOORS.get(floor-1)),selected.route);
        }
    }
    @Test void malformedLinksAndInvalidJournalsDoNotPoint(){
        var data=new Directory(50,7,5,true,50);
        for(var token:List.of("","0","8","01","-1","1 2","1\n","1;op","next ","NEXT","eternal/"))
            assertNull(TowerDirectory.direct(data,token,r->true));
        assertNull(TowerDirectory.direct(null,"1",r->true));
        assertNull(TowerDirectory.direct(data,null,r->true));
        assertNull(TowerDirectory.direct(new Directory(50,8,5,true,50),"1",r->true));
        assertThrows(IllegalArgumentException.class,()->TowerDirectory.floorLink(8));
        assertThrows(IllegalArgumentException.class,()->TowerDirectory.floorLink(0));
    }
    @Test void compassAndLockedClicksFollowOnlyConsecutiveSeals(){
        for(int exits=0;exits<=7;exits++){
            var menu=new AshenGuiHolder(AshenGuiHolder.GuiType.TOWER);
            var data=new Directory(50,exits,4,false,50);
            menu.tower(data);
            for(var g:TowerDirectory.Gate.values())menu.available(g);
            var compass=TowerDirectory.select(menu,22);
            assertEquals(exits+1,compass.target().number());
            assertNull(compass.warning());
            for(var g:TowerDirectory.Gate.values()){
                var click=TowerDirectory.select(menu,g.slot);
                if(g.number()<=exits+1){
                    assertSame(g,click.target());
                    assertNull(click.warning());
                }else{
                    assertNull(click.target());
                    assertTrue(click.warning().contains(TowerDirectory.reason(g,data)));
                    assertTrue(click.warning().contains(compass.target().name));
                }
            }
        }
    }
    @Test void inactiveDestinationNeverRedirectsEvenWhenOtherGatesAreAvailable(){
        var menu=new AshenGuiHolder(AshenGuiHolder.GuiType.TOWER);
        menu.available(TowerDirectory.Gate.VALTHERA);
        menu.available(TowerDirectory.Gate.ETERNAL);
        assertNull(TowerDirectory.select(menu,22));
        menu.tower(new Directory(30,4,1,false,37));
        for(int slot:new int[]{14,22,31}){
            var click=TowerDirectory.select(menu,slot);
            assertNull(click.target());
            assertTrue(click.warning().contains("chưa hoạt động"));
            assertFalse(click.warning().contains("/ashen tower"));
        }
        assertNull(TowerDirectory.select(menu,45));
        assertNull(TowerDirectory.select(menu,0));
        for(int invalid:new int[]{-1,8}){
            menu.tower(new Directory(50,invalid,5,true,50));
            assertNull(TowerDirectory.select(menu,22));
            assertNull(TowerDirectory.select(menu,10));
        }
    }
    @Test void exactlyEightPhysicalGates(){
        var seen=EnumSet.noneOf(TowerPortal.Route.class);
        for(int slot=-1;slot<90;slot++){
            var g=TowerDirectory.gate(slot);
            if(g==null)continue;
            assertTrue(seen.add(g.route));
            var a=g.route.origin;
            assertEquals(TowerPortal.HUB,a.world());
            assertEquals(g.route,TowerPortal.route(a.world(),a.x(),a.y(),a.z()));
            assertEquals(g.number()==8?31:g.number()+9,slot);
        }
        assertEquals(8,seen.size());
    }
    @Test void hintsUseEarliestMissingExit(){
        var g=TowerDirectory.Gate.ETERNAL;
        assertTrue(TowerDirectory.reason(g,new Directory(40,2,2,false,23)).contains("Tầng 3"));
        assertTrue(TowerDirectory.reason(g,new Directory(40,2,4,false,23)).contains("Guardian"));
        assertTrue(TowerDirectory.reason(g,new Directory(40,2,4,true,23)).contains("giữ cổng"));
        assertTrue(TowerDirectory.reason(g,new Directory(46,6,5,true,50)).contains("cấp 50"));
        assertTrue(TowerDirectory.reason(g,new Directory(50,6,5,true,50)).contains("ấn"));
        assertTrue(TowerDirectory.reason(g,new Directory(50,7,0,false,0)).contains("Đủ"));
    }
}
