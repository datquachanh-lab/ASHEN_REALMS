package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.database.*;
import java.sql.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import java.util.random.RandomGenerator;

/** Tradable inputs. The bound unlock is an immutable character receipt, never an auction asset. */
public final class BossFragments {
    private BossFragments(){}
    public static final int COST=3, KEY_PERCENT=75;
    private static final String BIND="boss_bind_v1", OPEN="hunt_chest_v1";
    private static final MaterialWalletRepository wallet=new MaterialWalletRepository();
    private static final ItemTransactionLedger ledger=new ItemTransactionLedger();
    // Persisted identity. Never renumber a shard when changing arena positions or display order.
    private static final List<List<String>> DEN=List.of(
        List.of("valthera_armored_warbear","valthera_crimson_executioner","valthera_gilded_warhound","valthera_wardstone_colossus"),
        List.of("sylvaris_ancient_shellback","sylvaris_archdruid_queen","sylvaris_heartwood_hydra","sylvaris_verdant_stag_lord"),
        List.of("khazdrumm_clockwork_sovereign","khazdrumm_crystal_wyrm","khazdrumm_forge_scorpion","khazdrumm_furnace_behemoth"),
        List.of("drakgor_bone_leviathan","drakgor_dread_scorpion","drakgor_sabretooth_alpha","drakgor_warlord_chieftain"),
        List.of("noctharis_belfry_leviathan","noctharis_cathedral_reaper","noctharis_dullahan_rider","noctharis_iron_ophanim"),
        List.of("draconis_glacius_leviathan","draconis_ignis_hydra","draconis_obsidian_juggernaut","draconis_tempest_sovereign"),
        List.of("aetherion_astral_sphinx","aetherion_cosmic_orrery","aetherion_fallen_archangel","aetherion_solaris_phoenix"));
    public static int index(int floor,String mob){
        int slot=DEN.get(floor-1).indexOf(mob)+1;
        if(slot==0)throw new IllegalArgumentException("Unmapped mini boss "+mob);
        return slot;
    }
    public static String mob(int floor,int slot){return DEN.get(floor-1).get(slot-1);}
    public static boolean tradable(String id){
        return id!=null && id.matches("(summon|key)_[1-7]_[1-4]|chest_[1-7]");
    }
    public static String shard(int floor,int slot){return "summon_"+floor+"_"+slot;}
    public static String key(int floor,int slot){return "key_"+floor+"_"+slot;}
    public static String chest(int floor){return "chest_"+floor;}

    public static final double NORMAL_SHARD_PERCENT=30.0, ELITE_SHARD_PERCENT=55.0;
    public static final double NORMAL_CHEST_PERCENT=3.0, ELITE_CHEST_PERCENT=10.0;
    static Map<String,Integer> roll(Map<String,Integer> original,int floor,Valthera.Mob mob,double factor,RandomGenerator rng){
        if(mob.tier()==Valthera.Tier.WORLD_GUARDIAN || factor<=0)return original;
        var drops=new TreeMap<>(original);
        if(mob.tier()==Valthera.Tier.MINI_BOSS){
            // Unique part of an already cooldown-limited encounter, independent of level disparity.
            if(rng.nextInt(100)<KEY_PERCENT)drops.put(key(floor,index(floor,mob.id())),1);
        }else{
            boolean elite=mob.tier()==Valthera.Tier.ELITE;
            double scale=Math.min(1,factor);
            if(rng.nextDouble(100)<(elite?ELITE_SHARD_PERCENT:NORMAL_SHARD_PERCENT)*scale)drops.put(shard(floor,1+rng.nextInt(4)),1);
            if(rng.nextDouble(100)<(elite?ELITE_CHEST_PERCENT:NORMAL_CHEST_PERCENT)*scale)drops.put(chest(floor),1);
        }
        return Map.copyOf(drops);
    }

    private static String receipt(UUID id,long gen,int floor,int slot){
        return BIND+"/"+id+"/"+gen+"/"+floor+"/"+slot;
    }
    static boolean unlocked(Connection c,UUID id,long gen,int floor,int slot)throws SQLException{
        String request=receipt(id,gen,floor,slot);
        var row=ledger.findByTxId(c,EternalCouncil.token(request)).orElse(null);
        if(row==null)return false;
        EternalCouncil.require(row,BIND,request);
        if(!id.equals(row.ownerUuid())||row.generation()!=gen||!row.payloadJson().equals("\""+request+"\""))
            throw new SQLException("Invalid challenge binding");
        return true;
    }

    private static void credit(Connection c,UUID id,String item,int count)throws SQLException{
        long expected=Math.addExact(wallet.getBalance(c,id,item),count);
        wallet.credit(c,id,item,count);
        if(wallet.getBalance(c,id,item)!=expected)throw new SQLException("Chest balance mismatch");
    }

    public record View(int floor,Set<Integer> bound,Map<String,Long> stock,String notice){
        public long count(String asset){return stock.getOrDefault(asset,0L);}
    }
    /** -1 inspect, 0 bind Guardian, 1..4 bind a mini, 5 open one sealed chest. */
    public static CompletableFuture<View> request(DatabaseManager db,UUID id,long gen,int floor,int action){
        if(floor<1||floor>7||action< -1||action>5)throw new IllegalArgumentException("Invalid challenge");
        return ValtheraLoot.atomic(db,id,gen,c->{
            var bound=new HashSet<Integer>();
            for(int i=0;i<=4;i++)if(unlocked(c,id,gen,floor,i))bound.add(i);
            String notice="";
            if(action==5){
                if(!wallet.debit(c,id,chest(floor),1))notice="§eChưa có hòm tầng này.";
                else{
                    var rng=java.util.concurrent.ThreadLocalRandom.current();
                    String drop=shard(floor,1+rng.nextInt(4));
                    int count=1+rng.nextInt(2);
                    credit(c,id,drop,count);
                    String extra=String.format(Locale.ROOT,"mat_floor_%02d",floor*2-1+rng.nextInt(2));
                    credit(c,id,extra,1);
                    EternalCouncil.write(c,id,OPEN,OPEN+"/"+id+"/"+gen+"/"+floor+"/"+UUID.randomUUID(),Map.of(drop,count,extra,1));
                    notice="§6Mở hòm · +"+count+" "+drop+" · +1 "+extra;
                }
            }else if(action>=0){
                var cost=new LinkedHashMap<String,Integer>();
                if(action>0)cost.put(shard(floor,action),COST);
                else for(int i=1;i<=4;i++)cost.put(key(floor,i),1);
                if(bound.contains(action))notice="§aĐã ghép trước đó. Không trừ thêm mảnh.";
                else{
                    for(var e:cost.entrySet())if(wallet.getBalance(c,id,e.getKey())<e.getValue()){
                        notice="§eChưa đủ "+e.getKey()+". Chưa trừ mảnh.";break;
                    }
                    if(notice.isEmpty()){
                        for(var e:cost.entrySet())if(!wallet.debit(c,id,e.getKey(),e.getValue()))
                            throw new SQLException("Challenge debit failed");
                        String request=receipt(id,gen,floor,action);
                        EternalCouncil.write(c,id,BIND,request,request);
                        bound.add(action);
                        notice=action==0?"§aĐã ghép chìa Guardian. Kiểm tra /ashen quest trước khi vào sân.":"§aĐã mở quyền săn B"+action+" cho nhân vật.";
                    }
                }
            }
            var stock=new HashMap<String,Long>();
            wallet.getAllBalances(c,id).forEach((asset,n)->{
                if(tradable(asset) || asset.startsWith("mat_floor_"))stock.put(asset,n);
            });
            return new View(floor,Set.copyOf(bound),Map.copyOf(stock),notice);
        },v->{});
    }
}
