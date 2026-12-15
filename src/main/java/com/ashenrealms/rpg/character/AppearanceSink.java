package com.ashenrealms.rpg.character;

import com.ashenrealms.rpg.race.Race;
import java.util.UUID;

public interface AppearanceSink {
    record View(UUID id,long generation,long epoch,long revision,Race race,CharacterGender gender) {}
    void accept(View view);
    default void withdraw(View view) {}
}
