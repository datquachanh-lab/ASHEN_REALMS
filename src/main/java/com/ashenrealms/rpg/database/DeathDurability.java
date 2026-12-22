package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.character.CharacterManager;
import com.google.gson.Gson;
import com.ashenrealms.rpg.crafting.DualMaterialCraftingEngine;
import com.ashenrealms.rpg.database.ItemTransactionLedger.TxRecord;
import com.ashenrealms.rpg.database.ItemTransactionLedger.TxState;
import com.ashenrealms.rpg.crafting.TransactionCoordinator;
import java.nio.charset.StandardCharsets;
import java.sql.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;

/** V4 only. No Paper objects and no delivery/reservation callback. */
public final class DeathDurability {
    public static final String ACTION = "DEATH_DURABILITY_V1";
    private static final Gson JSON = new Gson();
    private static final String PREFIX = ACTION + "/";
    private final DatabaseManager db;
    private final WeaponTransactions weapons;
    private final ItemInstanceRepository items;
    private final ItemTransactionLedger ledger;
    private final DurabilityDeathLedger sequence = new DurabilityDeathLedger();

    public DeathDurability(DatabaseManager db, WeaponTransactions weapons,
                           ItemInstanceRepository items, ItemTransactionLedger ledger) {
        this.db = db;
        this.weapons = weapons;
        this.items = items;
        this.ledger = ledger;
    }

    public enum State { EFFECTIVE, BROKEN, NO_WEAPON, UNPROVEN, MUTATION_PENDING }
    /** Only a pre-death admission, never authority to activate the weapon in a later session. */
    public record InterruptedUpgrade(WeaponCustody.Change change, ItemInstance original) {
        public InterruptedUpgrade {
            if (change.tx() == null || !"TIER_UPGRADE".equals(change.action()) || !change.validRequest()
                    || !change.before().matches(original,change.before().epoch(),1)
                    || original.revision() == Integer.MAX_VALUE || original.tier().isMax() || original.isBroken())
                throw new IllegalArgumentException("Invalid interrupted upgrade");
        }
    }

    public record Armor(EquipmentSlot slot, WeaponCustody proof, int durability) {
        public Armor {
            if (!slot.isWearable() || proof.id()==null || proof.template()==null || proof.template().isBlank()
                    || proof.slot()!=index(slot) || proof.revision()<0 || durability<0)
                throw new IllegalArgumentException("Invalid armor evidence");
        }
        public static int index(EquipmentSlot slot) {
            return switch (slot) {
                case HELMET -> 39;
                case CHESTPLATE -> 38;
                case LEGGINGS -> 37;
                case BOOTS -> 36;
                // Last two cells of the bottom storage row above the hotbar.
                // Never reserve them or move a stack here to grant a bonus.
                case RING -> 34;
                case AMULET -> 35;
                default -> throw new IllegalArgumentException("Not wearable");
            };
        }
    }

    public record Snapshot(UUID owner, long generation, long epoch, UUID token, UUID world,
                           String cause, boolean routed, boolean keepInventory, State state,
                           WeaponCustody weapon, int durability, InterruptedUpgrade upgrade, List<Armor> armor) {
        public Snapshot(UUID owner, long generation, long epoch, UUID token, UUID world,
                        String cause, boolean routed, boolean keepInventory, State state,
                        WeaponCustody weapon, int durability, InterruptedUpgrade upgrade) {
            this(owner,generation,epoch,token,world,cause,routed,keepInventory,state,weapon,durability,upgrade,null);
        }

        public Snapshot withArmor(List<Armor> pieces) {
            return new Snapshot(owner,generation,epoch,token,world,cause,routed,keepInventory,state,
                    weapon,durability,upgrade,pieces);
        }
        public List<Armor> pieces() { return armor == null ? List.of() : armor; }

        public Snapshot(UUID owner, long generation, long epoch, UUID token, UUID world,
                        String cause, boolean routed, boolean keepInventory, State state,
                        WeaponCustody weapon, int durability) {
            this(owner,generation,epoch,token,world,cause,routed,keepInventory,state,weapon,durability,null);
        }

        public Snapshot captureUpgrade(WeaponCustody.Change change, ItemInstance original) {
            if (state != State.MUTATION_PENDING || change == null || !"TIER_UPGRADE".equals(change.action())
                    || !change.before().matches(original,epoch,1) || !owner.equals(original.ownerUuid())
                    || generation != original.generation() || original.isBroken() || original.tier().isMax()
                    || original.revision() == Integer.MAX_VALUE || !change.validRequest()) return this;
            return new Snapshot(owner,generation,epoch,token,world,cause,routed,keepInventory,state,
                    null,-1,new InterruptedUpgrade(change,original),armor);
        }

        public Snapshot {
            Objects.requireNonNull(owner);
            // Null keeps the canonical Gson bytes of historical v1/v2 receipts unchanged.
            if (armor != null) {
                armor = armor.isEmpty() ? null : List.copyOf(armor);
                var ids = new HashSet<UUID>();
                if (weapon != null) ids.add(weapon.id());
                if (upgrade != null) ids.add(upgrade.original.instanceId());
                int last = -1;
                if (armor != null) for (Armor a : armor) {
                    var p = a.proof();
                    if (a.slot().ordinal() <= last || !ids.add(p.id()) || !owner.equals(p.owner())
                            || generation != p.life() || epoch != p.epoch())
                        throw new IllegalArgumentException("Duplicate, unordered or foreign armor");
                    last = a.slot().ordinal();
                }
            }
            Objects.requireNonNull(token);
            Objects.requireNonNull(world);
            Objects.requireNonNull(state);
            if (generation <= 0 || epoch <= 0 || cause == null || cause.isBlank())
                throw new IllegalArgumentException("Incomplete death claim");
            if (upgrade != null && (state != State.MUTATION_PENDING ||
                    !owner.equals(upgrade.original.ownerUuid()) || generation != upgrade.original.generation()
                    || epoch != upgrade.change.before().epoch()))
                throw new IllegalArgumentException("Upgrade outside death session");
            boolean target = state == State.EFFECTIVE || state == State.BROKEN;
            if (target != (weapon != null) || (!target && durability != -1))
                throw new IllegalArgumentException("Invalid death target");
            if (target && (!owner.equals(weapon.owner()) || generation != weapon.life() ||
                    epoch != weapon.epoch() || weapon.id() == null || weapon.template() == null ||
                    weapon.template().isBlank() || weapon.revision() < 0 || !WeaponCustody.weaponSlot(weapon.slot()) ||
                    durability < 0 || (durability == 0) != (state == State.BROKEN)))
                throw new IllegalArgumentException("Invalid custody evidence");
        }

        String key() { return PREFIX + owner + "/" + generation + "/" + token; }
    }

    /** Weapon first if present, then armor in EquipmentSlot order. */
    record Link(UUID instance, UUID tx, String hash) {}
    record Summary(int version, String action, String request, long deathId, String slot,
                   Snapshot snapshot, String snapshotHash, String result, List<Link> children, String upgradeHash,
                   ArmorLink armorLink) {}
    private record ArmorLink(WeaponCustody.Change change, String hash, int durability) {
        Armor resolved(Armor piece) {
            if (!piece.proof.equals(change.before())) return piece;
            return new Armor(piece.slot,at(piece.proof,Math.incrementExact(piece.proof.revision())),durability);
        }
    }
    record Detail(int version, String action, String request, long deathId, UUID owner, long generation,
                  String slot, UUID instanceId, String template, int previousDurability, int durability,
                  int previousRevision, int revision, String cause, String result, String snapshotHash) {}
    public record Receipt(long deathId, Snapshot snapshot, int revision, int durability) {}
    public record UpgradeProof(UUID tx, String hash) {}
    public record Proof(UUID tx, String action, String requestKey, String hash) {}
    private static final class History {
        UUID claim;
        boolean droppedWeapon;
        List<Proof> proof;
        final Map<Integer,ArmorLink> armorLinks = new HashMap<>();
        final Map<Integer,ItemInstance> originals = new HashMap<>();
        final Set<UUID> unbound = new HashSet<>();
        final Map<Integer,UpgradeProof> linked = new HashMap<>();
        final NavigableMap<Integer,Detail> damage = new TreeMap<>();
    }

    public record Plan(WeaponCustody before, WeaponCustody after, ItemInstance target, UUID claim,
                       UpgradeProof upgrade, List<Proof> proof) {
        public Plan(WeaponCustody before, WeaponCustody after, ItemInstance target, UUID claim) {
            this(before,after,target,claim,null,List.of());
        }
        public boolean advance() { return !before.equals(after); }
    }

    private static UUID tx(String key) {
        return UUID.nameUUIDFromBytes(key.getBytes(StandardCharsets.UTF_8));
    }

    private static String hash(String json) { return ItemTransactionLedger.sha256Hex(json); }

    private static void check(boolean ok, String why) throws SQLException {
        if (!ok) throw new SQLException(why);
    }

    private record Bundle(Summary summary, Detail detail, List<Detail> armor) {
        Receipt receipt() {
            return new Receipt(summary.deathId, summary.snapshot, detail == null ? -1 : detail.revision,
                    detail == null ? -1 : detail.durability);
        }
    }

    private static Bundle build(Snapshot s, long id, String upgradeHash, ArmorLink link) {
        String checksum = hash(JSON.toJson(s));
        String result = s.state == State.EFFECTIVE ? "DAMAGED" : s.state.name();
        var w = s.weapon;
        Detail child = null;
        List<Link> links = List.of();
        if (w != null) {
            String key = s.key() + "/" + w.id();
            int next = s.durability > 0 ? Math.incrementExact(w.revision()) : w.revision();
            child = new Detail(1, ACTION, key, id, s.owner, s.generation, "WEAPON", w.id(), w.template(),
                    s.durability, Math.max(0, s.durability - 10), w.revision(), next, s.cause, result, checksum);
            links = List.of(new Link(w.id(), tx(key), hash(JSON.toJson(child))));
        }
        var armor = new ArrayList<Detail>();
        var children = new ArrayList<>(links);
        for (Armor a : s.pieces()) {
            if (link!=null) a=link.resolved(a);
            var p = a.proof();
            String key = s.key() + "/" + p.id();
            int next = a.durability == 0 ? p.revision() : Math.incrementExact(p.revision());
            var edge = new Detail(3,ACTION,key,id,s.owner,s.generation,a.slot.name(),p.id(),p.template(),
                    a.durability,Math.max(0,a.durability-10),p.revision(),next,s.cause,
                    a.durability == 0 ? "BROKEN" : "DAMAGED",checksum);
            armor.add(edge);
            children.add(new Link(p.id(),tx(key),hash(JSON.toJson(edge))));
        }
        int version = link!=null ? 4 : !armor.isEmpty() ? 3 : s.upgrade == null ? 1 : 2;
        return new Bundle(new Summary(version,ACTION,s.key(),id,"WEAPON",
                s,checksum,result,List.copyOf(children),upgradeHash,link),child,List.copyOf(armor));
    }

    private void verifyRow(ItemTransactionLedger.TxRecord r, Snapshot s, String key, Object value)
            throws SQLException {
        check(r != null && r.txId().equals(tx(key)) && r.ownerUuid().equals(s.owner) &&
              r.generation() == s.generation && ACTION.equals(r.action()) && key.equals(r.requestKey()) &&
              r.attempt() == null && r.state() == ItemTransactionLedger.TxState.DELIVERED &&
              r.intact() && JSON.toJson(value).equals(r.payloadJson()), "Invalid death receipt");
    }

    private Bundle read(Connection c, ItemTransactionLedger.TxRecord row) throws SQLException {
        Summary parsed = JSON.fromJson(row.payloadJson(), Summary.class);
        check(parsed != null && parsed.deathId > 0 && parsed.snapshot != null, "Incomplete summary");
        Snapshot s = parsed.snapshot;
        check(parsed.upgradeHash == null || s.upgrade != null, "Unbound upgrade hash");
        if (parsed.armorLink!=null) {
            var link=parsed.armorLink;
            var change=link.change;
            var piece=s.pieces().stream().filter(a -> a.proof.equals(change.before())).findFirst()
                    .orElseThrow(()->new SQLException("Unbound armor operation"));
            var writer=ledger.findByTxId(c,change.tx()).orElseThrow(()->new SQLException("Missing armor writer"));
            check(change.validRequest() && change.request().equals(writer.requestKey()) && change.action().equals(writer.action())
                    && writer.ownerUuid().equals(s.owner) && writer.generation()==s.generation && writer.intact()
                    && link.hash.equals(writer.payloadHash()) && writer.state()==TxState.DELIVERED && writer.attempt()==null
                    && link.durability>0 && link.durability==("EQUIP_REPAIR".equals(change.action())
                        ? Math.addExact(piece.durability,canonical(writer,Repair.class).restored()) : piece.durability),
                    "Invalid armor writer at death");
        }
        Bundle b = build(s, parsed.deathId, parsed.upgradeHash,parsed.armorLink);
        verifyRow(row, s, s.key(), b.summary);
        if (b.detail != null) {
            var child = ledger.findByTxId(c, tx(b.detail.request)).orElse(null);
            verifyRow(child, s, b.detail.request, b.detail);
        }
        for (Detail a : b.armor)
            verifyRow(ledger.findByTxId(c,tx(a.request)).orElse(null),s,a.request,a);
        return b;
    }

    private void insert(Connection c, Snapshot s, String key, Object value) throws SQLException {
        UUID id = tx(key);
        // Both transitions are private to this transaction. DELIVERED means DB-only completion.
        check(ledger.recordPendingDelivery(c, id, s.owner, ACTION, JSON.toJson(value), key)
                && ledger.markDelivered(c, id), "Death receipt collision");
        verifyRow(ledger.findByTxId(c, id).orElse(null), s, key, value);
    }

    private void scope(Connection c, UUID owner, long life) throws SQLException {
        check(GenerationFence.enabled(c) && life > 0 && GenerationFence.expected(owner) == life &&
                GenerationFence.state(c, owner) == life && !db.requiresReconciliation(), "Inactive owner");
    }

    public CompletableFuture<Receipt> submit(Snapshot s) {
        return db.forGeneration(s.owner, s.generation, c -> apply(c, s));
    }

    private static final String XP = "DEATH_XP_V1";
    private record Penalty(UUID token, long epoch, long death, boolean exempt, long before, long after) {}

    private void penalty(Connection c, Snapshot s, long death, boolean exempt, CharacterManager characters,
                         boolean create) throws SQLException {
        String key = XP + "/" + s.owner + "/" + s.generation + "/" + s.token;
        UUID id = tx(key);
        if (create) {
            var before = characters.stageDeathXp(c,s.owner,s.generation,exempt);
            var after = characters.deathXpBalance(c,s.owner,s.generation);
            var value = new Penalty(s.token,s.epoch,death,exempt,before.getXp(),after);
            check(ledger.recordPendingDelivery(c,id,s.owner,XP,JSON.toJson(value),key)
                    && ledger.markDelivered(c,id),"Conflicting XP receipt");
        }
        var row = ledger.findByTxId(c,id).orElseThrow(() -> new SQLException("Missing XP receipt"));
        check(row.intact() && row.ownerUuid().equals(s.owner) && row.generation()==s.generation
                && row.state()==TxState.DELIVERED && row.attempt()==null
                && XP.equals(row.action()) && key.equals(row.requestKey()),"Invalid XP receipt");
        Penalty value = JSON.fromJson(row.payloadJson(),Penalty.class);
        check(value != null && s.token.equals(value.token) && s.epoch==value.epoch && death==value.death
                && exempt==value.exempt && value.before>=0
                && value.after==value.before-(exempt?0:value.before/10)
                && JSON.toJson(value).equals(row.payloadJson()),"Mismatched XP receipt");
    }

    public CompletableFuture<Receipt> submitConfirmed(Snapshot s, boolean exempt, CharacterManager characters) {
        return submitConfirmed(s,exempt,characters,null);
    }

    public CompletableFuture<Receipt> submitConfirmed(Snapshot s, boolean exempt, CharacterManager characters,
                                                       ArmorTicket ticket) {
        Objects.requireNonNull(characters);
        return db.forGeneration(s.owner,s.generation,c -> {
            var receipt = apply(c,s,characters,exempt,ticket);
            try {
                penalty(c,s,receipt.deathId(),exempt,characters,false);
                characters.publishDeathXp(c,s.owner,s.generation,s.epoch);
            } catch (SQLException | RuntimeException failure) {
                db.freezeForReconciliation();
                throw failure;
            }
            return receipt;
        });
    }

    private ItemInstance validate(Connection c, WeaponCustody w, int durability) throws SQLException {
        check(w.id().equals(weapons.saved(c, w.owner())), "Weapon changed");
        ItemInstance item = weapons.owned(c, w);
        check(item.durability().current() == durability, "Durability changed");
        return item;
    }

    private ItemInstance armorRow(Connection c, EquipmentSlot slot, WeaponCustody proof) throws SQLException {
        check(slot.isWearable() && (proof.slot()==Armor.index(slot) || proof.slot()>=7 && proof.slot()<36)
                && weapons.registry().requireTemplate(proof.template()).slot()==slot
                && new EquipmentRepository().findEquippedSlot(c,proof.owner(),slot).filter(proof.id()::equals).isPresent(),
                "Armor slot changed");
        return weapons.ownedEquipment(c,proof);
    }

    /** Only advance across a proven death edge. No adoption of an unrelated mutation. */
    /** Capture only while the exact worn stack and the saved loadout agree. */
    public static final class ArmorTicket {
        private final EquipmentSlot slot;
        private final WeaponCustody.Change change;
        private final List<Proof> history;
        private final int durability;

        private ArmorTicket(EquipmentSlot slot, WeaponCustody.Change change, Plan initial) {
            this.slot=slot;
            this.change=change;
            this.history=List.copyOf(initial.proof());
            this.durability=initial.target().durability().current();
        }
    }

    public ArmorTicket captureArmor(Connection c, EquipmentSlot slot, WeaponCustody.Change change,
                                    WeaponCustody live, long epoch, int copies) throws SQLException {
        check(slot!=null && slot.isWearable() && live!=null && live.slot()==Armor.index(slot)
                && change!=null && live.equals(change.before()) && change.tx()!=null
                && change.action()!=null && change.validRequest() && live.revision()>=0
                && live.revision()<Integer.MAX_VALUE && copies==1 && live.epoch()==epoch,
                "Invalid worn armor request");
        var initial=armorPlan(c,slot,live);
        check(!initial.advance() && live.matchesEquipment(initial.target(),epoch,copies)
                && ledger.findByTxId(c,change.tx()).isEmpty(), "Unverified armor baseline");
        return new ArmorTicket(slot,change,initial);
    }

    /** Receipt evidence only. A caller must re-read custody on the main thread before CAS. */
    public Plan verifyArmorMutation(Connection c, ArmorTicket ticket, TransactionCoordinator.TxOutcome result,
                                    WeaponCustody live, long epoch, int copies) throws SQLException {
        check(ticket!=null && ticket.change.before().equals(live), "Changed armor before CAS");
        return committedArmor(c,ticket,result,epoch,copies);
    }

    public void recheckArmorMutation(Connection c, ArmorTicket ticket, TransactionCoordinator.TxOutcome result,
                                     Plan verified, WeaponCustody live, long epoch, int copies) throws SQLException {
        check(ticket!=null && verified!=null && verified.after().equals(live)
                && verified.equals(committedArmor(c,ticket,result,epoch,copies)), "Changed armor after CAS");
    }

    private Plan committedArmor(Connection c, ArmorTicket ticket, TransactionCoordinator.TxOutcome result,
                                long epoch, int copies) throws SQLException {
        var change=ticket.change;
        var before=change.before();
        var after=at(before,before.revision()+1);
        check(result!=null && result.status()==TransactionCoordinator.TxStatus.COMMITTED_DELIVERED
                && change.tx().equals(result.txId()) && after.matchesEquipment(result.updatedItem(),epoch,copies),
                "Unconfirmed armor commit");
        var current=armorPlan(c,ticket.slot,after);
        check(!current.advance() && current.target().equals(result.updatedItem()), "Unexpected armor state");
        var row=ledger.findByTxId(c,change.tx()).orElseThrow(()->new SQLException("Missing armor receipt"));
        var edge=new Proof(change.tx(),change.action(),change.request(),row.payloadHash());
        var prior=new ArrayList<>(current.proof());
        check(row.payloadJson().equals(result.payloadJson()) && prior.remove(edge) && prior.equals(ticket.history),
                "Armor history changed");
        return new Plan(before,after,current.target(),current.claim(),null,List.copyOf(current.proof()));
    }

    public Plan armorPlan(Connection c, EquipmentSlot slot, WeaponCustody live) throws SQLException {
        return armorPlan(c,slot,live,false);
    }

    /** Only admission of an already worn piece may bridge a standalone committed upgrade. */
    public Plan wornJoinPlan(Connection c,EquipmentSlot slot,WeaponCustody live,long epoch,int copies) throws SQLException {
        check(slot!=null && slot.isWearable() && live!=null && live.slot()==Armor.index(slot)
                && copies==1 && epoch>0 && epoch==live.epoch() && live.revision()>=0,
                "Unverified worn armor admission");
        return armorPlan(c,slot,live,true);
    }

    public void recheckWornJoin(Connection c, EquipmentSlot slot, WeaponCustody current, long epoch,
                                int copies, Plan prior) throws SQLException {
        check(prior!=null && prior.after().equals(current) && copies==1 && current.epoch()==epoch
                && prior.equals(wornJoinPlan(c,slot,prior.before(),epoch,copies)),
                "Worn armor proof changed after CAS");
    }

    private Plan armorPlan(Connection c, EquipmentSlot slot, WeaponCustody live, boolean admission) throws SQLException {
        scope(c,live.owner(),live.life());
        var item = items.findById(c,live.id()).orElseThrow();
        var after = at(live,item.revision());
        check(item.equals(armorRow(c,slot,after)), "Armor mismatch");
        var history = verifiedHistory(c,live,item);
        if (!after.equals(live)) {
            Detail edge = history.damage.get(item.revision());
            if (admission && edge==null && history.claim==null
                    && (long)live.revision()+1==item.revision()) {
                var proof=standalone(c,live,item,history,slot);
                return new Plan(live,after,item,null,proof,history.proof);
            }
            var link=history.armorLinks.get(item.revision());
            boolean linked=link!=null && live.revision()==link.change.before().revision()
                    && live.id().equals(link.change.before().id()) && live.template().equals(link.change.before().template());
            check(edge != null && history.claim != null && edge.slot.equals(slot.name())
                    && edge.previousRevision==(long)live.revision()+(linked?1:0)
                    && edge.revision()==(long)edge.previousRevision()+1,
                    "Unproven armor revision");
        }
        return new Plan(live,after,item,history.claim,null,history.proof);
    }

    private Receipt confirmed(Connection c, Snapshot s) throws SQLException {
        scope(c, s.owner, s.generation);
        var row = ledger.findByTxId(c, tx(s.key())).orElseThrow(() -> new SQLException("No confirmed claim"));
        var b = read(c, row);
        check(s.equals(b.summary.snapshot), "Conflicting claim");
        if (s.weapon != null) validate(c, at(s.weapon, b.detail.revision), b.detail.durability);
        for (Armor a : s.pieces()) {
            if (b.summary.armorLink!=null) a=b.summary.armorLink.resolved(a);
            var item = armorRow(c,a.slot,at(a.proof,a.durability==0 ? a.proof.revision() : Math.incrementExact(a.proof.revision())));
            check(item.durability().current()==Math.max(0,a.durability-10),"Armor post-state mismatch");
        }
        return b.receipt();
    }

    Receipt apply(Connection c, Snapshot s) throws SQLException {
        return apply(c,s,null,false,null);
    }

    private ArmorLink resolveArmor(Connection c, Snapshot s, ArmorTicket ticket) throws SQLException {
        if (ticket==null) return null;
        var change=ticket.change;
        var before=change.before();
        check(s.pieces().contains(new Armor(ticket.slot,before,ticket.durability)), "Missing pending armor at claim");
        var row=ledger.findByTxId(c,change.tx()).orElse(null);
        if (row==null || row.state()==TxState.ROLLED_BACK) {
            var original=armorPlan(c,ticket.slot,before);
            check(!original.advance() && original.proof().equals(ticket.history),"Unconfirmed armor rollback");
            return null;
        }
        var item=items.findById(c,before.id()).orElseThrow();
        check(!item.isBroken() && before.revision()<Integer.MAX_VALUE-1, "Cannot debit pending armor");
        var post=at(before,before.revision()+1);
        var plan=armorPlan(c,ticket.slot,post);
        check(!plan.advance() && post.epoch()==s.epoch && post.revision()==item.revision() && plan.target().equals(item),
                "Wrong armor before death");
        var prior=new ArrayList<>(plan.proof());
        check(prior.remove(new Proof(change.tx(),change.action(),change.request(),row.payloadHash()))
                && prior.equals(ticket.history),"Unproven armor operation at death");
        return new ArmorLink(change,row.payloadHash(),item.durability().current());
    }

    Receipt apply(Connection c, Snapshot s, CharacterManager characters, boolean exempt, ArmorTicket ticket) throws SQLException {
        scope(c, s.owner, s.generation);
        check(c.getAutoCommit(), "Nested death transaction");
        var old = ledger.findByTxId(c, tx(s.key()));
        if (old.isPresent()) {
            var b = read(c, old.get());
            check(b.summary.snapshot.equals(s), "Claim token reused");
            return b.receipt(); // Read-only replay. Reconciliation independently rechecks the current item.
        }
        boolean committing = false;
        try {
            c.setAutoCommit(false);
            scope(c, s.owner, s.generation);
            long id = Math.incrementExact(sequence.getLastDeathId(c, s.owner));
            // Do not reuse a durable id even if the sequence row was lost or restored from an older copy.
            try (var q = c.prepareStatement("""
                    SELECT 1 FROM item_tx_ledger WHERE owner_uuid=? AND owner_generation_id=?
                    AND action=? AND json_extract(payload_json,'$.deathId')>=? LIMIT 1
                    """)) {
                q.setString(1,s.owner.toString());
                q.setLong(2,s.generation);
                q.setString(3,ACTION);
                q.setLong(4,id);
                try (var rows=q.executeQuery()) { check(!rows.next(),"Death sequence rewind"); }
            }
            check(sequence.tryClaimDeathId(c, s.owner, id), "Death sequence conflict");
            // The same SQLite worker has finished the preceding transaction. Never bind a future
            // transaction to a missing/rolled-back result, even if the request key is reused.
            String upgradeHash = null;
            if (s.upgrade != null) {
                var row = ledger.findByTxId(c,s.upgrade.change.tx()).orElse(null);
                if (row != null && row.state() != ItemTransactionLedger.TxState.ROLLED_BACK) {
                    check(row.intact(), "Corrupt interrupted upgrade");
                    upgradeHash = row.payloadHash();
                }
            }
            var link=resolveArmor(c,s,ticket);
            var bundle = build(s, id, upgradeHash,link);
            ItemInstance before = s.weapon == null ? null : validate(c, s.weapon, s.durability);
            var armorRows = new ArrayList<ItemInstance>();
            for (Armor a : s.pieces()) {
                if (link!=null) a=link.resolved(a);
                var item = armorRow(c,a.slot,a.proof);
                check(item.durability().current()==a.durability,"Armor durability changed");
                requireHistory(c,a.proof,item);
                armorRows.add(item);
            }
            insert(c, s, s.key(), bundle.summary);
            if (before != null) {
                insert(c, s, bundle.detail.request, bundle.detail);
                if (s.state == State.EFFECTIVE) {
                    var after = before.withDurability(before.durability().withDamage(10)).withNextRevision();
                    check(items.updateWithRevision(c, after, before.revision()), "Durability CAS failed");
                    check(after.equals(items.findById(c, before.instanceId()).orElse(null)), "Unexpected item state");
                }
            }
            for (int i=0;i<armorRows.size();i++) {
                var edge = bundle.armor.get(i);
                insert(c,s,edge.request,edge);
                var row = armorRows.get(i);
                if (row.isBroken()) continue;
                var after = row.withDurability(row.durability().withDamage(10)).withNextRevision();
                check(items.updateWithRevision(c,after,row.revision())
                        && after.equals(items.findById(c,row.instanceId()).orElse(null)), "Armor CAS failed");
            }
            check(sequence.getLastDeathId(c, s.owner) == id, "Death sequence changed");
            confirmed(c, s);
            if (characters != null) penalty(c,s,id,exempt,characters,true);
            committing = true;
            c.commit();
        } catch (SQLException | RuntimeException | Error failure) {
            try {
                c.rollback();
                c.setAutoCommit(true);
            } catch (SQLException | RuntimeException rollback) {
                db.freezeForReconciliation();
                failure.addSuppressed(rollback);
                throw failure;
            }
            if (!committing) throw failure;
            // A failed commit call may still have committed. Never retry the mutation.
            try {
                return confirmed(c, s);
            } catch (SQLException | RuntimeException unresolved) {
                db.freezeForReconciliation();
                failure.addSuppressed(unresolved);
                throw failure;
            }
        }
        try {
            c.setAutoCommit(true);
            return confirmed(c, s);
        } catch (SQLException | RuntimeException failure) {
            db.freezeForReconciliation();
            throw failure;
        }
    }

    private static WeaponCustody at(WeaponCustody w, int revision) {
        return new WeaponCustody(w.owner(), w.life(), w.epoch(), w.slot(), w.id(), w.template(), revision);
    }

    // Canonical TierUpgradeEngine payload. A failed roll also consumes a revision.
    private record UpgradeResult(UUID instanceId, boolean succeeded, boolean pityTriggered,
                                 Tier tierBefore, Tier tierAfter, int pityCount, int revision) {}

    private void verifyUpgrade(Connection c, Summary summary, ItemInstance item) throws SQLException {
        var interrupted = summary.snapshot.upgrade;
        var change = interrupted.change;
        var original = interrupted.original;
        var row = ledger.findByTxId(c,change.tx()).orElseThrow(() -> new SQLException("Missing upgrade"));
        check(summary.upgradeHash.equals(row.payloadHash()) && change.provesTransition(row,item),
                "Unacknowledged or changed upgrade");
        UpgradeResult result = decodeUpgrade(row);
        check(original.instanceId().equals(result.instanceId) && result.revision == item.revision()
                && original.tier() == result.tierBefore && result.tierAfter == item.tier()
                && original.withTier(item.tier()).withNextRevision().equals(item), "Invalid upgrade result");

        // Reject a second writer (including rune requests with a suffix) for this exact edge.
        try (var q = c.prepareStatement("""
                SELECT 1 FROM item_tx_ledger WHERE owner_uuid=? AND owner_generation_id=?
                AND (request_key=? OR instr(request_key,?)=1) AND tx_id<>? AND state<>'ROLLED_BACK' LIMIT 1
                """)) {
            q.setString(1,original.ownerUuid().toString());
            q.setLong(2,original.generation());
            q.setString(3,change.request());
            q.setString(4,change.request()+"/");
            q.setString(5,change.tx().toString());
            try (var rows = q.executeQuery()) { check(!rows.next(),"Competing upgrade receipts"); }
        }
    }

    /** Read both sides of every scoped link. A counter or an unpaired child never proves a transition. */
    private UUID provenance(Connection c, ItemInstance item, History history) throws SQLException {
        Set<UUID> rows = new HashSet<>();
        try (var q = c.prepareStatement("""
                SELECT tx_id FROM item_tx_ledger
                WHERE owner_uuid=? AND owner_generation_id=? AND (action=? OR instr(request_key,?)=1)
                """)) {
            q.setString(1, item.ownerUuid().toString());
            q.setLong(2, item.generation());
            q.setString(3, ACTION);
            q.setString(4, PREFIX);
            try (var r = q.executeQuery()) {
                while (r.next()) rows.add(UUID.fromString(r.getString(1)));
            }
        }
        var children = new HashSet<UUID>();
        var ids = new HashSet<Long>();
        var revisions = new HashSet<Integer>();
        UUID match = null;
        for (UUID key : rows) {
            var row = ledger.findByTxId(c,key).orElseThrow();
            check(row.requestKey() != null && ACTION.equals(row.action()), "Invalid receipt namespace");
            if (row.requestKey().split("/", -1).length == 5) continue;
            var b = read(c,row);
            var s = b.summary.snapshot;
            check(ids.add(b.summary.deathId), "Duplicate death ID");
            if (s.upgrade != null && b.summary.upgradeHash == null)
                history.unbound.add(s.upgrade.change.tx());
            if (b.summary.upgradeHash != null && item.instanceId().equals(s.upgrade.original.instanceId())) {
                int next = Math.incrementExact(s.upgrade.original.revision());
                check(next <= item.revision() && revisions.add(next), "Conflicting interrupted upgrade");
                history.originals.put(next,s.upgrade.original);
                history.linked.put(next,new UpgradeProof(s.upgrade.change.tx(),b.summary.upgradeHash));
                if (next == item.revision()) {
                    verifyUpgrade(c,b.summary,item);
                    match = s.token;
                }
            }
            for (var link : b.summary.children)
                check(rows.contains(link.tx) && children.add(link.tx), "Missing or shared detail");
            Detail edge = b.detail!=null && item.instanceId().equals(b.detail.instanceId) ? b.detail :
                    b.armor.stream().filter(a -> item.instanceId().equals(a.instanceId)).findFirst().orElse(null);
            if (edge==null) continue;
            check(item.templateId().equals(edge.template) && edge.revision <= item.revision()
                    && weapons.registry().requireTemplate(edge.template).slot().name().equals(edge.slot),
                    "Receipt contradicts instance");
            if (!"DAMAGED".equals(edge.result)) continue;
            check(revisions.add(edge.revision), "Competing transitions");
            history.damage.put(edge.revision,edge);
            var link=b.summary.armorLink;
            if (link!=null && item.instanceId().equals(link.change.before().id()))
                history.armorLinks.put(edge.revision,link);
            if (edge.revision == item.revision()) {
                check(item.durability().current() == edge.durability, "Incorrect post-death durability");
                history.droppedWeapon = !s.keepInventory && edge==b.detail && s.weapon!=null
                        && s.state==State.EFFECTIVE && "WEAPON".equals(edge.slot);
                match = s.token;
            }
        }
        check(children.size() + ids.size() == rows.size(), "Orphan death receipt");
        return match;
    }

    // Standalone recovery has no death token. Reconstruct the tier from CRAFT_T1 and
    // canonical receipts, allowing only validated death damage between upgrades.
    private UpgradeProof standalone(Connection c, WeaponCustody live, ItemInstance item,
                                    History history) throws SQLException {
        return standalone(c,live,item,history,null);
    }

    private UpgradeProof standalone(Connection c, WeaponCustody live, ItemInstance item,
                                    History history, EquipmentSlot wornSlot) throws SQLException {
        check(!item.isBroken(), "Broken weapon cannot resume an upgrade");
        Map<Integer, ItemTransactionLedger.TxRecord> upgrades = new TreeMap<>();
        String prefix = live.id() + "/";
        try (var q = c.prepareStatement("""
                SELECT tx_id FROM item_tx_ledger WHERE owner_uuid=? AND owner_generation_id=?
                  AND state<>'ROLLED_BACK' AND instr(request_key,?)=1
                """)) {
            q.setString(1, live.owner().toString());
            q.setLong(2, live.life());
            q.setString(3, prefix);
            try (var rows = q.executeQuery()) {
                while (rows.next()) {
                    UUID tx = UUID.fromString(rows.getString(1));
                    var row = ledger.findByTxId(c,tx).orElseThrow(() -> new SQLException("Missing writer"));
                    check("TIER_UPGRADE".equals(row.action()) && !history.unbound.contains(tx)
                            && row.state() == ItemTransactionLedger.TxState.DELIVERED && row.attempt() == null
                            && row.intact() && live.owner().equals(row.ownerUuid()) && live.life() == row.generation(),
                            "Unproven standalone upgrade");
                    UpgradeResult result = decodeUpgrade(row);
                    int n = result.revision();
                    check(n > 0 && n <= item.revision() && live.id().equals(result.instanceId())
                            && (prefix + (n - 1)).equals(row.requestKey()) && !history.damage.containsKey(n)
                            && upgrades.putIfAbsent(n,row) == null, "Ambiguous upgrade history");
                    var pinned = history.linked.get(n);
                    if (pinned != null) check(pinned.equals(new UpgradeProof(tx,row.payloadHash())),
                            "Changed linked upgrade");
                }
            }
        }
        // Unique positive revision keys bounded by current revision must cover 1..n.
        check(upgrades.size() + (long)history.damage.size() == item.revision()
                && upgrades.keySet().containsAll(history.linked.keySet()), "Incomplete item history");
        Tier tier = Tier.T1;
        for (var row : upgrades.values()) {
            var result = decodeUpgrade(row);
            check(result.tierBefore() == tier, "Unexpected previous tier");
            tier = result.tierAfter();
        }
        var last = upgrades.get(item.revision());
        check(last != null && tier == item.tier(), "Invalid standalone transition");
        var change=new WeaponCustody.Change(last.txId(),last.action(),last.requestKey(),live);
        if (wornSlot==null) {
            check(change.provesTransition(last,item), "Invalid standalone transition");
        } else {
            // The canonical replay above pins the exact instance, request, result and revision.
            check(wornSlot.isWearable() && live.slot()==Armor.index(wornSlot)
                    && weapons.registry().requireTemplate(item.templateId()).slot()==wornSlot
                    && change.validRequest() && live.revision()>=0 && (long)live.revision()+1==item.revision()
                    && at(live,item.revision()).matchesEquipment(item,live.epoch(),1),
                    "Invalid standalone armor transition");
        }
        int durability = item.durability().current();
        for (var damage : history.damage.descendingMap().values()) {
            check(damage.durability() == durability, "Unexplained durability change");
            durability = damage.previousDurability();
        }
        return new UpgradeProof(last.txId(),last.payloadHash());
    }

    /** Historical crafting milestone only. Never grants custody, equipment or revision recovery. */
    public static boolean reachedTierTwo(ItemTransactionLedger.TxRecord row, ItemInstance item) throws SQLException {
        return milestoneRevision(row,item,2)>0;
    }

    /** A quest milestone needs a delivered success for this instance in the same generation. */
    public static int milestoneRevision(ItemTransactionLedger.TxRecord row, ItemInstance item,int tier) throws SQLException {
        if(tier<2 || tier>7)throw new IllegalArgumentException("Unsupported milestone");
        if (!"TIER_UPGRADE".equals(row.action()) || row.state()!=TxState.DELIVERED || row.attempt()!=null
                || !row.intact() || !item.isOwnedBy(row.ownerUuid()) || row.generation()!=item.generation()
                || item.tier().getValue()<tier) return 0;
        var result=decodeUpgrade(row);
        return result.succeeded() && result.tierBefore().getValue()==tier-1 && result.tierAfter().getValue()==tier
                && item.instanceId().equals(result.instanceId()) && result.revision()>0 && result.revision()<=item.revision()
                && (item.instanceId()+"/"+(result.revision()-1)).equals(row.requestKey()) ? result.revision() : 0;
    }

    private static UpgradeResult decodeUpgrade(ItemTransactionLedger.TxRecord row) throws SQLException {
        UpgradeResult result;
        try {
            result = JSON.fromJson(row.payloadJson(),UpgradeResult.class);
        } catch (com.google.gson.JsonParseException malformed) {
            throw new SQLException("Malformed upgrade receipt",malformed);
        }
        check(result != null && JSON.toJson(result).equals(row.payloadJson())
                && result.tierBefore() != null && !result.tierBefore().isMax() && result.tierAfter() != null
                && (result.succeeded() ? result.pityCount() == 0
                    && result.tierBefore().next().orElseThrow() == result.tierAfter()
                    : !result.pityTriggered() && result.pityCount() > 0 && result.tierBefore() == result.tierAfter()),
                "Invalid tier outcome");
        return result;
    }

    private record Repair(UUID instanceId, int restored, long goldCost, int revision) {}
    private record Unlock(UUID instanceId, int unlockedSockets, int revision) {}
    private record Infusion(UUID instanceId, String runeId, boolean succeeded, int brokenSockets, int revision) {}
    private record SocketRepair(UUID instanceId, int unlockedSockets, int brokenSockets, int revision) {}

    private static <T> T canonical(TxRecord row, Class<T> type) throws SQLException {
        T value = JSON.fromJson(row.payloadJson(),type);
        check(value!=null && JSON.toJson(value).equals(row.payloadJson()),"Non-canonical mutation payload");
        return value;
    }

    /** Read all writers for the same instance, including outstanding claims. No writes and no delivery. */
    private List<Proof> chain(Connection c, ItemInstance item, History history) throws SQLException {
        var proof = new ArrayList<Proof>();
        var writers = new TreeMap<Integer,TxRecord>();
        UUID id = item.instanceId();
        String prefix = id + "/";
        boolean issued = false;
        for (TxRecord row : ledger.instanceHistory(c,item.ownerUuid(),id)) {
            if (row.state()==TxState.ROLLED_BACK) continue;
            check(row.ownerUuid().equals(item.ownerUuid()) && row.generation()==item.generation()
                    && row.state()==TxState.DELIVERED && row.attempt()==null && row.intact()
                    && row.requestKey()!=null && !row.requestKey().isBlank(),"Unconfirmed receipt");
            proof.add(new Proof(row.txId(),row.action(),row.requestKey(),row.payloadHash()));
            if (ACTION.equals(row.action())) {
                check(row.requestKey().startsWith(PREFIX),"Bad death namespace");
                continue; // read() verified the summary, child and snapshot together.
            }
            if ("CRAFT_T1".equals(row.action())) {
                check(!issued && !row.requestKey().startsWith(prefix)
                        && row.payloadJson().equals(DualMaterialCraftingEngine.craftPayload(row.requestKey(),item)),
                        "Conflicting or incomplete issuance");
                issued = true;
                continue;
            }
            check(WeaponCustody.MUTATIONS.contains(row.action()) && row.requestKey().startsWith(prefix)
                    && !history.unbound.contains(row.txId()),"Unexpected or unbound writer");
            String previous = row.requestKey().substring(prefix.length()).split("/",-1)[0];
            int r = Integer.parseInt(previous);
            check(r>=0 && r<item.revision() && previous.equals(Integer.toString(r))
                    && !history.damage.containsKey(r+1) && writers.putIfAbsent(r+1,row)==null,
                    "Conflicting revision writer");
        }
        check(issued && (long)writers.size()+history.damage.size()==item.revision()
                && writers.keySet().containsAll(history.linked.keySet()),"Incomplete revision chain");

        var template = weapons.registry().requireTemplate(item.templateId());
        Tier tier = Tier.T1;
        SocketState sockets = SocketState.EMPTY;
        int max = template.baseMaxDurability();
        int durability = max;
        for (int prev=0;prev<item.revision();prev++) {
            int next = prev+1;
            var damage = history.damage.get(next);
            if (damage!=null) {
                check(damage.previousRevision()==prev && damage.previousDurability()>0
                        && damage.previousDurability()<=max
                        && (prev==0 || damage.previousDurability()==durability)
                        && damage.durability()==Math.max(0,damage.previousDurability()-10),
                        "Invalid damage edge");
                durability = damage.durability();
                continue;
            }
            var row = writers.get(next);
            check(row!=null,"Missing writer");
            String key = prefix + prev;
            var pin = history.linked.get(next);
            if (pin!=null) {
                check("TIER_UPGRADE".equals(row.action()) && pin.equals(new UpgradeProof(row.txId(),row.payloadHash())),
                        "Linked writer changed");
                var original = history.originals.get(next);
                check(original.revision()==prev && original.templateId().equals(item.templateId())
                        && original.tier()==tier && original.rarity()==item.rarity()
                        && original.durability().current()==durability && original.durability().max()==max
                        && original.sockets().equals(sockets),"Wrong interrupted snapshot");
            }
            switch (row.action()) {
                case "TIER_UPGRADE" -> {
                    var u = decodeUpgrade(row);
                    check(id.equals(u.instanceId()) && u.revision()==next && u.tierBefore()==tier,"Invalid tier edge");
                    tier = u.tierAfter();
                }
                case "EQUIP_REPAIR" -> {
                    var x = canonical(row,Repair.class);
                    check(id.equals(x.instanceId()) && x.revision()==next && x.restored()>0
                            && x.restored()==max-durability && x.goldCost()>=0,"Invalid repair");
                    durability = max;
                }
                case "UNLOCK_SOCKET" -> {
                    var x = canonical(row,Unlock.class);
                    sockets = sockets.withUnlockedSocket();
                    check(id.equals(x.instanceId()) && x.revision()==next && x.unlockedSockets()==sockets.unlockedSockets()
                            && sockets.unlockedSockets()+sockets.brokenSockets()<=template.maxSockets(),"Invalid socket");
                }
                case "INFUSE_RUNE" -> {
                    var x = canonical(row,Infusion.class);
                    check(id.equals(x.instanceId()) && x.revision()==next && sockets.freeSockets()>0
                            && weapons.registry().findRune(x.runeId()).isPresent(),"Invalid infusion");
                    key += "/" + x.runeId();
                    if (x.succeeded()) sockets = sockets.withSocketedRune(x.runeId());
                    else if (x.brokenSockets()==sockets.brokenSockets()+1)
                        sockets = new SocketState(sockets.unlockedSockets()-1,x.brokenSockets(),sockets.socketedRunes());
                    check(x.brokenSockets()==sockets.brokenSockets(),"Wrong socket count");
                }
                case "REPAIR_BROKEN_SOCKET" -> {
                    var x = canonical(row,SocketRepair.class);
                    sockets = sockets.withRepairedBrokenSocket();
                    check(id.equals(x.instanceId()) && x.revision()==next && x.unlockedSockets()==sockets.unlockedSockets()
                            && x.brokenSockets()==sockets.brokenSockets(),"Wrong restored socket");
                }
                default -> throw new SQLException("Unknown writer");
            }
            check(key.equals(row.requestKey()),"Wrong mutation key");
        }
        check(tier==item.tier() && sockets.equals(item.sockets()) && item.durability().max()==max
                && item.durability().current()==durability && item.enhancementLevel()==0,"Unproven item state");
        return List.copyOf(proof);
    }

    private History verifiedHistory(Connection c, WeaponCustody live, ItemInstance item) throws SQLException {
        check(live.owner().equals(item.ownerUuid()) && live.life()==item.generation()
                && live.id().equals(item.instanceId()) && live.template().equals(item.templateId()),
                "Incorrect history subject");
        return verifiedHistory(c,item);
    }

    /** Proof for OFF admission only. A death receipt never proves present custody or authorizes delivery. */
    public boolean allowsUnarmedJoin(Connection c,UUID owner,long life,ItemInstance saved) throws SQLException {
        scope(c,owner,life);
        if (!saved.isOwnedBy(owner) || saved.generation()!=life
                || !saved.instanceId().equals(weapons.saved(c,owner))
                || !saved.equals(items.findById(c,saved.instanceId()).orElse(null))) return false;
        return verifiedHistory(c,saved).droppedWeapon;
    }

    private History verifiedHistory(Connection c, ItemInstance item) throws SQLException {
        scope(c,item.ownerUuid(),item.generation());
        try {
            var history = new History();
            history.claim = provenance(c,item,history);
            history.proof = chain(c,item,history);
            return history;
        } catch (RuntimeException invalid) {
            throw new SQLException("Unreadable weapon history",invalid);
        }
    }

    /** Manual equip and live callbacks do not rely on the weapon already being in the saved slot. */
    public void requireHistory(Connection c, WeaponCustody live, ItemInstance item) throws SQLException {
        check(live.matchesEquipment(item,live.epoch(),1),"History target mismatch");
        verifiedHistory(c,live,item);
    }

    // Same physical stack, same committed receipt and same snapshot after the main-thread CAS.
    public Plan recheck(Connection c, WeaponCustody live, Plan prior) throws SQLException {
        check(live.equals(prior.after()), "Custody changed after CAS");
        if (prior.upgrade() != null) {
            check(prior.equals(plan(c,prior.before())), "Standalone proof changed after CAS");
            return new Plan(live,live,prior.target(),null,prior.upgrade(),prior.proof());
        }
        var checked = plan(c,live);
        check(checked.proof().equals(prior.proof()) && checked.target().equals(prior.target()) && !checked.advance()
                && Objects.equals(checked.claim(),prior.claim()), "State changed after CAS");
        return checked;
    }

    /** Only a single verified edge can bridge a stale stack. Equal revisions require no write. */
    public Plan plan(Connection c, WeaponCustody live) throws SQLException {
        scope(c, live.owner(), live.life());
        check(live.id().equals(weapons.saved(c,live.owner())), "Slot changed");
        var item = items.findById(c,live.id()).orElseThrow();
        var after = at(live,item.revision());
        check(after.matches(item,live.epoch(),1) && item.equals(weapons.owned(c,after)), "Invalid item source");
        var history = verifiedHistory(c,live,item);
        UUID claim = history.claim;
        if (!live.equals(after)) {
            check(live.revision() >= 0 && live.revision() < Integer.MAX_VALUE &&
                    live.revision() + 1 == item.revision(), "Unproven revision gap");
            if (claim == null)
                return new Plan(live,after,item,null,standalone(c,live,item,history),history.proof);
        }
        return new Plan(live,after,item,claim,null,history.proof);
    }
}
