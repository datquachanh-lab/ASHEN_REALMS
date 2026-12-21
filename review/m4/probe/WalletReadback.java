package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.character.AuctionManager;
import com.ashenrealms.rpg.character.GuildManager.Member;
import java.nio.file.Path;
import java.util.UUID;

public final class WalletReadback {
    public static void main(String[] args)throws Exception{
        var x=new GenerationIdentityTest();
        x.dir=Path.of(args[0]);
        x.open();
        try{
            var market=new AuctionManager(x.db,x.manager);
            for(int i=1;i<args.length;i++){
                var id=UUID.fromString(args[i]);
                var member=new Member(x.manager.sessions().beginSession(id),1);
                var balance=market.wallet(member).join();
                StringBuilder result=new StringBuilder("balance ").append(id).append(" ").append(balance.gold());
                for(var stock:balance.stock())result.append(" ").append(stock.asset()).append("=").append(stock.quantity());
                System.out.println(result);
            }
        }finally{x.close();}
    }
}
