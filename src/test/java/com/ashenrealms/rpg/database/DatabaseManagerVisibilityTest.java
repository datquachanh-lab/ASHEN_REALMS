package com.ashenrealms.rpg.database;

import org.junit.jupiter.api.Test;

import java.lang.reflect.Modifier;

import static org.junit.jupiter.api.Assertions.assertFalse;

class DatabaseManagerVisibilityTest {

    @Test
    void executeSyncIsNotPublicApi() throws NoSuchMethodException {
        var method = DatabaseManager.class.getDeclaredMethod("executeSync", DatabaseManager.SqlFunction.class);
        int modifiers = method.getModifiers();
        assertFalse(Modifier.isPublic(modifiers));
        assertFalse(Modifier.isProtected(modifiers));
        assertFalse(Modifier.isPrivate(modifiers));
    }
}
