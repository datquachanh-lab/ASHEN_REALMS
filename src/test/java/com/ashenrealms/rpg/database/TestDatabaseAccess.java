package com.ashenrealms.rpg.database;

import java.sql.Connection;
import java.sql.SQLException;

/** Test-only bridge for exercising package-private database operations from tests in other packages. */
public final class TestDatabaseAccess {

    private TestDatabaseAccess() {
    }

    public static <T> T executeSync(
            DatabaseManager databaseManager,
            DatabaseManager.SqlFunction<Connection, T> work
    ) throws SQLException {
        return databaseManager.executeSync(work);
    }
}
