package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.crafting.*;
import com.ashenrealms.rpg.gui.ForgeSources;
import java.nio.file.*;
import java.io.*;
import java.util.*;

/** Solo progression to a full set. Weapon milestone first, one armor piece at a time. */
public class ArmorJourney extends TowerJourney.Run {
    final TowerJourney tower;
    final CraftingRecipe[] recipes;
    final int policy;
    final int[] tiers=new int[4];
    final Random armorRoll;
    int misses,tries,waits,minis,spent,used,combined,atGate,atExit,shortStone,shortCash,shortBase;
    ArmorJourney(TowerJourney tower,CraftingRecipe[] recipes,int policy,int sample){
        tower.super(sample,0,1);
        this.tower=tower;
        this.recipes=recipes;
        this.policy=policy;
        armorRoll=new Random(671981L+sample);
    }
    void huntMore(){
        waits++;
        if(policy==2&&waits%41==0){camp(false);minis++;}
        else roam();
    }
    void craft(int j){
        var r=recipes[j];
        while(have(r.materialAId())<r.materialAAmount()||have(r.materialBId())<r.materialBAmount()||gold<r.goldCost()){
            shortBase++;
            huntMore();
        }
        spend(r.materialAId(),r.materialAAmount());
        spend(r.materialBId(),r.materialBAmount());
        gold-=r.goldCost();spent+=Math.toIntExact(r.goldCost());
        tiers[j]=1;
    }
    @Override void prepareGuardian(int f){
        missesCheck(f);
        waits=minis=tries=spent=used=combined=shortBase=shortStone=shortCash=0;
        atGate=count;
        int from=Math.min(f,6);
        var r=tower.upgrades.findUpgradeRule(ForgeSources.dropTier(from)).orElseThrow();
        var fusion=tower.upgrades.getStoneFusion();
        String stone=tower.stones[from],previous=tower.stones[from-1];
        for(int j=0;j<4;j++){
            if(f==1)craft(j);
            if(tiers[j]==from+1)continue;
            if(tiers[j]!=from)throw new AssertionError("tier gap");
            while(true){
                long deficit=Math.max(0,r.stoneCost()-have(stone));
                boolean fuse=deficit>0&&from>1&&have(previous)>=deficit*fusion.ratio();
                long fee=fuse?deficit*fusion.goldCost():0;
                if((deficit>0&&!fuse)||gold<r.goldCost()+fee){
                    if(f==6&&policy==1){atExit=j;return;}
                    if(deficit>0&&!fuse)shortStone++;else shortCash++;
                    huntMore();
                    continue;
                }
                if(fuse){
                    spend(previous,deficit*fusion.ratio());
                    bag.merge(stone,deficit,Long::sum);
                    combined+=Math.toIntExact(deficit);
                }
                gold-=r.goldCost()+fee;
                spent+=Math.toIntExact(r.goldCost()+fee);
                spend(stone,r.stoneCost());
                used+=r.stoneCost();tries++;
                if(misses>=r.pityThreshold()||armorRoll.nextDouble()<r.successRate()){
                    misses=0;tiers[j]++;break;
                }
                misses++;
            }
        }
        atExit=4;
        if(misses!=0||Arrays.stream(tiers).anyMatch(t->t!=from+1))throw new AssertionError();
    }
    void missesCheck(int f){
        if(tier!=Math.min(7,f+1)||done!=4||level<goal||(misses!=0&&f!=7))throw new AssertionError();
    }
    public static void main(String[] args)throws Exception{
        var tower=new TowerJourney(Path.of(args[1]));
        var registry=CraftingConfigLoader.loadRecipes(Path.of("src/main/resources/config/recipes.yml"));
        var recipes=List.of("chestplate","leggings","helmet","boots").stream()
                .map(id->registry.findByTemplateId("armor_ashen_"+id).orElseThrow()).toArray(CraftingRecipe[]::new);
        try(var out=new PrintWriter(args[0],java.nio.charset.StandardCharsets.UTF_8);
            var sink=new PrintWriter(Writer.nullWriter())){
            out.println("policy sample floor start end gate waits kills mini attempts spent stones fused finished baseWait stoneWait goldWait".replace(' ','\t'));
            for(int mode=0;mode<3;mode++)for(int i=0;i<100;i++){
                var run=new ArmorJourney(tower,recipes,mode,i);
                for(int f=1;f<=7;f++){
                    int start=run.level;
                    run.travel(sink,f);
                    out.println(String.join("\t",List.of(mode,i,f,start,run.level,run.atGate,run.waits,run.count,run.minis,
                        run.tries,run.spent,run.used,run.combined,run.atExit,run.shortBase,run.shortStone,run.shortCash)
                        .stream().map(Object::toString).toList()));
                }
                if(run.tier!=7||run.misses!=0||Arrays.stream(run.tiers).anyMatch(t->t!=7))throw new AssertionError();
            }
            if(out.checkError())throw new IOException();
        }
    }
}
