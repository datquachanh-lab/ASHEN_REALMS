package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.crafting.*;
import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.gui.BlacksmithGui;
import java.nio.file.*;
import java.util.*;
import java.sql.SQLException;
import static com.ashenrealms.rpg.crafting.TransactionCoordinator.TxStatus.COMMITTED_DELIVERED;

public final class SentinelKit {
    final GenerationIdentityTest f=new GenerationIdentityTest();
    final EquipmentRepository slots=new EquipmentRepository();
    final Path cfg=Path.of("src/main/resources/config");
    final ItemRegistry registry=ItemConfigLoader.loadFromPaths(cfg.resolve("items.yml"),cfg.resolve("runes.yml"));
    final CraftingRecipeRegistry recipes=CraftingConfigLoader.loadRecipes(cfg.resolve("recipes.yml"));
    final EnhancementConfig rules=CraftingConfigLoader.loadEnhancement(cfg.resolve("enhancement.yml"));
    final Map<EquipmentSlot,WeaponCustody> held=new EnumMap<>(EquipmentSlot.class);
    final Map<EquipmentSlot,UUID> txs=new EnumMap<>(EquipmentSlot.class);
    final Set<UUID> delivered=new HashSet<>();
    UUID id;
    CharacterData row;
    EquipmentManager gear;
    WeaponTransactions store;
    DeathDurability durability;
    int epoch;
    SentinelKit()throws Exception{}
    static void check(boolean ok,String msg){if(!ok)throw new AssertionError(msg);}
    public static void main(String[] args)throws Exception{
        var test=new SentinelKit();
        test.id=UUID.fromString(args[1]);
        test.f.dir=Path.of(args[0]);
        try{test.run();}finally{test.f.close();}
    }
    WeaponCustody proof(EquipmentSlot slot,ItemInstance i){
        return new WeaponCustody(id,1,epoch,DeathDurability.Armor.index(slot),i.instanceId(),i.templateId(),i.revision());
    }
    void open()throws Exception{
        f.open();epoch++;
        gear=new EquipmentManager(registry);gear.bindGeneration(f.db::generation);
        store=new WeaponTransactions(gear,slots,f.items,f.ledger,f.players,f.db);
        durability=new DeathDurability(f.db,store,f.items,f.ledger);
        row=f.db.forGeneration(id,1,c->{
            var data=f.players.findByUuid(c,id).orElseThrow();
            var worn=slots.findEquippedByOwner(c,id);
            check(worn.size()==(epoch==1?5:7),"stored slots");
            for(var pair:worn.entrySet()){
                var slot=pair.getKey();
                if(slot.isAccessory())continue;
                var i=f.items.findById(c,pair.getValue()).orElseThrow();
                var p=slot.isWeapon()?new WeaponCustody(id,1,epoch,0,i.instanceId(),i.templateId(),i.revision()):proof(slot,i);
                durability.requireHistory(c,p,i);
                gear.equip(data,slot,i);
            }
            return data;
        }).join();
    }
    void view(String phase,int pieces)throws Exception{
        var method=BlacksmithGui.class.getDeclaredMethod("setPreview",CharacterData.class,EquipmentManager.class);
        method.setAccessible(true);
        var lines=(List<?>)method.invoke(null,row,gear);
        check(lines.size()==4&&lines.getFirst().toString().endsWith(pieces+"/6"),"set count");
        for(int n=2;n<=6;n+=2)check(lines.get(n/2).toString().startsWith(n+" món "+(pieces>=n?"đang dùng":"chưa đủ")),"preview");
        var stats=new TreeMap<String,Double>();
        for(var m:new EquipmentStatProvider(gear).getStatModifiers(row))stats.merge(m.statType().name(),m.value(),Double::sum);
        System.out.println("sentinel-view "+phase+" "+pieces+" "+stats.toString().replace(" ",""));
    }
    void craft(EquipmentSlot slot)throws Exception{
        String key="acc_ashen_"+slot.name().toLowerCase(Locale.ROOT);
        var recipe=recipes.findByTemplateId(key).orElseThrow();
        UUID tx=UUID.randomUUID();
        var result=new DualMaterialCraftingEngine(f.coordinator(),registry,recipes).craft(tx,id,recipe.id(),Tier.T1,
                (owner,r)->id.equals(owner)&&r.txId().equals(tx)&&delivered.add(tx)).join();
        check(result.status()==COMMITTED_DELIVERED&&delivered.contains(tx),"delivery");
        var item=f.db.forGeneration(id,1,c->{
            var i=f.items.findByOwner(c,id).stream().filter(it->key.equals(it.templateId())).findFirst().orElseThrow();
            var p=proof(slot,i);
            check(p.slot()==(slot==EquipmentSlot.RING?34:35),"index");
            var wrong=proof(slot==EquipmentSlot.RING?EquipmentSlot.AMULET:EquipmentSlot.RING,i);
            try{store.registerWorn(c,row,slot,wrong,()->wrong);throw new AssertionError("wrong index");}
            catch(SQLException expected){check(slots.findEquippedSlot(c,id,slot).isEmpty(),"wrong registration");}
            return store.registerWorn(c,row,slot,p,()->p);
        }).join();
        gear.equip(row,slot,item);
        held.put(slot,proof(slot,item));
    }
    void upgrade(EquipmentSlot slot){
        var p=held.get(slot);
        var tx=UUID.randomUUID();
        var change=new WeaponCustody.Change(tx,"TIER_UPGRADE",p.id()+"/0",p);
        f.db.forGeneration(id,1,c->durability.captureArmor(c,slot,change,p,epoch,1)).join();
        var result=new TierUpgradeEngine(f.coordinator(),registry,rules,Math::random).upgrade(tx,id,p.id(),0).join();
        check(result.status()==COMMITTED_DELIVERED&&result.updatedItem().revision()==1,"revision");
        txs.put(slot,tx);
        gear.unequip(id,slot);
    }
    void restore(EquipmentSlot slot){
        var p=held.get(slot);
        var live=new WeaponCustody(id,1,epoch,p.slot(),p.id(),p.template(),p.revision());
        var plan=f.db.forGeneration(id,1,c->{
            for(int copies:new int[]{0,2}){
                try{durability.wornJoinPlan(c,slot,live,epoch,copies);throw new AssertionError("copies");}
                catch(SQLException expected){}
            }
            var next=durability.wornJoinPlan(c,slot,live,epoch,1);
            check(next.advance()==(epoch==2),"unexpected CAS plan");
            if(next.advance()){
                check(txs.get(slot).equals(next.upgrade().tx())&&next.after().revision()==1,"proof");
                durability.recheckWornJoin(c,slot,next.after(),epoch,1,next);
            }
            return next;
        }).join();
        held.put(slot,plan.after());gear.equip(row,slot,plan.target());
        System.out.println("sentinel-plan "+epoch+" "+slot+" "+plan.advance()+" "+plan.target().tier()+" "+txs.get(slot));
    }
    void run()throws Exception{
        open();view("base",4);
        craft(EquipmentSlot.RING);view("ring",5);
        craft(EquipmentSlot.AMULET);view("set",6);
        check(delivered.size()==2,"count");
        gear.unequip(id,EquipmentSlot.RING);view("remove",5);
        restore(EquipmentSlot.RING);view("returned",6);
        upgrade(EquipmentSlot.RING);upgrade(EquipmentSlot.AMULET);view("pending",4);
        for(int pass=2;pass<=3;pass++){
            f.close();open();view("pre"+pass,4);
            restore(EquipmentSlot.AMULET);view("half"+pass,5);
            restore(EquipmentSlot.RING);view("full"+pass,6);
        }
        System.out.println("sentinel-ok "+id);
    }
}
