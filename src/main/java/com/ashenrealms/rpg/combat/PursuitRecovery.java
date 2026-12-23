package com.ashenrealms.rpg.combat;

/** One clock per spawn. Only consecutive idle AI observations count, never wall time. */
final class PursuitRecovery {
    private int last;
    private int elapsed;
    private boolean observing;

    void interrupt(){ observing=false; }

    boolean due(int tick,int cadence){
        if(cadence!=1 && cadence!=5)throw new IllegalArgumentException("AI cadence");
        if(observing && tick==last)return false;
        if(!observing || tick-last!=cadence){
            elapsed=0;
            observing=true;
        }else elapsed+=cadence;
        last=tick;
        if(elapsed<60)return false;
        elapsed-=20;
        return true;
    }
}
