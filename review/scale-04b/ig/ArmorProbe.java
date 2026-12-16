import com.ashenrealms.rpg.database.*;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.resources.*;
import com.ashenrealms.rpg.stats.*;
import org.bukkit.configuration.file.YamlConfiguration;
import java.nio.file.*;
import java.util.*;
import java.util.logging.Logger;
import static com.ashenrealms.rpg.items.EquipmentSlot.HELMET;
import static com.ashenrealms.rpg.resources.ResourceType.HP;

/** Offline only. Worn custody is synthetic. No Bukkit player, PDC edit or live server. */
public final class ArmorProbe {
    static void require(boolean ok) { if (!ok) throw new AssertionError(); }
    static YamlConfiguration config(String name) throws Exception {
        var y = new YamlConfiguration();
        y.load(Path.of("config",name+".yml").toFile());
        return y;
    }
    public static void main(String[] args) throws Exception {
        var log=Logger.getAnonymousLogger();
        var registry=ItemConfigLoader.loadFromPaths(Path.of("config/items.yml"),Path.of("config/runes.yml"));
        var cfg=StatConfig.fromConfig(config("stats"),log);
        var race=RaceModifierRegistry.fromConfig(config("races"),log);
        var classes=ClassModifierRegistry.fromConfig(config("classes"),log);
        var owner=UUID.fromString(args[0]);
        var id=UUID.fromString(args[1]);
        String template=args[2];
        int revision=Integer.parseInt(args[3]);
        long life=Long.parseLong(args[4]);
        var file=Path.of("fixture.db");
        require(Files.isRegularFile(file) && !Files.isSymbolicLink(file));
        for(long session=1;session<=2;session++) {
            final long epoch=session;
            var db=new DatabaseManager(file.toFile(),DatabaseManager.identityMigrations(),log);
            try {
                db.initialize();
                require(db.getAppliedSchemaVersion()==4 && db.generation(owner)==life);
                var gear=new EquipmentManager(registry);
                gear.bindGeneration(db::generation);
                var stats=new StatManager(cfg,race,classes);
                stats.registerProvider(new EquipmentStatProvider(gear));
                var rm=new ResourceManager(cfg.getResourceMaxChangePolicy(),db,new ResourceRepository(),log);
                var slots=new EquipmentRepository();
                var ledger=new ItemTransactionLedger();
                var items=new ItemInstanceRepository();
                var players=new CharacterRepository();
                var ops=new WeaponTransactions(gear,slots,items,ledger,players,db);
                var death=new DeathDurability(db,ops,items,ledger);
                var proof=new WeaponCustody(owner,life,epoch,DeathDurability.Armor.index(HELMET),id,template,revision);
                var token=rm.beginCustody(owner,life,epoch);
                var raw=db.forGeneration(owner,life,c->rm.readCustody(c,token)).join();
                var row=db.forGeneration(owner,life,c->players.findByUuid(c,owner).orElseThrow()).join();
                var base=stats.recalculate(row,epoch);
                if(epoch==1) require(rm.completeCustody(raw,epoch,base));
                var item=db.forGeneration(owner,life,c->{
                    if(epoch==1) {
                        require(slots.findEquippedSlot(c,owner,HELMET).isEmpty());
                        return ops.registerWorn(c,row,HELMET,proof,()->proof);
                    }
                    var plan=death.wornJoinPlan(c,HELMET,proof,epoch,1);
                    require(!plan.advance() && plan.target().instanceId().equals(id));
                    return plan.target();
                }).join();
                for(int i=0;i<2;i++) {
                    if(i==1) require(db.forGeneration(owner,life,c->ops.registerWorn(c,row,HELMET,proof,()->proof)).join().equals(item));
                    gear.equip(row,HELMET,item);
                    var next=stats.recalculate(row,epoch);
                    if(epoch==2 && i==0) require(rm.completeCustody(raw,epoch,next));
                    else require(rm.syncEquipmentMax(owner,life,next,"probe"));
                    require(gear.getLoadout(owner).slots().equals(Map.of(HELMET,item)));
                    var mods=next.getModifiersBySource(StatModifierSource.EQUIPMENT);
                    require(mods.size()==2 && mods.stream().anyMatch(m->m.statType()==StatType.DEF && m.value()==5)
                            && mods.stream().anyMatch(m->m.statType()==StatType.VIT && m.value()==3));
                    require(next.getMaxResource(HP)>base.getMaxResource(HP));
                    print(epoch,i==0?"worn":"repeat",next,rm);
                    require(rm.getCurrent(owner,HP)==raw.stored().currentHp());
                }
                gear.unequip(owner,HELMET);
                var off=stats.recalculate(row,epoch);
                require(off.getFinalStats().equals(base.getFinalStats()) && off.getMaxResources().equals(base.getMaxResources()));
                require(rm.syncEquipmentMax(owner,life,off,"probe"));
                print(epoch,"off",off,rm);
                require(rm.getCurrent(owner,HP)==raw.stored().currentHp());
            } finally { db.shutdown(); }
        }
    }
    static void print(long epoch,String stage,CharacterStats s,ResourceManager rm){
        var id=s.getOwnerUuid();
        require(rm.getMax(id,HP)==s.getMaxResource(HP));
        System.out.println(epoch+" "+stage+" "+s.getFinal(StatType.VIT)+" "+s.getFinal(StatType.DEF)+" "+rm.getCurrent(id,HP)+" "+rm.getMax(id,HP));
    }
}