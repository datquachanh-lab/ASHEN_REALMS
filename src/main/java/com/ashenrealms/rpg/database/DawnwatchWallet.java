package com.ashenrealms.rpg.database;

import java.sql.Connection;
import java.sql.SQLException;
import java.util.UUID;

/** Read-only local trade references. Never a balance authority for a transaction. */
public record DawnwatchWallet(long gold,long iron,long moss,long stones) {
    public static DawnwatchWallet read(Connection db,UUID owner,long generation)throws SQLException{
        if(generation<=0)throw new SQLException("Invalid generation");
        try(var query=db.prepareStatement("""
                SELECT p.gold, m.material_id, m.quantity
                FROM players p JOIN character_generations g ON p.uuid=g.uuid
                LEFT JOIN material_balances m ON m.owner_uuid=p.uuid AND m.owner_generation_id=g.generation_id
                   AND m.material_id IN ('mat_floor_01','mat_floor_02','stone_t1')
                WHERE p.uuid=? AND g.generation_id=?
                """)){
            query.setString(1,owner.toString());
            query.setLong(2,generation);
            try(var rows=query.executeQuery()){
                if(!rows.next())throw new SQLException("Missing character generation");
                long gold=rows.getLong(1),iron=0,moss=0,stones=0;
                if(rows.wasNull()||gold<0)throw new SQLException("Invalid gold");
                do{
                    String key=rows.getString(2);
                    if(key==null)continue;
                    long qty=rows.getLong(3);
                    if(rows.wasNull()||qty<0)throw new SQLException("Invalid quantity");
                    switch(key){
                        case "mat_floor_01" -> iron=qty;
                        case "mat_floor_02" -> moss=qty;
                        case "stone_t1" -> stones=qty;
                        default -> throw new SQLException("Unexpected material");
                    }
                }while(rows.next());
                return new DawnwatchWallet(gold,iron,moss,stones);
            }
        }
    }
}
