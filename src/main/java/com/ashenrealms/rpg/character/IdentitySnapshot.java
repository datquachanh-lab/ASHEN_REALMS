package com.ashenrealms.rpg.character;

import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;
import java.util.UUID;

public record IdentitySnapshot(UUID id,long generation,long epoch,long revision,
                               Race race,PlayerClass playerClass,CharacterGender gender) {
    public AppearanceSink.View appearance() {
        return new AppearanceSink.View(id,generation,epoch,revision,race,gender,playerClass);
    }
}
