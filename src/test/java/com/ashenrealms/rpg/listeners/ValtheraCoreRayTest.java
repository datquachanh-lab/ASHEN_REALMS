package com.ashenrealms.rpg.listeners;

import org.bukkit.util.BoundingBox;
import org.bukkit.util.Vector;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraCoreRayTest {
    @Test void coreRequiresFrontHeightAndPrecision() {
        var box=new BoundingBox(-.3,0,-.3,.3,2,.3);
        var aim=new Vector(0,0,-1);
        var eye=new Vector(0,1.3,3);
        assertTrue(PaperSkillScene.chestRay(box,0,eye,aim,3));
        assertFalse(PaperSkillScene.chestRay(box,0,eye,aim,2));
        assertFalse(PaperSkillScene.chestRay(box,180,eye,aim,4));
        assertFalse(PaperSkillScene.chestRay(box,90,eye,aim,4));
        assertFalse(PaperSkillScene.chestRay(box,0,new Vector(.25,1.3,3),aim,4));
        assertFalse(PaperSkillScene.chestRay(box,0,new Vector(0,1.9,3),aim,4));
        assertFalse(PaperSkillScene.chestRay(box,0,new Vector(0,.7,3),aim,4));
        assertTrue(PaperSkillScene.chestRay(box,90,new Vector(-3,1.3,0),new Vector(1,0,0),4));
    }
}
