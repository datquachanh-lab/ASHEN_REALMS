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
public final class BagProbe {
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
        for(long session=1;session<=3;session++) {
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
                var token=rm.beginCustody(owner,life,epoch);
                var raw=db.forGeneration(owner,life,c->rm.readCustody(c,token)).join();
                var row=db.forGeneration(owner,life,c->players.findByUuid(c,owner).orElseThrow()).join();
                var loaded=db.forGeneration(owner,life,c->gear.loadFromDatabase(c,slots,items,owner)).join();
                var item=loaded.get(HELMET).orElseThrow();
                require(item.instanceId().equals(id) && item.revision()==revision);
                int worn=DeathDurability.Armor.index(HELMET);
                int index=epoch==2?worn:7;
                var proof=new WeaponCustody(owner,life,epoch,index,id,template,revision);
                var plan=db.forGeneration(owner,life,c->{
                    if(index!=worn) {
                        try {
                            death.wornJoinPlan(c,HELMET,proof,epoch,1);
                            throw new AssertionError("Hotbar admitted as worn");
                        } catch(java.sql.SQLException expected) {
                            require(expected.getMessage().contains("Unverified worn armor admission"));
                        }
                        return death.armorPlan(c,HELMET,proof);
                    }
                    return death.wornJoinPlan(c,HELMET,proof,epoch,1);
                }).join();
                require(!plan.advance() && plan.after().equals(proof) && plan.target().equals(item));
                gear.validateEquip(row,HELMET,item);
                // Replay the physical slot decision, not a Paper listener invocation.
                if(index!=worn) gear.unequip(owner,HELMET);
                var result=gear.previewWithLoadout(row,gear.getLoadout(owner),stats);
                require(rm.completeCustody(raw,epoch,result));
                require(gear.forAttack(owner,epoch).get(HELMET).isPresent()==(index==worn));
                require(result.getFinal(StatType.VIT)==(index==worn?13:10));
                require(result.getFinal(StatType.DEF)==(index==worn?15:10));
                require(rm.getMax(owner,HP)==(index==worn?266:237.5));
                require(rm.getCurrent(owner,HP)==237.5);
                print(epoch,index==worn?"worn":"bag",result,rm);
            } finally { db.shutdown(); }
        }
    }
    static void print(long epoch,String stage,CharacterStats s,ResourceManager rm){
        var id=s.getOwnerUuid();
        require(rm.getMax(id,HP)==s.getMaxResource(HP));
        System.out.println(epoch+" "+stage+" "+s.getFinal(StatType.VIT)+" "+s.getFinal(StatType.DEF)+" "+rm.getCurrent(id,HP)+" "+rm.getMax(id,HP));
    }
}