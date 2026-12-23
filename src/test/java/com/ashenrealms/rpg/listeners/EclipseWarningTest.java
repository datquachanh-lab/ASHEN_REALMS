package com.ashenrealms.rpg.listeners;

import java.util.ArrayList;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.world.valthera.FallenGuardian.*;
import static java.lang.Math.*;

class EclipseWarningTest {
    record Dot(double f, double s) {}

    @Test void warnBothSweepsWithoutPredictingAHitInTheFlightCorridor() {
        var move=profile().moves().stream().filter(m->ECLIPSE.equals(m.clip())).findFirst().orElseThrow();
        assertTrue(covers(move,2,6,0));
        assertFalse(EclipseWarning.sweep(move,6,0));
        assertTrue(EclipseWarning.sweep(move,-1,4));
        assertTrue(EclipseWarning.sweep(move,-1,-4));
        for(int i=-30;i<=65;i++)for(int j=-65;j<=65;j++){
            double f=i/10.,s=j/10.;
            assertEquals(covers(move,0,f,s)||covers(move,1,f,s),EclipseWarning.sweep(move,f,s));
        }
    }

    @Test void outlineFollowsBothLimitsIncludingLandingDrift() {
        for(int k=0;k<=670;k++){
            double d=k/100.;
            var points=new ArrayList<Dot>();
            EclipseWarning.outline(d,(f,s)->points.add(new Dot(f,s)));
            assertEquals(32,points.size());
            for(int i=0;i<32;i++){
                Dot p=points.get(i),q=points.get((i+1)%32);
                double range=hypot(p.f,p.s),radius=hypot(p.f-d,p.s);
                assertTrue(range<=6.5+1e-9 && radius<=2.25+1e-9);
                assertTrue(abs(range-6.5)<1e-9 || abs(radius-2.25)<1e-9);
                assertTrue(hypot(q.f-p.f,q.s-p.s)<.65);
            }
            if(d>4.25)assertTrue(points.stream().anyMatch(p->abs(p.f-6.5)<.05));
        }
    }

    @Test void invalidLandingEmitsNothing(){
        for(double d:new double[]{-1,9,Double.NaN,Double.POSITIVE_INFINITY})
            EclipseWarning.outline(d,(f,s)->fail("unexpected landing marker"));
    }
}
