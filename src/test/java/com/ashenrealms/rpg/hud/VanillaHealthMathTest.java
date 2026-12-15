package com.ashenrealms.rpg.hud;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import static org.junit.jupiter.api.Assertions.*;

class VanillaHealthMathTest {
    @ParameterizedTest @CsvSource({"0.001,1000,0.5","75,150,10","150,150,20","180,150,20","4.9E-324,1.7976931348623157E308,0.5"})
    void positiveHealthUsesNormalizedLivingFloor(double hp, double max, double target) {
        assertEquals(new VanillaHealthView(target,0,true),VanillaHealthMath.compute(hp,max,0,true,true));
    }

    @ParameterizedTest @CsvSource({"0,100,0,true,true","-1,100,0,true,true","1,0,0,true,true","1,-1,0,true,true",
            "NaN,100,0,true,true","Infinity,100,0,true,true","1,NaN,0,true,true","1,Infinity,0,true,true",
            "1,100,NaN,true,true","1,100,Infinity,true,true","1,100,0,false,true","1,100,0,true,false"})
    void deadUnreadyOrNonFiniteNeverWrites(double hp,double max,double shield,boolean alive,boolean ready) {
        assertEquals(new VanillaHealthView(0,0,false),VanillaHealthMath.compute(hp,max,shield,alive,ready));
    }

    @Test void missingSnapshotSkipsProjection() { assertFalse(VanillaHealthMath.compute(null).shouldApply()); }

    @ParameterizedTest @CsvSource({"0,0","45,9","60,9","20,4"})
    void absorptionCapsAtNineOnTheSameMaximum(double shield,double result) {
        assertEquals(new VanillaHealthView(20,result,true),VanillaHealthMath.compute(100,100,shield,true,true));
    }

    @Test void negativeShieldSkipsBothWrites() {
        assertEquals(new VanillaHealthView(0,0,false),VanillaHealthMath.compute(100,100,-1,true,true));
    }
}
