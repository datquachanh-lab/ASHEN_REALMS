package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.GuildManager;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.TowerPortal;
import java.util.*;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.TextComponent;

/** Offline Core contract only. No Bukkit server, TAB renderer or PlaceholderAPI stub. */
public final class DirectoryProbe {
    private static String text(Component node){
        var value=new StringBuilder(((TextComponent)node).content());
        for(var child:node.children())value.append(text(child));
        return value.toString();
    }
    static void check(boolean ok,String label){
        if(!ok)throw new AssertionError(label);
    }
    static String fill(String template,TowerDisplay cache,Object player){
        for(String key:TowerDisplay.FIELDS)
            template=template.replace("%ashen_"+key+"%",cache.read(player,key,1));
        return template;
    }
    public static void main(String[] files) throws java.io.IOException {
        run(files,null);
    }
    static void run(String[] files,java.util.function.BiFunction<String,java.util.function.Function<String,String>,String> parser) throws java.io.IOException {
        String[] args={java.nio.file.Files.readString(java.nio.file.Path.of(files[0])),
                       java.nio.file.Files.readString(java.nio.file.Path.of(files[1]))};
        var worlds=new ArrayList<>(TowerPortal.FLOORS);
        worlds.add(TowerPortal.HUB);
        worlds.add(TowerPortal.FINALE);
        var cache=new TowerDisplay();
        UUID id=UUID.randomUUID();
        var handle=new String("same");
        var reconnect=new String("same");
        var classes=new ArrayList<>(List.of(PlayerClass.values()));
        classes.add(null);
        int count=0;
        for(var race:Race.values())for(var job:classes)for(var world:worlds)for(int size:new int[]{0,2,5}){
            var life=new Life(new SessionKey(id,++count),1,UUID.randomUUID());
            var row=CharacterData.createNew(id,"QA",race,1,123).withIdentity(2,null);
            if(job!=null)row.setPlayerClass(job);
            row.setLevel(size==0?1:50);
            if(size>0)row.setGuildId(new GuildManager.Guild(id,2,UUID.randomUUID(),"BìnhMinh").key());
            var card=TowerDisplay.card(life,row,world,size);
            cache.put(handle,card,0);
            String floor=TowerPortal.FLOORS.contains(world)?Integer.toString(worlds.indexOf(world)+1):"";
            String location=floor.isEmpty()?(world.equals(TowerPortal.HUB)?"Nexus":"Eternal Nexus"):
                "Tầng "+floor+" · "+List.of("Valthera","Sylvaris","Khazrund","Drak’Gor","Noctharis","Draconis","Aetherion").get(worlds.indexOf(world));
            var expected=Map.of("race",race.getDisplayName(),"class",job==null?"Chưa chọn":job.getDisplayName(),
                "level",size==0?"1":"50","location",location,"floor",floor,"guild",size==0?"—":"BìnhMinh","party_size",Integer.toString(size));
            check(card.values().equals(expected),"values "+count);
            check(text(card.header()).equals(fill(args[0],cache,handle)),"header");
            check(text(card.footer()).equals(fill(args[1],cache,handle)),"footer");
            if(parser!=null){
                java.util.function.Function<String,String> value=key->cache.read(handle,key,1);
                check(text(card.header()).equals(parser.apply(args[0],value)),"parsed header "+count);
                check(text(card.footer()).equals(parser.apply(args[1],value)),"parsed footer "+count);
                check(floor.equals(parser.apply("%ashen_floor%",value)),"parsed floor "+count);
            }
            for(var key:expected.keySet()){
                check(cache.read(handle,key,1999999999L).equals(expected.get(key)),"fresh");
                check(cache.read(handle,key,2000000000L).isEmpty(),"expired");
                check(cache.read(reconnect,key,1).isEmpty(),"handle");
            }
            check(cache.read(handle,"gold",1)==null && cache.read(handle,"uuid",1)==null,"privacy");
            var next=new Life(new SessionKey(id,10000+count),1,UUID.randomUUID());
            cache.put(reconnect,TowerDisplay.card(next,row,TowerPortal.HUB,0),2);
            cache.retire(life);
            check(cache.read(handle,"level",1).isEmpty(),"retire");
            if(parser!=null)check("[]".equals(parser.apply("[%ashen_level%%ashen_party_size%]",key->cache.read(handle,key,3))),"retired fields");
            check("Nexus".equals(cache.read(reconnect,"location",3)) &&
                    "0".equals(cache.read(reconnect,"party_size",3)),"late retire");
            cache.retire(next);
        }
        check(count==945,"unexpected coverage");
        System.out.println("Core text matches sample header/footer substitutions: "+count+" cards.");
    }
}
