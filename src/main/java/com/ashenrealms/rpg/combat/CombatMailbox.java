package com.ashenrealms.rpg.combat;

import java.util.ArrayDeque;
import java.util.Queue;

/** Worker callbacks only enqueue Java tasks. The scheduled Paper task executes them on the main thread. */
public final class CombatMailbox {
    private final Queue<Runnable> pending = new ArrayDeque<>();
    private boolean closed;

    public synchronized void post(Runnable task) {
        if (!closed) pending.add(task);
    }

    public void drain() {
        Runnable next;
        while ((next = poll()) != null) next.run();
    }

    private synchronized Runnable poll() { return pending.poll(); }

    public synchronized void close() {
        closed = true;
        pending.clear();
    }
}
