package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.database.GenerationFence;
import com.google.gson.Strictness;
import com.google.gson.stream.*;
import java.io.*;
import java.sql.*;
import java.util.*;

/** V4 floor flags are a projection. Only the journal can supply verified quest and Guardian proofs. */
final class ValtheraPassage {
    private ValtheraPassage() {}

    private static Set<String> parse(String raw,JsonToken type) throws SQLException {
        if(raw==null)throw new SQLException("Missing floor progress");
        try(var reader=new JsonReader(new StringReader(raw))){
            reader.setStrictness(Strictness.STRICT);
            reader.beginArray();
            Set<String> values=new HashSet<>();
            while(reader.hasNext()){
                if(reader.peek()!=type)throw new SQLException("Unexpected floor entry type");
                var entry=reader.nextString();
                if(entry.isBlank() || type==JsonToken.NUMBER && !entry.matches("[1-7]") || !values.add(entry))
                    throw new SQLException("Invalid or duplicate floor entry");
            }
            reader.endArray();
            if(reader.peek()!=JsonToken.END_DOCUMENT)throw new SQLException("Trailing floor data");
            return values;
        }catch(IOException|IllegalStateException e){throw new SQLException("Unreadable floor progress",e);}
    }
    private static String append(String raw,boolean empty,String json){
        int i=raw.lastIndexOf(']');
        return raw.substring(0,i)+(empty?"":",")+json+raw.substring(i);
    }

    static boolean project(Connection c,UUID owner,long gen,String seal,boolean eligible,boolean atGate) throws SQLException {
        if(c.getAutoCommit() || gen<=0 || GenerationFence.expected(owner)!=gen
                || GenerationFence.state(c,owner)!=gen || seal==null || !seal.matches("floor_0[1-7]_seal"))
            throw new SQLException("Unfenced Valthera passage");
        String floors,seals;
        try(var q=c.prepareStatement("SELECT unlocked_floors,obtained_seals FROM player_floors WHERE uuid=?")){
            q.setString(1,owner.toString());
            try(var rs=q.executeQuery()){
                if(!rs.next())throw new SQLException("Missing floor row");
                floors=rs.getString(1);
                seals=rs.getString(2);
            }
        }
        var ids=parse(floors,JsonToken.NUMBER);
        var marks=parse(seals,JsonToken.STRING);
        if(!ids.contains("1"))throw new SQLException("Missing origin floor");
        int current=seal.charAt(7)-'0';
        for(int i=1;i<current;i++)
            if(!ids.contains(Integer.toString(i+1)) || !marks.contains("floor_0"+i+"_seal"))
                throw new SQLException("Missing prior passage");
        String next=Integer.toString(current+1);
        if(!atGate)return eligible && (current==7 || ids.contains(next)) && marks.contains(seal);
        String nextFloors=current<7 && eligible && !ids.contains(next)?append(floors,false,next):floors;
        String nextSeals=marks.contains(seal)?seals:append(seals,marks.isEmpty(),"\""+seal+"\"");
        if(!nextFloors.equals(floors) || !nextSeals.equals(seals)){
            try(var q=c.prepareStatement("""
                UPDATE player_floors SET unlocked_floors=?,obtained_seals=?
                WHERE uuid=? AND unlocked_floors=? AND obtained_seals=?
                """)){
                q.setString(1,nextFloors);
                q.setString(2,nextSeals);
                q.setString(3,owner.toString());
                q.setString(4,floors);
                q.setString(5,seals);
                if(q.executeUpdate()!=1)throw new SQLException("Floor projection conflict");
            }
        }
        return eligible;
    }
}
