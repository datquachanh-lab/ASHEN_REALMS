package com.ashenrealms.rpg.appearance;

import com.ashenrealms.rpg.character.AppearanceSink.View;
import java.util.*;
import java.util.function.Predicate;

/** Paper thread. Even a player awaiting authentication occupies a Vanilla skin slot. */
final class R4Visits<P> {
    static final class Visit<P> {
        final P connection;
        private boolean admitted;
        private View view;
        UUID sent;
        boolean declined, warned;
        Visit(P connection) { this.connection=Objects.requireNonNull(connection); }
    }

    private final Map<UUID,Visit<P>> visits=new HashMap<>();

    private Visit<P> find(UUID id,P connection) {
        Visit<P> visit=visits.get(id);
        return visit!=null && visit.connection==connection ? visit : null;
    }

    void join(UUID id,P connection) {
        if(find(id,connection)==null)visits.put(id,new Visit<>(connection));
    }

    boolean admit(UUID id,P connection) {
        var visit=find(id,connection);
        if(visit==null || visit.admitted)return false;
        visit.admitted=true;
        return true;
    }

    Visit<P> viewer(UUID id,P connection) {
        var visit=find(id,connection);
        return visit!=null && visit.admitted ? visit : null;
    }

    boolean quit(UUID id,P connection) {
        var visit=find(id,connection);
        return visit!=null && visits.remove(id,visit);
    }

    boolean accept(P connection,View candidate,View confirmed) {
        var visit=viewer(candidate.id(),connection);
        if(visit==null || !candidate.equals(confirmed)
                || visit.view!=null && visit.view.revision()>=candidate.revision())return false;
        visit.view=candidate;
        return true;
    }

    boolean withdraw(View view) {
        var visit=visits.get(view.id());
        if(visit==null || !view.equals(visit.view))return false;
        visit.view=null;
        return true;
    }

    Map<UUID,Optional<R4Roster.Look>> roster(Predicate<P> authorized) {
        Map<UUID,Optional<R4Roster.Look>> result=new HashMap<>();
        for(var entry:Map.copyOf(visits).entrySet()){
            var visit=entry.getValue();
            View v=visit.view;
            var look=v!=null && v.gender()!=null && authorized.test(visit.connection)
                    ? new R4Roster.Look(v.race(),R4Roster.Gender.valueOf(v.gender().name()),v.role()) : null;
            result.put(entry.getKey(),Optional.ofNullable(look));
        }
        return result;
    }
}
