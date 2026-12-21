package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.character.*;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.stats.*;
import com.ashenrealms.rpg.resources.*;
import com.ashenrealms.rpg.utils.MessageUtils;
import com.ashenrealms.rpg.world.TowerPortal;
import net.kyori.adventure.text.TextComponent;
import org.junit.jupiter.api.Test;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraLocationTest {
    final UUID id=UUID.randomUUID();
    final CharacterData row=CharacterData.createNew(id,"Traveler",Race.HUMAN,1,123).withIdentity(1,CharacterGender.MALE);
    final CharacterStats stats=CharacterStats.calculate(id,BaseStats.defaults(),List.of(),List.of(),null);
    final ResourceSnapshot pool=new ResourceSnapshot(id,Map.of(ResourceType.HP,50.),Map.of(ResourceType.HP,100.));
    final BasicStats base=new BasicStats(1,1,1,1,1,1,1,1,1,100,50,50,50);
    String field(String text,int index){
        int start=0xe400+96*index;
        var result=new StringBuilder();
        text.chars().filter(c->c>=start && c<start+95).forEach(c->result.append((char)(32+c-start)));
        return result.toString();
    }
    @Test void routeAndOuterClassCanEachLoadFirst()throws Exception{
        var classes=TowerPortal.class.getProtectionDomain().getCodeSource().getLocation();
        String portal=TowerPortal.class.getName();
        for(String first:List.of(portal+"$Route",portal)){
            try(var isolated=new java.net.URLClassLoader(new java.net.URL[]{classes},ClassLoader.getPlatformClassLoader())){
                Class.forName(first,true,isolated);
                var outer=Class.forName(portal,true,isolated);
                var routes=Class.forName(portal+"$Route",true,isolated);
                assertEquals(16,routes.getEnumConstants().length);
                var lookup=outer.getMethod("route",String.class,int.class,int.class,int.class);
                for(var r:routes.getEnumConstants()){
                    var a=routes.getField("origin").get(r);
                    var type=a.getClass();
                    assertSame(r,lookup.invoke(null,type.getMethod("world").invoke(a),type.getMethod("x").invoke(a),
                            type.getMethod("y").invoke(a),type.getMethod("z").invoke(a)));
                }
            }
        }
    }
    @Test void bothNexusesAndSevenFloorsMatchThePortalDirectory(){
        assertEquals("Nexus",TowerPortal.place(TowerPortal.HUB).label());
        for(var gate:TowerDirectory.Gate.values()){
            var world=gate==TowerDirectory.Gate.ETERNAL?TowerPortal.FINALE:TowerPortal.FLOORS.get(gate.number()-1);
            var location=TowerPortal.place(world);
            assertEquals(gate.number()==8?gate.name:"Tầng "+gate.number()+" · "+gate.name,location.label());
            assertEquals(gate.number()==8?"":String.valueOf(gate.number()),location.floorNumber());
        }
    }
    @Test void packedProfilesAndBothChatVariantsTrackWorldWithoutChangingUnlockData(){
        var worlds=new ArrayList<>(TowerPortal.FLOORS);
        worlds.add(TowerPortal.HUB);worlds.add(TowerPortal.FINALE);worlds.add(TowerPortal.HUB);
        row.setGold(53431);
        for(String name:worlds){
            var place=TowerPortal.place(name);
            for(boolean compact:List.of(false,true)){
                var title=(TextComponent)RoyalUi.profile(row,stats,pool,compact,place);
                assertNotNull(title);
                String expected=name.equals(TowerPortal.HUB)?"Nexus":name.equals(TowerPortal.FINALE)?"E. Nexus":String.valueOf(TowerPortal.FLOORS.indexOf(name)+1);
                assertEquals(expected,field(title.content(),5));
                assertEquals("53431",field(title.content(),6));
            }
            for(var lines:List.of(MessageUtils.basicProfileAt(row,base,place),MessageUtils.buildProfileComponents(row,stats,pool,place))){
                assertEquals("Vị trí: "+place.label()+" | Gold: 53431",((TextComponent)lines.get(5)).content());
            }
            assertEquals(1,row.getCurrentFloor());
            assertEquals(1,row.generation());
        }
    }
    @Test void missingOrForeignWorldDoesNotClaimLiveLocation(){
        assertNull(TowerPortal.place(null));
        assertNull(TowerPortal.place("floor_01_valthera_backup"));
        assertTrue(MessageUtils.buildProfileLines(row,base).get(5).startsWith("Tầng đã lưu"));
        assertTrue(MessageUtils.buildProfileLines(row,stats,pool).get(5).startsWith("Tầng đã lưu"));
    }
}
