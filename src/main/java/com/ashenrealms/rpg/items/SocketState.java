package com.ashenrealms.rpg.items;

import java.util.ArrayList;
import java.util.List;
import java.util.Objects;

/**
 * Immutable rune socket state for an {@link ItemInstance}.
 */
public record SocketState(
        int unlockedSockets,
        int brokenSockets,
        List<String> socketedRunes
) {
    public static final SocketState EMPTY = new SocketState(0, 0, List.of());

    public SocketState {
        if (unlockedSockets < 0) {
            throw new IllegalArgumentException("unlockedSockets must be >= 0, got: " + unlockedSockets);
        }
        if (brokenSockets < 0) {
            throw new IllegalArgumentException("brokenSockets must be >= 0, got: " + brokenSockets);
        }
        Objects.requireNonNull(socketedRunes, "socketedRunes must not be null");
        for (String runeId : socketedRunes) {
            if (runeId == null || runeId.isBlank()) {
                throw new IllegalArgumentException("socketedRunes must not contain blank ids");
            }
        }
        if (socketedRunes.size() > unlockedSockets) {
            throw new IllegalArgumentException(
                    "socketedRunes (" + socketedRunes.size() + ") exceeds unlockedSockets (" + unlockedSockets + ")");
        }
        socketedRunes = List.copyOf(socketedRunes);
    }

    public int freeSockets() {
        return unlockedSockets - socketedRunes.size();
    }

    public SocketState withUnlockedSocket() {
        return new SocketState(unlockedSockets + 1, brokenSockets, socketedRunes);
    }

    public SocketState withBrokenSocket() {
        return new SocketState(unlockedSockets, brokenSockets + 1, socketedRunes);
    }

    public SocketState withRepairedBrokenSocket() {
        if (brokenSockets == 0) {
            throw new IllegalStateException("No broken sockets to repair");
        }
        return new SocketState(unlockedSockets + 1, brokenSockets - 1, socketedRunes);
    }

    public SocketState withSocketedRune(String runeId) {
        if (freeSockets() <= 0) {
            throw new IllegalStateException("No free sockets available");
        }
        List<String> next = new ArrayList<>(socketedRunes);
        next.add(runeId);
        return new SocketState(unlockedSockets, brokenSockets, next);
    }
}
