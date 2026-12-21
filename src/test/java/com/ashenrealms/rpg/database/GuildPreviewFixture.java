package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.GuildManager;
import com.ashenrealms.rpg.character.GuildManager.*;
import java.nio.file.Path;
import java.util.UUID;
import static com.ashenrealms.rpg.character.GuildVault.Result.APPLIED;
import static org.junit.jupiter.api.Assertions.assertEquals;

/** Expose the existing SQLite vault fixture to listener tests, without Paper or synthetic removal tokens. */
public final class GuildPreviewFixture implements AutoCloseable {
    private final ValtheraVaultTest state=new ValtheraVaultTest();
    public void open(Path dir)throws Exception{
        state.open(dir);
        assertEquals(APPLIED,state.vault.move(UUID.randomUUID(),state.guild,state.b,state.b,true,"stone_t3",8).join());
        state.offline(state.b);
    }
    public Member leader(){return state.boss;}
    public Member recipient(){return state.c;}
    public Guild guild(){return state.guild;}
    public GuildManager service(){return state.x.service;}
    public long balance(){return state.balance(state.c);}
    public void close(){state.close();}
}
