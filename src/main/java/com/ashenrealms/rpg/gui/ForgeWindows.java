package com.ashenrealms.rpg.gui;

import java.util.HashMap;
import java.util.Map;
import java.util.Objects;
import java.util.UUID;

/** Main thread. Player equality can span reconnects, so compare actual connections and holders by identity. */
final class ForgeWindows<P,H> {
    private record Window<P,H>(P player, H holder, BlacksmithGui.SessionState state) {}
    private record Cost<P>(P player, Object token) {}
    private final Map<UUID, Window<P,H>> windows = new HashMap<>();
    private final Map<UUID, Cost<P>> costs = new HashMap<>();

    void opened(UUID id, P player, H holder, BlacksmithGui.SessionState state) {
        windows.put(id, new Window<>(Objects.requireNonNull(player), Objects.requireNonNull(holder),
                Objects.requireNonNull(state)));
    }

    BlacksmithGui.SessionState visible(UUID id, P player, H holder) {
        var window = windows.get(id);
        return window != null && window.player == player && window.holder == holder ? window.state : null;
    }

    boolean active(UUID id) { return windows.containsKey(id); }

    void close(UUID id, P player, H holder) {
        if (visible(id,player,holder) != null) windows.remove(id);
    }

    void quit(UUID id, P player) {
        var window = windows.get(id);
        if (window != null && window.player == player) windows.remove(id);
        var cost = costs.get(id);
        if (cost != null && cost.player == player) costs.remove(id);
    }

    Object requestCost(UUID id, P player) {
        var pending = costs.get(id);
        if (pending != null && pending.player == player) return null;
        var token = new Object();
        costs.put(id, new Cost<>(player,token));
        return token;
    }

    boolean finishCost(UUID id, P player, Object token) {
        var pending = costs.get(id);
        if (pending == null || pending.player != player || pending.token != token) return false;
        costs.remove(id);
        return true;
    }
}
