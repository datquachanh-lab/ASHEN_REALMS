package com.ashenrealms.rpg;

import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.database.ShutdownResult;
import com.ashenrealms.rpg.database.ShutdownResult.FlushResult;

import java.util.function.Supplier;
import java.util.logging.Level;
import java.util.logging.Logger;

final class PluginShutdown {
    private PluginShutdown() {}

    static ShutdownResult stop(Runnable cancelTasks, DatabaseManager db, Supplier<FlushResult> resources,
                               Supplier<FlushResult> characters, Logger logger, long drain, long force, long lock) {
        cancelTasks.run();
        if (db == null) return ShutdownResult.clean();
        return db.shutdownWithRecoveryFlush(() -> {
            FlushResult res = flush(resources, "resources", logger);
            FlushResult chars = flush(characters, "characters", logger);
            return res.combine(chars);
        }, drain, force, lock);
    }

    private static FlushResult flush(Supplier<FlushResult> manager, String name, Logger logger) {
        try {
            return manager == null ? FlushResult.persisted() : manager.get();
        } catch (RuntimeException ex) {
            logger.log(Level.SEVERE, "[DATA_RECOVERY_UNSAFE] Unexpected " + name + " flush failure", ex);
            return FlushResult.failed(false);
        }
    }
}
