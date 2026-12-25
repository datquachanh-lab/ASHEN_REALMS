package com.ashenrealms.rpg;

import com.ashenrealms.rpg.resources.ResourceRecoveryLog;
import com.ashenrealms.rpg.resources.StoredResources;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.nio.channels.FileChannel;
import java.nio.channels.FileLock;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.UUID;
import java.util.logging.Logger;

/**
 * Isolated child-JVM helper for cross-process OS {@link FileLock} contention tests.
 * Uses stdin/stdout line pipes for deterministic coordination without {@code Thread.sleep}.
 */
public final class RecoveryLockHelperMain {

    private RecoveryLockHelperMain() {
    }

    public static void main(String[] args) throws Exception {
        String mode = args[0];
        Path recoveryPath = Path.of(args[1]);
        Logger logger = Logger.getLogger("CrossProcessHelper-" + mode);

        if ("HOLD_LOCK".equals(mode)) {
            UUID seedUuid = UUID.fromString(args[2]);
            ResourceRecoveryLog log = new ResourceRecoveryLog(recoveryPath, logger);
            boolean seeded = log.recordFailure(
                    "PROC_A_SEED",
                    new StoredResources(seedUuid, 90.0, 40.0, 80.0, 30.0, 1000L),
                    1L, 1, 1000L, "Seeded by Process A"
            );
            if (!seeded) {
                System.out.println("SEED_FAILED");
                System.out.flush();
                System.exit(2);
            }

            try (FileChannel channel = FileChannel.open(
                    recoveryPath, StandardOpenOption.CREATE, StandardOpenOption.WRITE);
                 FileLock lock = channel.lock()) {
                System.out.println("LOCKED:" + lock.isValid());
                System.out.flush();

                BufferedReader stdin = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
                String cmd;
                while ((cmd = stdin.readLine()) != null) {
                    if ("RELEASE".equals(cmd.trim())) {
                        break;
                    }
                }
            }
            System.out.println("RELEASED");
            System.out.flush();
            return;
        }

        if ("TRY_APPEND".equals(mode)) {
            UUID appendUuid = UUID.fromString(args[2]);
            ResourceRecoveryLog log = new ResourceRecoveryLog(recoveryPath, logger);
            BufferedReader stdin = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
            String cmd;
            while ((cmd = stdin.readLine()) != null) {
                String trimmed = cmd.trim();
                if ("ATTEMPT".equals(trimmed)) {
                    boolean ok = log.recordFailure(
                            "PROC_B",
                            new StoredResources(appendUuid, 55.0, 25.0, 65.0, 15.0, 2000L),
                            2L, 1, 2000L, "Attempt from Process B"
                    );
                    System.out.println("RESULT:" + ok + ":POISONED=" + log.isPoisoned());
                    System.out.flush();
                } else if ("EXIT".equals(trimmed)) {
                    break;
                }
            }
            return;
        }

        throw new IllegalArgumentException("Unknown mode: " + mode);
    }
}
