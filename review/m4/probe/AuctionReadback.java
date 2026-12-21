package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.GuildManager.Member;
import com.ashenrealms.rpg.character.AuctionManager;
import java.nio.file.*;
import java.util.*;

/** Never settle a trade here. Open an isolated file copy for each historical point. */
public class AuctionReadback {
    public static void main(String[] args)throws Exception {
        var x=new GenerationIdentityTest();
        x.dir=Path.of(args[0]);
        UUID code=UUID.fromString(args[1]);
        var ids=Files.readAllLines(x.dir.resolve("owners.txt")).stream().map(UUID::fromString).toList();
        for(int pass=0;pass<2;pass++){
            x.open();
            try{
                var service=new AuctionManager(x.db,x.manager);
                for(var id:ids){
                    x.manager.sessions().beginSession(id);
                    var session=x.manager.sessions().beginSession(id);
                    var viewer=new Member(session,1);
                    var recent=service.history(viewer,null).join();
                    var exact=service.history(viewer,code).join();
                    if(!recent.equals(exact)||exact.size()>1)throw new AssertionError(id);
                    String summary="empty";
                    if(!exact.isEmpty()){
                        var r=exact.getFirst();
                        if(!r.id().equals(code))throw new AssertionError();
                        summary=r.status()+" "+r.asset()+" "+r.count()+" "+r.price();
                    }
                    System.out.println("statement "+pass+" "+id+" "+summary);
                }
            }finally{x.close();}
        }
    }
}
