package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.valthera.ValtheraLoot.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import net.kyori.adventure.text.event.ClickEvent;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class HuntMessagesTest {
    final UUID world=UUID.randomUUID();
    final Life owner=new Life(new SessionKey(UUID.randomUUID(),3),7,world);
    final Life peer=new Life(new SessionKey(UUID.randomUUID(),5),9,world);
    final Map<UUID,Life> audience=Map.of(owner.id(),owner,peer.id(),peer);
    final HuntMessages queue=new HuntMessages();
    final Kill kill=new Kill(UUID.randomUUID(),owner.id(),2,"valthera_ashen_wolf",1,1);
    final UUID receipt=UUID.nameUUIDFromBytes(("VALTHERA_MATERIALS_V1/"+kill.encounter()+"/"+owner.id())
            .getBytes(StandardCharsets.UTF_8));
    PaidHunt paid(boolean fresh) {
        return new PaidHunt(new Result(receipt,fresh,Map.of("mat_floor_02",1),13,11),List.of(new Share(peer.id(),4,12)));
    }
    @Test void onlyPersonalReceiptsAndNoLeakInSharedText(){
        for(int i=0;i<2;i++)HuntMessages.distribute(audience,kill,paid(true),(life,award)->queue.offer(life,award,1));
        queue.offer(owner,new HuntMessages.Award(UUID.randomUUID(),2,21,0,6,Map.of("mat_floor_02",1)),37);
        queue.offer(owner,new HuntMessages.Award(UUID.randomUUID(),1,111,0,0,Map.of()),38);
        queue.flush(40,(life,t)->fail());
        Map<Life,String> messages=new HashMap<>();
        queue.flush(41,(life,t)->{
            var message=t.message(null);
            assertNull(message.clickEvent());
            assertEquals(ClickEvent.runCommand("/ashen hunt history"),message.children().getLast().clickEvent());
            assertEquals(life==owner?2:4,t.generation());
            assertNull(messages.put(life,PlainTextComponentSerializer.plainText().serialize(message)));
        });
        assertEquals(2,messages.size());
        assertTrue(messages.get(owner).contains("+34 XP  +17 vàng"));
        assertTrue(messages.get(owner).contains("mat_floor_02 ×2"));
        assertTrue(messages.get(peer).contains("+12 XP đội"));
        assertFalse(messages.get(peer).contains("vàng") || messages.get(peer).contains("mat_floor"));
        queue.flush(500,(life,t)->fail());
    }
    @Test void noReplayOrCrossEncounter(){
        HuntMessages.distribute(audience,kill,paid(false),(l,a)->fail());
        var other=new Kill(UUID.randomUUID(),owner.id(),2,kill.mob(),1,1);
        HuntMessages.distribute(audience,other,paid(true),(l,a)->fail());
        HuntMessages.distribute(Map.of(),kill,paid(true),(l,a)->fail());
    }
    @Test void staleCallbacksAndRetiredLifeDoNotReachReconnect(){
        var lives=new SkillLives();
        var mailbox=new CombatMailbox();
        lives.current.putAll(audience);
        HuntMessages.distribute(audience,kill,paid(true),(l,a)->lives.post(mailbox,l,()->queue.offer(l,a,10)));
        lives.retire(peer);
        lives.current.put(peer.id(),new Life(new SessionKey(peer.id(),6),10,world));
        mailbox.drain();
        queue.retire(owner);
        queue.flush(50,(l,t)->fail());
    }
    @Test void tickWrapAndShutdown(){
        queue.offer(peer,new HuntMessages.Award(receipt,4,0,12,0,Map.of()),Integer.MAX_VALUE-10);
        queue.flush(Integer.MIN_VALUE+28,(l,t)->fail());
        var sent=new ArrayList<Life>();
        queue.flush(Integer.MIN_VALUE+29,(l,t)->sent.add(l));
        assertEquals(List.of(peer),sent);
        queue.offer(owner,new HuntMessages.Award(receipt,2,1,0,1,Map.of()),100);
        queue.clear();
        queue.flush(150,(l,t)->fail());
    }
}
