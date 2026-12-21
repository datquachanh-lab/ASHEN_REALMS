package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.crafting.*;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.world.valthera.FieldSources;
import java.nio.file.*;
import java.util.*;
import static com.ashenrealms.rpg.database.ClimbFixture.check;
import static com.ashenrealms.rpg.crafting.TransactionCoordinator.TxStatus.COMMITTED_DELIVERED;

public final class ArsenalFinish {
    final ArsenalCosts branch;
    final ClimbFixture s;
    final int[] kills=new int[8];
    final Map<Integer,Integer> fields=new HashMap<>();
    ArsenalFinish(Path dir,UUID owner)throws Exception{
        branch=new ArsenalCosts(dir,owner);s=branch.s;
    }
    long available(int t,Map<String,Long> bag){
        return t==0?0:bag.getOrDefault("stone_t"+t,0L)+available(t-1,bag)/s.upgrades.getStoneFusion().ratio();
    }
    void synth(int t,long target){
        var rule=s.upgrades.getStoneFusion();
        long need=target-s.bag().getOrDefault("stone_t"+t,0L);
        if(need<=0)return;
        check(t>1,"no lower stone");
        synth(t-1,need*rule.ratio());
        var service=new StoneFusionEngine(s.db.coordinator(),s.registry,s.upgrades);
        for(long i=0;i<need;i++){
            var result=service.fuse(UUID.randomUUID(),s.id,Tier.valueOf("T"+(t-1))).join();
            check(result.status()==COMMITTED_DELIVERED,"fusion "+result);
        }
    }
    void hunt(int stone){
        int f=stone==6?7:stone;
        check(f>=4&&f<=7,"unexpected farm");
        s.floor=f;s.upper=s.route.floor(f);s.atlas=s.upper.atlas();s.q=s.upper.quests();
        check(s.q.forgeTier()-1==stone,"wrong stone");
        int i=fields.computeIfAbsent(f,key->{
            var lookup=new FieldSources(s.rules,s.upper,id->s.upper.book().require(s.upper.worldName(),id).mob());
            var pick=lookup.upgradeStone(50,0.5,0.5);
            int field=pick.source().index();
            double chance=lookup.stonePercent(field,50);
            check(chance>0,"no drop");
            System.out.println("farm "+s.id+" "+f+" "+(field+1)+" "+chance);
            return field;
        });
        check(++s.n<=25000,"hunt cap");
        var gate=s.atlas.waypoint(i).orElseThrow();
        var mob=s.atlas.zones().get(i).roll(s.spawn);
        var point=new com.ashenrealms.rpg.world.valthera.Valthera.Point(gate.x()+.5,gate.z()+.5);
        int level=s.upper.level(s.upper.book().require(s.upper.worldName(),mob).mob(),point,s.spawn);
        var kill=new com.ashenrealms.rpg.world.valthera.ValtheraLoot.Kill(UUID.randomUUID(),s.id,1,mob,level,branch.row().getLevel());
        check(s.loot.settle(kill).join().creditedNow(),"loot");
        kills[f]++;
    }
    void run()throws Exception{
        try{
            s.db.open();s.bind();branch.register(false);
            var upgrade=new TierUpgradeEngine(s.db.coordinator(),s.registry,s.upgrades,Math::random);
            for(int t=1;t<=6;t++){
                for(String name:branch.names.values()){
                    for(;;){
                        var i=branch.a.items().get(name);
                        if(i.tier().getValue()>t)break;
                        check(i.tier().getValue()==t,"missing tier");
                        var rule=s.upgrades.findUpgradeRule(i.tier()).orElseThrow();
                        while(available(t,s.bag())<rule.stoneCost())hunt(t);
                        synth(t,rule.stoneCost());
                        var result=upgrade.upgrade(UUID.randomUUID(),s.id,i.instanceId(),i.revision()).join();
                        check(result.status()==COMMITTED_DELIVERED,"upgrade "+result);
                    }
                }
            }
            var prev=branch.a.items();
            check(prev.size()==9&&prev.values().stream().filter(i->i.tier().isMax()).count()==7,"full kit");
            s.db.restart();branch.names.clear();branch.register(false);
            check(prev.equals(branch.a.items()),"reopen");
            System.out.println("finish "+s.id+" "+s.n+" "+branch.row().getGold()+" "+Arrays.toString(kills));
        }finally{s.db.close();}
    }
    public static void main(String[] args)throws Exception{
        for(String arg:Files.readAllLines(Path.of(args[0],"actors.txt"))){
            var pair=arg.split(" ");
            new ArsenalFinish(Path.of(args[0],pair[0]),UUID.fromString(pair[1])).run();
        }
    }
}
