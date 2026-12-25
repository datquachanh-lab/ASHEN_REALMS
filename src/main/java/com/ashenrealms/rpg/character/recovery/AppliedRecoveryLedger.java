package com.ashenrealms.rpg.character.recovery;

import java.io.IOException;
import java.nio.file.Path;
import java.time.Clock;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import java.util.logging.Logger;

import static com.ashenrealms.rpg.character.recovery.RecoveryFormat.*;

public final class AppliedRecoveryLedger {
    static final Map<Path,UUID> SESSION = new ConcurrentHashMap<>();
    private static final Object[] LOCKS = new Object[64];
    static { Arrays.setAll(LOCKS, i -> new Object()); }
    static Object lock(Path path) {
        return LOCKS[Math.floorMod(path.toAbsolutePath().normalize().hashCode(), LOCKS.length)];
    }

    final CompactionStore store;
    final Object lock;

    public AppliedRecoveryLedger(Path directory, Logger logger) throws IOException {
        this(new CompactionStore(directory, Log.LEDGER, new RecoveryStorageOps(){}, Clock.systemUTC(), logger, UUID::randomUUID, SESSION));
    }

    AppliedRecoveryLedger(CompactionStore store) throws IOException {
        this.store = store;
        lock = lock(store.main.getParent());
        synchronized (lock) { store.open(); index(store.active().image()); }
    }

    Map<UUID,Frame> index(LogImage image) throws IOException {
        Map<UUID,Frame> found = new LinkedHashMap<>();
        for (Frame entry : image.frames()) {
            Frame old = found.putIfAbsent(entry.id(),entry);
            if (old == null) continue;
            if (!old.matches(entry)) {
                store.quarantine.save(store.main,entry.raw(),"conflicting ledger recovery_id",null);
                throw new Invalid("conflicting ledger recovery_id");
            }
            store.logger.warning("Duplicate applied recovery_id " + entry.id());
        }
        return found;
    }

    void append(Frame applied) throws IOException {
        store.ensureWritable();
        store.io.write(store.main, applied.ledger(store.clock.millis()), true);
    }

    public void compact() throws IOException {
        synchronized (lock) {
            LogImage image = store.active().image();
            store.compact(image,List.copyOf(index(image).values()));
        }
    }
}
