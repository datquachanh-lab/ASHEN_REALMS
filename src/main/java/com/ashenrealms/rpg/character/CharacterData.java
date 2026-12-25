package com.ashenrealms.rpg.character;

import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;

import java.util.Objects;
import java.util.UUID;

/**
 * Persistent player RPG character record keyed strictly by Minecraft {@link UUID}.
 */
public final class CharacterData {

    private final UUID uuid;
    private long generation;
    private CharacterGender gender;

    public long generation() { return generation; }
    public CharacterGender gender() { return gender; }

    public CharacterData withIdentity(long value, CharacterGender choice) {
        if (value < 0 || (generation != 0 && generation != value))
            throw new IllegalArgumentException("Character generation cannot change");
        generation = value;
        gender = choice;
        return this;
    }
    private String username;
    private Race race;
    private PlayerClass playerClass;
    private int level;
    private long xp;
    private int currentFloor;
    private long gold;
    private String guildId;
    private boolean tutorialCompleted;
    private final long createdAt;
    private long updatedAt;

    public CharacterData(
            UUID uuid,
            String username,
            Race race,
            PlayerClass playerClass,
            int level,
            long xp,
            int currentFloor,
            long gold,
            String guildId,
            boolean tutorialCompleted,
            long createdAt,
            long updatedAt
    ) {
        this.uuid = Objects.requireNonNull(uuid, "uuid must not be null");
        this.username = Objects.requireNonNull(username, "username must not be null");
        this.race = race;
        this.playerClass = playerClass;
        this.level = Math.max(1, level);
        this.xp = Math.max(0L, xp);
        this.currentFloor = Math.max(1, currentFloor);
        this.gold = Math.max(0L, gold);
        this.guildId = guildId;
        this.tutorialCompleted = tutorialCompleted;
        this.createdAt = createdAt;
        this.updatedAt = updatedAt;
    }

    /**
     * Creates a new character starting at Floor 1, Level 1 with the chosen race.
     *
     * @param uuid          player UUID
     * @param username      last known username
     * @param race          initial race
     * @param startingFloor starting tower floor (default 1)
     * @param nowMillis     epoch timestamp in milliseconds
     * @return new {@link CharacterData}
     */
    public static CharacterData createNew(
            UUID uuid,
            String username,
            Race race,
            int startingFloor,
            long nowMillis
    ) {
        return new CharacterData(
                uuid,
                username,
                race,
                null,
                1,
                0L,
                startingFloor,
                0L,
                null,
                false,
                nowMillis,
                nowMillis
        );
    }

    public UUID getUuid() {
        return uuid;
    }

    public String getUsername() {
        return username;
    }

    public void setUsername(String username) {
        this.username = Objects.requireNonNull(username, "username must not be null");
    }

    public Race getRace() {
        return race;
    }

    public void setRace(Race race) {
        this.race = race;
    }

    public boolean hasRace() {
        return race != null;
    }

    public PlayerClass getPlayerClass() {
        return playerClass;
    }

    public void setPlayerClass(PlayerClass playerClass) {
        this.playerClass = playerClass;
    }

    public boolean hasPlayerClass() {
        return playerClass != null;
    }

    public int getLevel() {
        return level;
    }

    public void setLevel(int level) {
        this.level = Math.max(1, level);
    }

    public long getXp() {
        return xp;
    }

    public void setXp(long xp) {
        this.xp = Math.max(0L, xp);
    }

    public int getCurrentFloor() {
        return currentFloor;
    }

    public void setCurrentFloor(int currentFloor) {
        this.currentFloor = Math.max(1, currentFloor);
    }

    public long getGold() {
        return gold;
    }

    public void setGold(long gold) {
        this.gold = Math.max(0L, gold);
    }

    public String getGuildId() {
        return guildId;
    }

    public void setGuildId(String guildId) {
        this.guildId = guildId;
    }

    public boolean isTutorialCompleted() {
        return tutorialCompleted;
    }

    public void setTutorialCompleted(boolean tutorialCompleted) {
        this.tutorialCompleted = tutorialCompleted;
    }

    public long getCreatedAt() {
        return createdAt;
    }

    public long getUpdatedAt() {
        return updatedAt;
    }

    public void setUpdatedAt(long updatedAt) {
        this.updatedAt = updatedAt;
    }

    /**
     * Creates a defensive snapshot for thread-safe asynchronous persistence.
     *
     * @return copied {@link CharacterData}
     */
    public CharacterData copy() {
        return new CharacterData(
                uuid,
                username,
                race,
                playerClass,
                level,
                xp,
                currentFloor,
                gold,
                guildId,
                tutorialCompleted,
                createdAt,
                updatedAt
        ).withIdentity(generation, gender);
    }
}
