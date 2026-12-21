package com.ashenrealms.rpg.listeners;

import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.listeners.PaperValthera.huntHeight;

class ValtheraCavernTest {
    @Test void nearestSurfaceWinsOverRoofAndFloorBelow(){
        assertEquals(62,huntHeight(62,y->y==62 || y==69 || y==57));
        assertEquals(-30,huntHeight(-29.6,y->y==-30 || y==-29));
        assertEquals(61,huntHeight(60.9,y->y==60 || y==61));
        assertEquals(54,huntHeight(62,y->y==54 || y==70));
        assertEquals(70,huntHeight(62.25,y->y==54 || y==70));
    }
    @Test void boundedColumnSearchAndNoRemoteSpawn(){
        List<Integer> visited=new ArrayList<>();
        assertEquals(Integer.MIN_VALUE,huntHeight(62,y->{visited.add(y);return y<54 || y>70;}));
        assertEquals(17,new HashSet<>(visited).size());
        assertEquals(17,visited.size());
        assertEquals(Integer.MIN_VALUE,huntHeight(62.1,y->y==54));
        assertEquals(Integer.MIN_VALUE,huntHeight(Double.NaN,y->true));
    }
}
