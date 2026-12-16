package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.TargetKind;
import com.google.gson.Gson;
import java.nio.file.*;
import java.util.*;

/** Replay a fresh combat fixture per skill and scene, sampling at 20 Hz. No Paper events. */
public final class ContactSamples extends BridgeFixture {
    private record Trace(int committedAt, List<Integer> hits, List<Integer> glints) {}

    private Trace record(String id, boolean occupied) {
        var damage=new ArrayList<Integer>();
        var glints=new ArrayList<Integer>();
        range=2;
        if (occupied) aim(spawn(new UUID(1,2),1,TargetKind.MOB,10000,10000));
        hits.observe(r -> {
            int tick=Math.toIntExact(now/50_000_000L);
            if (r.landed() && !r.parried() && r.appliedHp()>0) damage.add(tick);
            bridge.claimContactCue(r).ifPresent(c -> glints.add(tick));
        });
        try {
            var token=start(owner,id);
            int committed=-1;
            for(int tick=0;tick<=200;tick++) {
                if(tick>0) step(.05);
                if(committed<0 && token.state()==CastArbiter.State.COMMITTED) committed=tick;
            }
            if(committed<0 || (!occupied && !damage.isEmpty()) ||
                    !glints.equals(damage.stream().limit(1).toList())) throw new AssertionError(id);
            return new Trace(committed,damage,glints);
        } finally { bridge.close(); }
    }

    public static void main(String[] args) throws Exception {
        var rows=new TreeMap<String,List<Trace>>();
        for(var def:KitFixture.CATALOG.definitions()) {
            var id=def.id();
            rows.put(id,List.of(new ContactSamples().record(id,true),new ContactSamples().record(id,false)));
        }
        if(rows.size()!=31) throw new AssertionError();
        Files.writeString(Path.of(args[0]),new Gson().toJson(rows));
    }
}
