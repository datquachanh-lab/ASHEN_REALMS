package com.ashenrealms.rpg.resources;

import com.ashenrealms.rpg.combat.AppliedLoss;

import java.util.EnumMap;
import java.util.Map;
import java.util.Objects;
import java.util.UUID;
import java.util.logging.Logger;

/**
 * Thread-safe mutable container for a player's 4 RPG resources: HP, MP, STA, and Poise.
 *
 * <p>Enforces strict bounds: {@code 0 <= current <= max}, {@code max >= minMaximum},
 * rejects {@code NaN}, infinity, overflow, and consumption exceeding current value.
 */
public final class CharacterResources {

    public record RestoreResult(CharacterResources resources, boolean repaired) {
    }

    private final UUID ownerUuid;
    private final Map<ResourceType, Double> currentValues = new EnumMap<>(ResourceType.class);
    private final Map<ResourceType, Double> maxValues = new EnumMap<>(ResourceType.class);

    public CharacterResources(UUID ownerUuid, Map<ResourceType, Double> initialMaximums) {
        this(ownerUuid, initialMaximums, initialMaximums);
    }

    public CharacterResources(
            UUID ownerUuid,
            Map<ResourceType, Double> initialMaximums,
            Map<ResourceType, Double> initialCurrents
    ) {
        this.ownerUuid = Objects.requireNonNull(ownerUuid, "ownerUuid must not be null");
        Objects.requireNonNull(initialMaximums, "initialMaximums must not be null");
        Objects.requireNonNull(initialCurrents, "initialCurrents must not be null");
        for (ResourceType type : ResourceType.values()) {
            Double rawMax = initialMaximums.get(type);
            double validMax = validateMax(type, rawMax != null ? rawMax : type.getMinMaximum());
            maxValues.put(type, validMax);

            Double rawCurrent = initialCurrents.get(type);
            double sanitizedCurrent = (rawCurrent == null || Double.isNaN(rawCurrent))
                    ? validMax
                    : (rawCurrent == Double.POSITIVE_INFINITY ? validMax
                    : (rawCurrent == Double.NEGATIVE_INFINITY ? 0.0
                    : Math.max(0.0, Math.min(validMax, rawCurrent))));
            currentValues.put(type, sanitizedCurrent);
        }
    }

    /**
     * Restores persisted SQLite resource values against recalculated maximums using {@code CLAMP_CURRENT}
     * semantics while safely sanitizing any {@code NaN}, infinite, negative, or oversized stored values.
     */
    public static RestoreResult fromStored(
            UUID uuid,
            Map<ResourceType, Double> maxValuesByType,
            StoredResources stored,
            Logger logger
    ) {
        Objects.requireNonNull(uuid, "uuid must not be null");
        Objects.requireNonNull(maxValuesByType, "maxValuesByType must not be null");
        Objects.requireNonNull(stored, "stored must not be null");

        EnumMap<ResourceType, Double> validMaxMap = new EnumMap<>(ResourceType.class);
        EnumMap<ResourceType, Double> sanitizedCurrents = new EnumMap<>(ResourceType.class);
        boolean repaired = false;

        for (ResourceType type : ResourceType.values()) {
            Double rawMax = maxValuesByType.get(type);
            double validMax = validateMax(type, rawMax != null ? rawMax : type.getMinMaximum());
            validMaxMap.put(type, validMax);

            double rawCurrent = stored.get(type);
            double sanitized;
            if (Double.isNaN(rawCurrent)) {
                repaired = true;
                sanitized = validMax;
                if (logger != null) {
                    logger.warning("[ResourceRestore] Corrupted NaN stored value for " + uuid
                            + " (" + type.name() + "); resetting to max " + validMax + ".");
                }
            } else if (rawCurrent == Double.POSITIVE_INFINITY || rawCurrent > validMax) {
                repaired = true;
                sanitized = validMax;
                if (logger != null && !Double.isFinite(rawCurrent)) {
                    logger.warning("[ResourceRestore] Corrupted +Infinity stored value for " + uuid
                            + " (" + type.name() + "); clamping to max " + validMax + ".");
                }
            } else if (rawCurrent == Double.NEGATIVE_INFINITY || rawCurrent < 0.0) {
                repaired = true;
                sanitized = 0.0;
                if (logger != null) {
                    logger.warning("[ResourceRestore] Negative/infinite stored value for " + uuid
                            + " (" + type.name() + "): " + rawCurrent + "; clamping to 0.0.");
                }
            } else {
                sanitized = rawCurrent;
            }
            sanitizedCurrents.put(type, sanitized);
        }

        return new RestoreResult(new CharacterResources(uuid, validMaxMap, sanitizedCurrents), repaired);
    }

    public synchronized double getCurrent(ResourceType type) {
        Objects.requireNonNull(type, "type must not be null");
        return currentValues.getOrDefault(type, 0.0);
    }

    public synchronized double getMax(ResourceType type) {
        Objects.requireNonNull(type, "type must not be null");
        return maxValues.getOrDefault(type, type.getMinMaximum());
    }

    static void validateLoss(ResourceType type, double requested) {
        if ((type != ResourceType.HP && type != ResourceType.POISE)
                || !Double.isFinite(requested) || requested < 0) {
            throw new IllegalArgumentException("Loss requires HP or POISE and a finite non-negative amount");
        }
    }

    public synchronized AppliedLoss applyLossUpToCurrent(ResourceType type, double requested) {
        validateLoss(type, requested);
        double before = currentValues.get(type);
        double applied = Math.min(before, requested);
        double after = before - applied;
        if (applied > 0) currentValues.put(type, after);
        return new AppliedLoss(AppliedLoss.Status.APPLIED, before, applied, after, before > 0 && after == 0);
    }

    public synchronized ResourceOperationResult consume(ResourceType type, double amount) {
        Objects.requireNonNull(type, "type must not be null");
        if (!Double.isFinite(amount) || amount <= 0.0) {
            return ResourceOperationResult.INVALID_AMOUNT;
        }
        double current = currentValues.getOrDefault(type, 0.0);
        if (amount > current) {
            return ResourceOperationResult.INSUFFICIENT_RESOURCE;
        }
        double updated = current - amount;
        if (!Double.isFinite(updated) || updated < 0.0) {
            updated = 0.0;
        }
        currentValues.put(type, updated);
        return ResourceOperationResult.SUCCESS;
    }

    public synchronized ResourceOperationResult restore(ResourceType type, double amount) {
        Objects.requireNonNull(type, "type must not be null");
        if (!Double.isFinite(amount) || amount <= 0.0) {
            return ResourceOperationResult.INVALID_AMOUNT;
        }
        double current = currentValues.getOrDefault(type, 0.0);
        double max = maxValues.getOrDefault(type, type.getMinMaximum());
        if (current >= max) {
            return ResourceOperationResult.ALREADY_FULL;
        }
        double sum = current + amount;
        double updated = (!Double.isFinite(sum) || sum > max) ? max : sum;
        currentValues.put(type, updated);
        return ResourceOperationResult.SUCCESS;
    }

    /**
     * Updates maximum value for {@code type} and adjusts {@code current} according to {@code policy}
     * without ever auto-refilling depleted resources under {@link ResourceMaxChangePolicy#CLAMP_CURRENT}.
     */
    public synchronized ResourceOperationResult updateMax(
            ResourceType type,
            double newMax,
            ResourceMaxChangePolicy policy
    ) {
        Objects.requireNonNull(type, "type must not be null");
        Objects.requireNonNull(policy, "policy must not be null");
        if (!Double.isFinite(newMax) || newMax < type.getMinMaximum()) {
            return ResourceOperationResult.INVALID_AMOUNT;
        }

        double clampedNewMax = type.clampMaximum(newMax);
        double oldMax = maxValues.getOrDefault(type, type.getMinMaximum());
        double current = currentValues.getOrDefault(type, 0.0);

        double adjustedCurrent = switch (policy) {
            case CLAMP_CURRENT -> Math.min(current, clampedNewMax);
            case PRESERVE_RATIO -> {
                if (oldMax <= 0.0) {
                    yield Math.min(current, clampedNewMax);
                }
                double ratio = current / oldMax;
                double scaled = ratio * clampedNewMax;
                if (!Double.isFinite(scaled)) {
                    yield clampedNewMax;
                }
                yield Math.max(0.0, Math.min(clampedNewMax, scaled));
            }
        };

        maxValues.put(type, clampedNewMax);
        currentValues.put(type, Math.max(0.0, Math.min(clampedNewMax, adjustedCurrent)));
        return ResourceOperationResult.SUCCESS;
    }

    public synchronized ResourceSnapshot snapshot() {
        return new ResourceSnapshot(ownerUuid, currentValues, maxValues);
    }

    public UUID getOwnerUuid() {
        return ownerUuid;
    }

    private static double validateMax(ResourceType type, double rawMax) {
        if (!Double.isFinite(rawMax) || rawMax < type.getMinMaximum()) {
            throw new IllegalArgumentException("Invalid max resource for " + type.name() + ": " + rawMax);
        }
        return type.clampMaximum(rawMax);
    }
}
