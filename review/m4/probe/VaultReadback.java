package com.ashenrealms.rpg.database;
import com.ashenrealms.rpg.character.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.CompletionException;

public final class VaultReadback {
    public static void main(String[] args)throws Exception{
        var x=new GenerationIdentityTest();
        x.dir=Path.of(args[0]);
        var g=GuildManager.parse(args[1]);
        var ids=Files.readAllLines(x.dir.resolve("owners.txt")).stream().map(UUID::fromString).toList();
        if(!g.founder().equals(ids.getFirst()))throw new AssertionError();
        for(int pass=0;pass<2;pass++){
            x.open();
            try{
                var service=new GuildManager(x.db,x.manager).vault();
                for(int i=0;i<ids.size();i++){
                    var id=ids.get(i);
                    var stale=new GuildManager.Member(x.manager.sessions().beginSession(id),1);
                    var current=new GuildManager.Member(x.manager.sessions().beginSession(id),1);
                    for(var viewer:List.of(current,stale)){
                        for(String mode:List.of("recent",args[2],args[3])){
                            var code=mode.equals("recent")?null:UUID.fromString(mode);
                            String summary="empty";
                            try{
                                var results=service.history(g,viewer,code).join();
                                if(results.size()>1)throw new AssertionError();
                                if(!results.isEmpty()){
                                    var e=results.getFirst();
                                    summary=e.tx()+" "+e.deposit()+" "+e.material()+" "+e.quantity();
                                }
                            }catch(CompletionException ex){
                                if(!(ex.getCause() instanceof java.sql.SQLException sql)
                                    ||!"Not a current guild member".equals(sql.getMessage()))throw ex;
                                summary="denied";
                            }
                            System.out.println("statement "+pass+" "+i+" "+(viewer==current)+" "+mode+" "+summary);
                        }
                    }
                }
            }finally{x.close();}
        }
    }
}
