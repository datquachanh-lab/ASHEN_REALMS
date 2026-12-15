package com.ashenrealms.rpg.listeners;

import org.bukkit.util.BoundingBox;
import org.bukkit.util.Vector;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import static org.junit.jupiter.api.Assertions.*;

class VanguardConeBoundaryTest {
    private boolean inside(double x,double z,double range,double angle){
        double sign=Math.copySign(1,x);
        BoundingBox box=new BoundingBox(x,-1,z,x+sign*.6,1,z+.6);
        return PaperSkillScene.contains(box,new Vector(0,0,0),new Vector(0,0,1),range,0,angle,false);
    }
    @ParameterizedTest @CsvSource({"3.2,70","3.5,110","4.5,90"})
    void nearestSurfaceAndNotCenter(double range,double angle) {
        assertTrue(inside(0,range,range,angle));
        assertFalse(inside(0,Math.nextUp(range),range,angle));
        assertFalse(inside(0,-2,range,angle));
        assertTrue(inside(0,0,range,angle));
    }
    @ParameterizedTest @CsvSource({"3.2,70,1","3.2,70,-1","3.5,110,1","3.5,110,-1","4.5,90,1","4.5,90,-1"})
    void symmetricEdge(double range,double angle,double side) {
        double lower=Math.toRadians(angle/2-.001);
        double upper=Math.toRadians(angle/2+.001);
        assertTrue(inside(side*2*Math.sin(lower),2*Math.cos(lower),range,angle));
        assertFalse(inside(side*2*Math.sin(upper),2*Math.cos(upper),range,angle));
    }
}