package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.AuctionManager;
import com.ashenrealms.rpg.character.GuildManager.Member;
import java.nio.file.Path;
import java.util.*;

public final class CatalogueReadback {
    public static void main(String[] args)throws Exception{
        var x=new GenerationIdentityTest();
        x.dir=Path.of(args[0]);
        int checked=0;
        x.open();
        try{
            var market=new AuctionManager(x.db,x.manager);
            for(String id:Arrays.copyOfRange(args,3,args.length)){
                var member=new Member(x.manager.sessions().beginSession(UUID.fromString(id)),1);
                for(int i=1;i<=21;i++){
                    String asset=i<8?"stone_t"+i:String.format(Locale.ROOT,"mat_floor_%02d",i-7);
                    for(boolean mine:List.of(false,true)){
                        var result=market.catalogue(member,1,mine,asset).join();
                        boolean match=asset.equals("stone_t3")&&!args[1].equals("-")&&(!mine||id.equals(args[2]));
                        if(result.more()||result.lots().size()!=(match?1:0))throw new AssertionError(asset);
                        if(match){
                            var lot=result.lots().getFirst();
                            if(!lot.seller().toString().equals(args[2])||!lot.id().toString().equals(args[1])
                                    ||lot.generation()!=1||lot.count()!=3||lot.price()!=120||!lot.asset().equals(asset))
                                throw new AssertionError(lot);
                        }
                        checked++;
                    }
                }
            }
        }finally{x.close();}
        System.out.println("catalogue verified "+checked);
    }
}
