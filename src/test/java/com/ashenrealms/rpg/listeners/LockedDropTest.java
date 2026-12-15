package com.ashenrealms.rpg.listeners;

import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class LockedDropTest {
    record Piece(String id,int rev,boolean locked) {}
    final Piece one=new Piece("a",1,true), other=new Piece("b",1,true), old=new Piece("a",0,true);
    final List<Piece> current=new ArrayList<>(Arrays.asList(null,new Piece("a",1,true)));
    final List<Piece> drops=new ArrayList<>(List.of(one)),keep=new ArrayList<>();
    void run(){SkillInventoryListener.preserve(current,drops,keep,Piece::locked,Piece::id);}
    void unchanged(){
        var d=List.copyOf(drops);var k=List.copyOf(keep);run();
        assertEquals(d,drops);assertEquals(k,keep);
    }
    @Test void unique(){run();assertEquals(List.of(),drops);assertSame(one,keep.getFirst());}
    @Test void unrelated(){current.add(other);drops.add(other);run();assertTrue(drops.isEmpty());assertEquals(List.of(other,one),keep);}
    @Test void retry(){run();unchanged();assertEquals(1,keep.size());}
    @Test void absent(){current.clear();unchanged();}
    @Test void stale(){current.set(1,old);unchanged();}
    @Test void twinBag(){current.add(one);unchanged();}
    @Test void twinDrops(){drops.add(one);unchanged();}
    @Test void sameIdBag(){current.add(old);unchanged();}
    @Test void sameIdDrops(){drops.add(old);unchanged();}
    @Test void sameIdKeep(){keep.add(old);unchanged();}
    @Test void alreadyKept(){keep.add(one);unchanged();}
    void replace(Piece value){current.set(1,value);drops.set(0,value);}
    @Test void ordinary(){replace(new Piece("a",1,false));unchanged();}
    @Test void badId(){replace(new Piece("",1,true));unchanged();}
    @Test void flagOnly(){replace(new Piece(null,1,true));run();assertTrue(drops.isEmpty());assertEquals(1,keep.size());}
    @Test void flagTwins(){replace(new Piece(null,1,true));current.add(current.get(1));unchanged();}
}
