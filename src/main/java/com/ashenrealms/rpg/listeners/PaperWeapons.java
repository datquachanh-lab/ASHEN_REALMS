package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.resources.ResourceManager;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.crafting.TransactionCoordinator;
import com.ashenrealms.rpg.database.*;
import com.ashenrealms.rpg.crafting.TransactionCoordinator.Operation;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.gui.EquipmentLabel;
import com.ashenrealms.rpg.gui.RoyalUi;
import com.ashenrealms.rpg.gui.WeaponTooltip;
import io.papermc.paper.datacomponent.DataComponentTypes;
import io.papermc.paper.datacomponent.item.ItemLore;
import com.ashenrealms.rpg.skills.WeaponPowerBridge;
import com.ashenrealms.rpg.stats.StatType;
import io.papermc.paper.event.player.PlayerInventorySlotChangeEvent;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.entity.*;
import org.bukkit.event.inventory.*;
import org.bukkit.event.player.*;
import org.bukkit.inventory.ItemStack;
import org.bukkit.persistence.PersistentDataType;
import java.sql.*;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;

/** One physical weapon in personal storage. Selecting another hotbar slot never changes ownership. */
public final class PaperWeapons implements Listener, TransactionCoordinator.WeaponMutation {
    private final AshenRPG core;
    private final EquipmentManager equipment;
    private final WeaponTransactions store;
    private final PaperSkills skills;
    private final WeaponPowerBridge bridge;
    private final Map<UUID,WeaponCustody> active = new ConcurrentHashMap<>();
    private record Worn(EquipmentSlot slot,ItemInstance original,DeathDurability.ArmorTicket ticket) {}
    record Pending(Operation op, WeaponCustody.Change change, Worn armor) {
        Pending(Operation op, WeaponCustody.Change change) { this(op,change,null); }
        Pending {
            var proof = change.before();
            if (!op.owner().equals(proof.owner()) || op.generation()!=proof.life() ||
                    op.epoch()!=proof.epoch() || !op.tx().equals(change.tx()) || !change.validRequest())
                throw new IllegalArgumentException("Inconsistent operation");
        }
    }
    private final Map<UUID,Pending> pending = new HashMap<>();
    private final Set<UUID> uncertain = new HashSet<>();

    // Cancel vanilla wear before breakage. No repair, inventory rewrite or Core mutation here.
    @EventHandler(priority = EventPriority.HIGHEST, ignoreCancelled = true)
    public void preventVanillaWear(PlayerItemDamageEvent event) {
        ItemStack stack = event.getItem();
        if (stack.getAmount() == 1 && stack.hasItemMeta()
                && PaperAssetResolver.coreDurability(stack.getItemMeta().getPersistentDataContainer(),
                        core.getItemRegistry(), stack.getType())) {
            event.setCancelled(true);
        }
    }

    public PaperWeapons(AshenRPG core, EquipmentRepository slots, PaperSkills skills, WeaponPowerBridge bridge) {
        this.core = core;
        this.skills = skills;
        this.bridge = bridge;
        equipment = core.getEquipmentManager();
        var tx = core.getTransactionCoordinator();
        store = new WeaponTransactions(equipment, slots, tx.itemRepository(), tx.ledger(),
                tx.characterRepository(), core.getDatabaseManager());
        deathStore = new DeathDurability(core.getDatabaseManager(),store,tx.itemRepository(),tx.ledger());
        equipment.bindWeaponGate(this::usable);
        tx.bindWeaponMutation(this);
    }

    private long epoch(UUID id) { return core.getCharacterManager().sessions().currentEpoch(id); }

    private CharacterData current(Player p, long life, long session) {
        UUID id = p.getUniqueId();
        if (!Bukkit.isPrimaryThread() || session <= 0 || !core.isEnabled() || p.isDead() ||
                !p.isOnline() || Bukkit.getPlayer(id) != p || epoch(id) != session ||
                core.getCharacterManager().generation(id) != life || life <= 0 ||
                core.getDatabaseManager().requiresReconciliation())
            throw new IllegalStateException("Phiên nhân vật không còn hợp lệ.");
        return core.getCharacterManager().getCached(id).filter(row -> row.generation() == life)
                .orElseThrow(() -> new IllegalStateException("Hồ sơ chưa sẵn sàng."));
    }

    private boolean usable(ItemInstance item, long actorEpoch) {
        UUID id = item.ownerUuid();
        WeaponCustody proof = active.get(id);
        if (proof == null || !proof.matches(item, epoch(id), 1) ||
                (actorEpoch != 0 && actorEpoch != proof.epoch()) ||
                core.getDatabaseManager().requiresReconciliation()) return false;
        // Workers consume only the last published immutable admission, never a Bukkit handle.
        if (!Bukkit.isPrimaryThread()) return true;
        Player p = Bukkit.getPlayer(id);
        return p != null && retained(p, proof);
    }

    private boolean retained(Player p, WeaponCustody proof) {
        try {
            var row = current(p, proof.life(), proof.epoch());
            var unique = PaperAssetResolver.readUnique(p, proof.slot(), proof.epoch(), core.getItemRegistry());
            if (!DeathWindow.sameCustody(proof,unique,p.getUniqueId(),row.generation(),epoch(p.getUniqueId()),
                    unique == null ? 0 : 1)) return false;
            var template = core.getItemRegistry().requireTemplate(proof.template());
            return template.category() == EquipmentCategory.UNIVERSAL ||
                    (row.hasPlayerClass() && template.isAllowedForClass(row.getPlayerClass().getId()));
        } catch (RuntimeException e) { return false; }
    }

    private <T> T locked(Player p, long life, long session, DatabaseManager.SqlFunction<Connection,T> work)
            throws SQLException {
        current(p, life, session);
        return core.getDatabaseManager().executeSyncWithTimeout(c -> {
            current(p, life, session);
            try (var fence = GenerationFence.bind(c, p.getUniqueId(), life)) {
                if (!c.getAutoCommit() || GenerationFence.state(c,p.getUniqueId()) != life)
                    throw new SQLException("Retired owner or busy connection");
                return work.apply(c);
            }
        }, 35);
    }

    // Sandbox observation only. A diagnostic failure must not retire an admitted session.
    void observeAliveJoin(Player player, CharacterData data, long session) {
        try {
            UUID id = player.getUniqueId();
            WeaponCustody proof = active.get(id);
            if (proof == null || !id.equals(data.getUuid()) || !data.hasPlayerClass()
                    || proof.life() != data.generation() || proof.epoch() != session
                    || !retained(player, proof)) return;
            var stats = core.getStatManager().getStats(id).orElse(null);
            if (stats == null || !core.getStatManager().isSnapshotForSession(id, session, stats)) return;
            var resources = core.getResourceManager();
            var modifiers = stats.getModifiers().stream()
                    .filter(m -> m.id().startsWith("equip:slot:WEAPON:"))
                    .map(m -> m.id() + "=" + m.value()).toList();
            core.getLogger().info("[Weapon] post-admission bridge=" + skills.measureWeapon(player, data, bridge)
                    + " active=" + proof + " STR=" + stats.getFinal(StatType.STR)
                    + " VIT=" + stats.getFinal(StatType.VIT) + " modifiers=" + modifiers
                    + " HP=" + resources.getCurrent(id, ResourceType.HP) + "/" + resources.getMax(id, ResourceType.HP));
        } catch (RuntimeException unavailable) {
            core.getLogger().warning("[Weapon] post-admission unavailable: " + unavailable.getClass().getSimpleName());
        }
    }

    private void recalc(Player p, CharacterData data, long session, String reason) {
        queueVisual(p);
        var stats = core.getStatManager().recalculate(data, session);
        // A death retires SkillLives before revoke. Confirmed changes cannot depend on its mailbox.
        UUID owner = data.getUuid();
        if (!pending.containsKey(owner) && epoch(owner) == session && Bukkit.getPlayer(owner) == p
                && core.getCharacterManager().generation(owner) == data.generation()
                && core.getStatManager().isSnapshotForSession(owner, session, stats)) {
            core.getResourceManager().syncEquipmentMax(owner, data.generation(), stats, reason);
        }
        String power = "NOT_READY";
        if (data.hasPlayerClass() && !p.isDead()) power = skills.measureWeapon(p, data, bridge);
        core.getLogger().info("[Weapon] " + reason + " owner=" + data.getUuid() +
                " generation=" + data.generation() + " epoch=" + session +
                " STR=" + stats.getFinal(StatType.STR) + " VIT=" + stats.getFinal(StatType.VIT) +
                " bridge=" + power + " active=" + active.get(data.getUuid()));
    }

    private void suspend(Player p, String reason) {
        UUID id = p.getUniqueId();
        WeaponCustody proof = active.remove(id);
        if (proof == null || epoch(id) != proof.epoch()) return;
        core.getCharacterManager().getCached(id).filter(row -> row.generation() == proof.life())
                .ifPresent(row -> recalc(p, row, proof.epoch(), reason));
    }

    private void activate(Player p, WeaponCustody proof, ItemInstance item, String reason) {
        var row = current(p, proof.life(), proof.epoch());
        if (!proof.matches(item, proof.epoch(), 1) || !retained(p, proof))
            throw new IllegalStateException("Không còn giữ đúng trang bị.");
        equipment.equip(row, EquipmentSlot.WEAPON, item);
        active.put(row.getUuid(), proof);
        unarmed.remove(row.getUuid());
        recalc(p, row, proof.epoch(), reason);
        refreshLabel(p,proof,item);
    }

    // The caller has already verified ownership and the database revision. Never apply stale ItemMeta
    // across a PDC CAS. Only text and the optional visual hint may change, on the main thread.
    private void refreshLabel(Player p, WeaponCustody expected, ItemInstance item) {
        try {
            UUID id = p.getUniqueId();
            long session = epoch(id);
            if (!expected.owner().equals(id) || session != expected.epoch() || pending.containsKey(id)
                    || writing.containsKey(id) || uncertain.contains(id)) return;
            var row = current(p,expected.life(),session);
            var live = PaperAssetResolver.readEquipment(p,expected.slot(),session,core.getItemRegistry());
            if (!expected.equals(live)) return;
            var stack = p.getInventory().getItem(live.slot());
            var lore = stack.getData(DataComponentTypes.LORE);
            var label = new EquipmentLabel(stack.getData(DataComponentTypes.CUSTOM_NAME),
                    lore == null ? List.of() : lore.lines());
            var template = core.getItemRegistry().requireTemplate(live.template());
            if (row.hasRace() && live.matchesEquipment(item, session, 1))
                com.ashenrealms.rpg.gui.WeaponArt.apply(stack, row.getRace(), row.getPlayerClass(), item.templateId(), item.tier());
            (template.slot().isWearable() ? WeaponTooltip.refreshArmor(label,template,item,live,session,core.getItemRegistry())
                    : WeaponTooltip.refresh(label,template,item,live,session,core.getItemRegistry())).ifPresent(next -> {
                if (!Objects.equals(next.name(),label.name()))
                    stack.setData(DataComponentTypes.CUSTOM_NAME,next.name());
                if (!next.lore().equals(label.lore()))
                    stack.setData(DataComponentTypes.LORE,ItemLore.lore(next.lore()));
                core.getLogger().info("[Weapon] refreshed label " + live.id() +
                        " revision=" + item.revision() + " tier=" + item.tier());
            });
        } catch (RuntimeException failure) {
            core.getLogger().warning("[Weapon] label deferred " + expected.id() + " " + failure);
        }
    }

    // Stored weapons and armor from earlier releases may already have a current PDC but an old label.
    // Do not block login or use this path to repair revisions or activate equipment.
    private void refreshStoredLabels(Player p, long life, long session) {
        UUID id = p.getUniqueId();
        var equipped = equipment.getLoadout(id).weapon().map(ItemInstance::instanceId).orElse(null);
        var candidates = new ArrayList<WeaponCustody>();
        for (int slot=7; slot<36; slot++) {
            try {
                var w = PaperAssetResolver.readUnique(p,slot,session,core.getItemRegistry());
                if (w == null || !id.equals(w.owner()) || w.life()!=life || w.id().equals(equipped)) continue;
                candidates.add(w);
            } catch (RuntimeException malformed) {
                core.getLogger().warning("[Weapon] invalid label candidate in slot " + slot);
            }
        }
        if (candidates.isEmpty()) return;
        core.getDatabaseManager().forGeneration(id,life,c ->
                store.storedLabels(c,id,life,session,candidates,
                        reason -> core.getLogger().warning("[Weapon] label withheld " + reason))).whenComplete((verified,error) -> {
            if (error != null) {
                core.getLogger().warning("[Weapon] label lookup deferred " + error);
                return;
            }
            onMain(() -> {
                if (epoch(id)==session && Bukkit.getPlayer(id)==p)
                    verified.forEach((proof,item) -> refreshLabel(p,proof,item));
            });
        });
    }

    boolean travelBlocked(UUID id) {
        return held.contains(id) || writing.containsKey(id) || checking.containsKey(id)
                || pending.containsKey(id) || uncertain.contains(id)
                || core.getTransactionCoordinator().isPlayerBusy(id);
    }

    private Optional<com.ashenrealms.rpg.stats.CharacterStats> profileStats(Player player, CharacterData data) {
        UUID id = player.getUniqueId();
        if (!Bukkit.isPrimaryThread() || !id.equals(data.getUuid()) || Bukkit.getPlayer(id)!=player
                || core.getResourceManager().isCustodyPending(id) || held.contains(id) || uncertain.contains(id)
                || checking.containsKey(id) || pending.containsKey(id) || writing.containsKey(id)
                || core.getTransactionCoordinator().isPlayerBusy(id)) return Optional.empty();
        long session = epoch(id);
        var stats = core.getStatManager().getStats(id).orElse(null);
        if (stats == null || !core.getStatManager().isSnapshotForSession(id,session,stats)) return Optional.empty();
        if (session <= 0 || !player.isOnline() || player.isDead() || data.generation() <= 0
                || !core.isEnabled() || core.getDatabaseManager().requiresReconciliation()
                || core.getCharacterManager().generation(id) != data.generation()) return Optional.empty();
        return Optional.of(stats);
    }

    public Optional<com.ashenrealms.rpg.gui.GearSheet> gearSheet(Player player,CharacterData data) {
        var stats=profileStats(player,data);
        if (stats.isEmpty()) return Optional.empty();
        UUID id=player.getUniqueId();
        long session=epoch(id);
        var proofs=new EnumMap<EquipmentSlot,WeaponCustody>(EquipmentSlot.class);
        try {
            for (var entry:equipment.forAttack(id,session).slots().entrySet()) {
                var slot=entry.getKey();
                var proof=slot.isWeapon() ? active.get(id) :
                        PaperAssetResolver.readEquipment(player,DeathDurability.Armor.index(slot),session,core.getItemRegistry());
                if (proof==null || (slot.isWeapon() && !retained(player,proof))) return Optional.empty();
                proofs.put(slot,proof);
            }
            return com.ashenrealms.rpg.gui.GearSheet.read(data,equipment,stats.get(),session,proofs);
        } catch (IllegalArgumentException invalid) {
            return Optional.empty();
        }
    }

    public List<String> profileSet(Player player, CharacterData data) {
        return profileStats(player, data).map(stats ->
                com.ashenrealms.rpg.gui.ProfileSet.lines(data, equipment, stats)).orElse(List.of());
    }

    public Optional<EquipmentLabel> profileWeapon(Player player, CharacterData data) {
        if (profileStats(player,data).isEmpty()) return Optional.empty();
        UUID id = player.getUniqueId();
        return WeaponTooltip.profile(equipment,id,data.generation(),epoch(id),active.get(id));
    }

    // Reserving a position never grants a cast. Only a live proof grants basicReady.
    UUID pinned(Player p) {
        var saved=equipment.getLoadout(p.getUniqueId()).weapon().orElse(null);
        if (saved==null || saved.generation()!=core.getCharacterManager().generation(p.getUniqueId())
                || !p.getUniqueId().equals(saved.ownerUuid())) return null;
        return PaperAssetResolver.isId(p.getInventory().getItem(0),saved.instanceId()) ? saved.instanceId() : null;
    }

    boolean basicReady(Player p) {
        var id=p.getUniqueId();
        var proof=active.get(id);
        if (proof==null || proof.slot()!=0 || !proof.id().equals(pinned(p))
                || pending.containsKey(id) || writing.containsKey(id) || checking.containsKey(id)
                || held.contains(id) || uncertain.contains(id) || core.getResourceManager().isCustodyPending(id))
            return false;
        var weapon=equipment.getEffectiveLoadout(id).weapon().orElse(null);
        return weapon!=null && !weapon.isBroken() && usable(weapon,epoch(id));
    }

    static int returnSlot(int from, boolean remove, java.util.function.IntPredicate empty) {
        if (!WeaponCustody.weaponSlot(from)) return -1;
        int free=PaperAssetResolver.emptyStorage(empty);
        return free>=0 ? free : !remove && from!=0 ? from : -1;
    }

    static boolean restoreButton(int slot, DeathDurability.Plan prior, boolean available) {
        return available && slot!=0 && WeaponCustody.weaponSlot(slot) && prior!=null
                && prior.claim()!=null && prior.upgrade()==null && prior.advance();
    }

    // Death drops can be collected into any empty storage cell. Relocate only after
    // the second receipt read and PDC verification. Never displace a real stack.
    private WeaponCustody recoveredButton(Player p, WeaponCustody live, DeathDurability.Plan prior) {
        var inv=p.getInventory();
        var first=inv.getItem(0);
        if (!restoreButton(live.slot(),prior,first==null || skills.hotbar().generated(first))
                || !p.getItemOnCursor().getType().isAir()) return live;
        if (!live.equals(prior.after()) || !retained(p,live))
            throw new IllegalStateException("Recovery custody changed");
        var move=planMove(p,live,false);
        move.apply(p);
        var next=PaperAssetResolver.readUnique(p,0,live.epoch(),core.getItemRegistry());
        if (next==null || !next.matches(prior.target(),live.epoch(),1))
            throw new IllegalStateException("Recovery button changed");
        return next;
    }

    private record Move(int from, int dest, ItemStack first, ItemStack source, boolean remove) {
        boolean intact(Player p) {
            var inv=p.getInventory();
            return !p.isDead() && p.getItemOnCursor().getType().isAir()
                    && Objects.equals(first,inv.getItem(0)) && Objects.equals(source,inv.getItem(from))
                    && (dest<0 || dest==from || inv.getItem(dest)==null);
        }

        void apply(Player p) {
            if (!intact(p)) throw new IllegalStateException("Weapon position changed");
            var inv=p.getInventory();
            if (remove) {
                if (from==0) { inv.setItem(dest,first); inv.clear(0); }
            } else if (from!=0) {
                if (dest>=0 && dest!=from) inv.setItem(dest,first);
                inv.setItem(0,source);
                inv.setItem(from,dest==from ? first : null);
            }
        }
    }

    private Move planMove(Player p, WeaponCustody proof, boolean remove) {
        var inv=p.getInventory();
        int from=proof.slot();
        var first=inv.getItem(0);
        int dest=-1;
        if ((remove && from==0) || (!remove && from!=0 && first!=null && !skills.hotbar().generated(first))) {
            if (from!=0 && (!basicReady(p) || pinned(p)==null))
                throw new IllegalStateException("Occupied first slot");
            dest=returnSlot(from,remove,i->inv.getItem(i)==null);
            if (dest<0) throw new IllegalStateException("Inventory full");
        }
        return new Move(from,dest,first==null ? null : first.clone(),inv.getItem(from).clone(),remove);
    }

    public void command(Player p, boolean remove) {
        command(p,remove,EquipmentSlot.WEAPON);
    }

    public void command(Player p, boolean remove, EquipmentSlot slot) {
        if (slot==null || (!slot.isWeapon() && (remove || !slot.isWearable()))) return;
        if (core.getResourceManager().isCustodyPending(p.getUniqueId())) return;
        UUID id = p.getUniqueId();
        long session = epoch(id), life = core.getCharacterManager().generation(id);
        if (held.contains(id)) {
            requestCheck(id,life,session);
            p.sendMessage("Đang kiểm tra lại quyền giữ vũ khí.");
            return;
        }
        if (writing.containsKey(id) || checking.containsKey(id) || pending.containsKey(id) ||
                uncertain.contains(id) || core.getTransactionCoordinator().isPlayerBusy(id)) {
            p.sendMessage("Trang bị đang chờ đối soát.");
            return;
        }
        boolean[] committed = {false};
        try {
            if (!remove && PaperAssetResolver.foreign(p, life)) {
                p.sendMessage("Vật phẩm không thuộc nhân vật hoặc đời hiện tại.");
                core.getLogger().info("[Weapon] rejected ownership/generation owner=" + id + " generation=" + life);
                return;
            }
            current(p, life, session);
            if (remove && pinned(p)!=null && returnSlot(0,true,i->p.getInventory().getItem(i)==null)<0) {
                p.sendMessage("Hãy để trống một ô trong túi trước khi tháo vũ khí.");
                return;
            }
            locked(p, life, session, c -> {
                var data = current(p, life, session);
                if (slot.isWearable()) {
                    int worn=DeathDurability.Armor.index(slot);
                    java.util.function.Supplier<WeaponCustody> read=() -> {
                        current(p,life,session);
                        return PaperAssetResolver.readEquipment(p,worn,session,core.getItemRegistry());
                    };
                    var proof=read.get();
                    if (proof==null || !id.equals(proof.owner()) || proof.life()!=life || proof.epoch()!=session)
                        throw new IllegalArgumentException("Missing worn armor");
                    var item=store.registerWorn(c,data,slot,proof,read);
                    committed[0]=true;
                    if (!proof.equals(read.get())) throw new SQLException("Armor moved after commit");
                    equipment.equip(data,slot,item);
                    armorIds(id).put(slot,item.instanceId());
                    recalc(p,data,session,"armor equip");
                    return null;
                }
                int index = remove ? PaperAssetResolver.locate(p, store.saved(c, id)) : p.getInventory().getHeldItemSlot();
                var proof = PaperAssetResolver.readUnique(p, index, session, core.getItemRegistry());
                if (proof == null || !id.equals(proof.owner()) || proof.life() != life)
                    throw new IllegalArgumentException("Cần đúng một vũ khí RPG, không phải biểu tượng kỹ năng.");
                var move=planMove(p,proof,remove);
                var item = store.change(c, data, proof, () -> {
                    if (!move.intact(p)) return null;
                    current(p, life, session);
                    if (!remove && p.getInventory().getHeldItemSlot() != index) return null;
                    return PaperAssetResolver.readUnique(p, index, session, core.getItemRegistry());
                }, remove);
                committed[0] = true;
                current(p, life, session);
                active.remove(id);
                move.apply(p);
                if (remove) {
                    equipment.unequip(id, EquipmentSlot.WEAPON);
                    recalc(p, data, session, "unequip");
                } else {
                    var moved=PaperAssetResolver.readUnique(p,0,session,core.getItemRegistry());
                    if (moved==null || !moved.id().equals(proof.id()) || !moved.matches(item,session,1))
                        throw new IllegalStateException("Weapon relocation not verified");
                    activate(p,moved,item,"equip");
                }
                return null;
            });
            if (slot.isWeapon()) {
                if (!remove) p.getInventory().setHeldItemSlot(0);
                skills.rebind(p);
            }
            if (slot.isAccessory()) p.sendMessage("Đã trang bị phụ kiện. Chuyển món ra khỏi ô để tháo.");
            else if (slot.isArmor()) p.sendMessage("Đã xác nhận giáp RPG đang mặc.");
            else p.sendMessage(remove ? "Đã tháo vũ khí RPG." : "Đã trang bị vũ khí RPG.");
        } catch (SQLException | RuntimeException ex) {
            if (committed[0] || core.getDatabaseManager().requiresReconciliation()) {
                uncertain.add(id);
                if (slot.isWearable() && Bukkit.getPlayer(id)==p && epoch(id)==session
                        && core.getCharacterManager().generation(id)==life) equipment.unequip(id,slot);
                suspend(p, "uncertain");
                core.getCharacterManager().getCached(id).filter(row -> row.generation() == life && epoch(id) == session)
                        .ifPresent(row -> core.getStatManager().recalculate(row, session));
            }
            core.getLogger().warning("[Weapon] rejected " + id + " " + ex.getMessage());
            p.sendMessage("Không thể xác nhận trang bị. Kiểm tra chủ sở hữu, lớp, ô và phiên bản vật phẩm.");
        }
    }

    public void joined(Player p, long life, long session) {
        queueVisual(p);
        UUID id = p.getUniqueId();
        if (epoch(id) != session || Bukkit.getPlayer(id) != p) return;
        active.remove(id);
        requestCheck(id,life,session);
        refreshOnJoin(p,life,session);
    }

    private void refreshOnJoin(Player p,long life,long session) {
        UUID id = p.getUniqueId();
        refreshStoredLabels(p,life,session);
        try {
            if (equipment.getLoadout(id).weapon().isEmpty()) recalc(p,current(p,life,session),session,"unarmed");
            boolean hasLegacy = false;
            for (int i = 7; i < 36; i++) {
                if (PaperAssetResolver.legacy(p.getInventory().getItem(i))) { hasLegacy = true; break; }
            }
            if (!hasLegacy) return;
            locked(p, life, session, c -> {
                var data = current(p, life, session);
                for (int i = 7; i < 36; i++) {
                    ItemStack stack = p.getInventory().getItem(i);
                    if (!PaperAssetResolver.legacy(stack)) continue;
                    var proof = PaperAssetResolver.readUnique(p, i, session, core.getItemRegistry());
                    if (proof == null || !id.equals(proof.owner()) || proof.life() != life) continue;
                    var item = store.owned(c, proof);
                    current(p, life, session);
                    if (PaperAssetResolver.restoreOne(stack, proof, item, core.getItemRegistry()))
                        core.getLogger().info("[Weapon] vanilla model " + proof.id());
                }
                return null;
            });
        } catch (SQLException | RuntimeException ex) {
            suspend(p, "join rejected");
            core.getLogger().warning("[Weapon] join held " + id + " " + ex.getMessage());
        }
    }

    @Override public void begin(Operation op, String action, String request) {
        UUID id=op.owner(), tx=op.tx();
        long life=op.generation(), session=op.epoch();
        if (!Bukkit.isPrimaryThread()) throw new IllegalStateException("Expected Paper thread");
        Player p = Bukkit.getPlayer(id);
        if (p!=null && beginArmor(p,op,action,request)) return;
        WeaponCustody proof = active.get(id);
        if (core.getResourceManager().isCustodyPending(id) || p == null || proof == null || proof.life() != life || proof.epoch() != session ||
                pending.containsKey(id) || checking.containsKey(id) || writing.containsKey(id) ||
                held.contains(id) || !retained(p, proof))
            throw new IllegalStateException("Cần xác minh lại vũ khí đã trang bị.");
        var change = new WeaponCustody.Change(tx, action, request, proof);
        if (!change.validRequest()) throw new IllegalArgumentException("Vật phẩm đã thay đổi.");
        var entry = new Pending(op,change);
        pending.put(id,entry);
        try {
            suspend(p, "mutation");
        } catch (RuntimeException failure) {
            if (pending.get(id)==entry) pending.remove(id,entry);
            throw failure;
        }
    }

    private boolean beginArmor(Player p, Operation op,String action,String request) {
        UUID id=op.owner();
        if (request==null) return false;
        for (var e:equipment.getLoadout(id).slots().entrySet()) {
            var slot=e.getKey();
            var item=e.getValue();
            if (!slot.isWearable() || !request.startsWith(item.instanceId()+"/")) continue;
            if (pending.containsKey(id) || checking.containsKey(id) || writing.containsKey(id)
                    || held.contains(id) || uncertain.contains(id) || core.getResourceManager().isCustodyPending(id))
                throw new IllegalStateException("Trang bị đang chờ đối soát.");
            var character=current(p,op.generation(),op.epoch());
            var live=PaperAssetResolver.readEquipment(p,DeathDurability.Armor.index(slot),op.epoch(),core.getItemRegistry());
            if (live==null || !live.matchesEquipment(item,op.epoch(),1) || !id.equals(live.owner())
                    || live.life()!=op.generation()) throw new IllegalStateException("Cần xác minh lại trang bị.");
            var change=new WeaponCustody.Change(op.tx(),action,request,live);
            DeathDurability.ArmorTicket ticket;
            try {
                ticket=locked(p,op.generation(),op.epoch(),c -> {
                    var proof=deathStore.captureArmor(c,slot,change,live,op.epoch(),1);
                    if (!item.equals(core.getTransactionCoordinator().itemRepository().findById(c,live.id()).orElseThrow()))
                        throw new SQLException("Stale armor");
                    return proof;
                });
            } catch (SQLException failure) {
                throw new IllegalStateException("Không xác minh được lịch sử giáp.",failure);
            }
            armorIds(id);
            var entry=new Pending(op,change,new Worn(slot,item,ticket));
            pending.put(id,entry);
            try {
                // Cache only. Keep the saved slot and original claim evidence, defer HP synchronization.
                equipment.unequip(id,slot);
                recalc(p,character,op.epoch(),"armor pending");
            } catch (RuntimeException error) {
                pending.remove(id,entry);
                afterInventory(p);
                throw error;
            }
            return true;
        }
        return false;
    }

    private void finishArmor(Player p,Pending entry,TransactionCoordinator.TxOutcome outcome,Throwable error) {
        var op=entry.op();
        var id=op.owner();
        var worn=entry.armor();
        var before=entry.change().before();
        if (ambiguous(op.tx(),outcome,error)) {
            uncertain.add(id);
            core.getLogger().warning("[Armor] uncertain " + op.tx());
            return;
        }
        try {
            var character=current(p,op.generation(),op.epoch());
            var verified=locked(p,op.generation(),op.epoch(),c -> {
                var live=PaperAssetResolver.readEquipment(p,before.slot(),op.epoch(),core.getItemRegistry());
                if (!before.equals(live)) throw new SQLException("Armor custody changed");
                if (!outcome.isCommitted()) {
                    if (outcome.updatedItem()!=null || core.getTransactionCoordinator().ledger().findByTxId(c,op.tx()).isPresent())
                        throw new SQLException("Unconfirmed rollback");
                    var original=deathStore.armorPlan(c,worn.slot(),live);
                    if (original.advance() || !worn.original().equals(original.target())) throw new SQLException("Armor changed");
                    return original;
                }
                var plan=deathStore.verifyArmorMutation(c,worn.ticket(),outcome,live,epoch(id),1);
                advanceArmor(p,plan);
                var after=PaperAssetResolver.readEquipment(p,before.slot(),op.epoch(),core.getItemRegistry());
                deathStore.recheckArmorMutation(c,worn.ticket(),outcome,plan,after,epoch(id),1);
                return plan;
            });
            current(p,op.generation(),op.epoch());
            refreshLabel(p,verified.after(),verified.target());
            equipment.equip(character,worn.slot(),verified.target());
            recalc(p,character,op.epoch(),"armor verified");
        } catch (RuntimeException | SQLException failure) {
            equipment.unequip(id,worn.slot());
            core.getLogger().warning("[Armor] held "+op.tx()+" "+failure.getMessage());
            afterInventory(p);
        }
    }

    @Override public void finish(Operation op, TransactionCoordinator.TxOutcome outcome, Throwable error) {
        if (core.isEnabled()) Bukkit.getScheduler().runTask(core, () -> reconcile(op, outcome, error));
    }

    static boolean ambiguous(UUID tx, TransactionCoordinator.TxOutcome outcome, Throwable error) {
        return error != null || outcome == null || !tx.equals(outcome.txId()) ||
                outcome.status() == TransactionCoordinator.TxStatus.DATABASE_ERROR;
    }

    // Main thread only. A late notification must not consume another mutation or restore custody.
    // Main-thread only. Even identical operation fields do not grant ownership of a newer begin.
    static WeaponCustody.Change takePending(Map<UUID,Pending> pending, Operation op,
                                            long generation, long session) {
        var entry = pending.get(op.owner());
        if (entry == null || entry.op() != op || op.generation() != generation || op.epoch() != session)
            return null;
        return pending.remove(op.owner(),entry) ? entry.change() : null;
    }

    private void reconcile(Operation op, TransactionCoordinator.TxOutcome outcome, Throwable error) {
        UUID tx=op.tx(), id=op.owner();
        Player p = Bukkit.getPlayer(id);
        if (!core.isEnabled() || p == null || !p.isOnline()) return;
        var entry=pending.get(id);
        var change = takePending(pending,op,core.getCharacterManager().generation(id),epoch(id));
        if (change == null) return;
        if (entry.armor()!=null) {
            finishArmor(p,entry,outcome,error);
            return;
        }
        var before = change.before();
        if (!retained(p,before)) return;
        if (ambiguous(tx, outcome, error)) {
            uncertain.add(id);
            core.getLogger().warning("[Weapon] uncertain " + tx);
            return;
        }
        try {
            locked(p, before.life(), before.epoch(), c -> {
                var data = current(p, before.life(), before.epoch());
                if (!before.id().equals(store.saved(c, id))) throw new SQLException("Retired slot");
                var coordinator = core.getTransactionCoordinator();
                var receipt = coordinator.ledger().findByTxId(c, tx).orElse(null);
                if (!outcome.isCommitted()) {
                    if (receipt == null && outcome.updatedItem() == null)
                        activate(p, before, store.eligible(c, before, data), "unchanged");
                    return null;
                }
                var live = PaperAssetResolver.readUnique(p, before.slot(), before.epoch(), core.getItemRegistry());
                var target = coordinator.itemRepository().findById(c, before.id()).orElseThrow();
                if (outcome.status() != TransactionCoordinator.TxStatus.COMMITTED_DELIVERED ||
                        !change.permits(receipt, live, target, epoch(id), 1) ||
                        !target.equals(outcome.updatedItem()) || !receipt.payloadJson().equals(outcome.payloadJson()))
                    throw new SQLException("Unproven revision transition");
                var after = new WeaponCustody(id, before.life(), before.epoch(), before.slot(),
                        before.id(), before.template(), target.revision());
                if (!target.equals(store.eligible(c, after, data)) || !retained(p, before))
                    throw new SQLException("Lost physical custody");
                ItemStack stack = p.getInventory().getItem(before.slot());
                PaperAssetResolver.advanceRevision(stack, before, target.revision());
                if (!retained(p, after) || !target.equals(store.eligible(c, after, data)))
                    throw new SQLException("Revision not reconciled");
                activate(p, after, target, "revision");
                return null;
            });
        } catch (SQLException | RuntimeException ex) {
            suspend(p, "unreconciled");
            core.getLogger().warning("[Weapon] held " + tx + " " + ex.getMessage());
        }
    }

    private boolean changingArmor(Player p) {
        var id=p.getUniqueId();
        var entry=pending.get(id);
        return entry!=null && entry.armor()!=null && Bukkit.getPlayer(id)==p && epoch(id)==entry.op().epoch()
                && core.getCharacterManager().generation(id)==entry.op().generation();
    }

    @EventHandler(priority=EventPriority.HIGHEST)
    public void armorSwap(PlayerInteractEvent e) {
        if (e.getAction().isRightClick() && e.hasItem() && changingArmor(e.getPlayer())
                && e.getItem().getType().getEquipmentSlot().isArmor())
            e.setUseItemInHand(Event.Result.DENY);
    }

    private WeaponCustody bound(Player p) {
        UUID id=p.getUniqueId();
        if (Bukkit.getPlayer(id)!=p) return null;
        var entry = pending.get(id);
        var proof = entry==null || entry.armor()!=null ? active.get(id) : entry.change().before();
        return proof!=null && proof.epoch()==epoch(id) && proof.life()==core.getCharacterManager().generation(id)
                ? proof : null;
    }

    private void revoke(Player p, String why) {
        UUID id=p.getUniqueId();
        if (Bukkit.getPlayer(id)!=p) return;
        var entry = pending.get(id);
        if (entry!=null && entry.armor()==null && takePending(pending,entry.op(),core.getCharacterManager().generation(id),epoch(id))==null)
            return;
        suspend(p, why);
    }

    public void beforeDurability(com.ashenrealms.rpg.combat.SessionKey key) {
        if (!Bukkit.isPrimaryThread() || epoch(key.uuid()) != key.sessionEpoch())
            throw new IllegalStateException("Stale durability writer");
        Player p = Bukkit.getPlayer(key.uuid());
        if (p != null) revoke(p, "durability");
    }

    public void quit(UUID id, long session) {
        waiting.computeIfPresent(id,(u,j) -> j.token().session()==session ? null : j);
        window.retire(new com.ashenrealms.rpg.combat.SessionKey(id,session));
        if (epoch(id) == session) {
            writing.remove(id);
            armorSlots.remove(id);
            unarmed.remove(id);
            checking.remove(id);
            held.remove(id);
        }
        active.computeIfPresent(id, (u,v) -> v.epoch() == session ? null : v);
        pending.computeIfPresent(id, (u,v) -> v.op().epoch() == session ? null : v);
    }

    private boolean accessoryInFlight(Player p) {
        var operation = pending.get(p.getUniqueId());
        return operation != null && operation.armor() != null && operation.armor().slot().isAccessory();
    }

    @EventHandler(priority=EventPriority.HIGHEST, ignoreCancelled=true)
    public void click(InventoryClickEvent e) {
        if (!(e.getWhoClicked() instanceof Player p)) return;
        if (changingArmor(p) && (accessoryInFlight(p) || e.getSlotType()==InventoryType.SlotType.ARMOR
                || e.isShiftClick() || e.getClick()==ClickType.CREATIVE)) {
            e.setCancelled(true);
            return;
        }
        var b = bound(p);
        if (b == null) return;
        if (PaperAssetResolver.isId(e.getCurrentItem(), b.id()) || PaperAssetResolver.isId(e.getCursor(), b.id())
                || e.getHotbarButton() == b.slot() || e.getAction() == InventoryAction.COLLECT_TO_CURSOR
                || e.getClick() == ClickType.CREATIVE) e.setCancelled(true);
    }

    @EventHandler(priority=EventPriority.HIGHEST, ignoreCancelled=true)
    public void drag(InventoryDragEvent e) {
        if (!(e.getWhoClicked() instanceof Player p)) return;
        if (changingArmor(p) && (accessoryInFlight(p) || e.getRawSlots().stream().anyMatch(i ->
                e.getView().getSlotType(i)==InventoryType.SlotType.ARMOR))) {
            e.setCancelled(true);
            return;
        }
        var b = bound(p);
        if (b != null && (PaperAssetResolver.isId(e.getOldCursor(), b.id()) ||
                e.getRawSlots().stream().anyMatch(i -> PaperAssetResolver.isId(e.getView().getItem(i), b.id()))))
            e.setCancelled(true);
    }

    @EventHandler(priority=EventPriority.HIGHEST, ignoreCancelled=true)
    public void drop(PlayerDropItemEvent e) {
        var b = bound(e.getPlayer());
        if (b != null && PaperAssetResolver.isId(e.getItemDrop().getItemStack(), b.id())) e.setCancelled(true);
    }

    @EventHandler(priority=EventPriority.HIGHEST, ignoreCancelled=true)
    public void swap(PlayerSwapHandItemsEvent e) {
        var b = bound(e.getPlayer());
        if (b != null && (PaperAssetResolver.isId(e.getMainHandItem(), b.id()) ||
                PaperAssetResolver.isId(e.getOffHandItem(), b.id()))) e.setCancelled(true);
    }

    @EventHandler(ignoreCancelled=true) public void frame(PlayerInteractEntityEvent e) {
        Player p = e.getPlayer();
        var b = bound(p);
        if (b != null && PaperAssetResolver.isId(p.getInventory().getItem(e.getHand()), b.id()) &&
                (e.getRightClicked() instanceof ItemFrame || e.getRightClicked() instanceof ArmorStand))
            e.setCancelled(true);
    }
    @EventHandler(ignoreCancelled=true) public void stand(PlayerArmorStandManipulateEvent e) { frame(e); }
    @EventHandler(ignoreCancelled=true) public void display(PlayerInteractAtEntityEvent e) { frame(e); }

    // Remember only identities while drops are out of custody. Never retain a stack or
    // reconstruct it from SQLite. All access to this map is on the Paper thread.
    private final Map<UUID,EnumMap<EquipmentSlot,UUID>> armorSlots = new HashMap<>();

    private Map<EquipmentSlot,UUID> armorIds(UUID owner) {
        var slots = armorSlots.computeIfAbsent(owner,k -> new EnumMap<>(EquipmentSlot.class));
        equipment.getLoadout(owner).slots().forEach((slot,item) -> {
            if (slot.isWearable()) slots.put(slot,item.instanceId());
        });
        return slots;
    }

    private List<DeathDurability.Armor> wornAtClaim(Player p,long life,long session) {
        var result = new ArrayList<DeathDurability.Armor>();
        var owner = p.getUniqueId();
        var saved=new EnumMap<EquipmentSlot,ItemInstance>(EquipmentSlot.class);
        saved.putAll(equipment.getLoadout(owner).slots());
        var operation=pending.get(owner);
        if (operation!=null && operation.armor()!=null && operation.op().generation()==life
                && operation.op().epoch()==session)
            saved.putIfAbsent(operation.armor().slot(),operation.armor().original());
        for (var e : saved.entrySet()) {
            if (!e.getKey().isWearable()) continue;
            try {
                var live = PaperAssetResolver.readEquipment(p,DeathDurability.Armor.index(e.getKey()),
                        session,core.getItemRegistry());
                var item = e.getValue();
                if (live!=null && owner.equals(live.owner()) && life==live.life()
                        && live.matchesEquipment(item,session,1)
                        && core.getItemRegistry().requireTemplate(live.template()).slot()==e.getKey())
                    result.add(new DeathDurability.Armor(e.getKey(),live,item.durability().current()));
                else core.getLogger().warning("[Death] unconfirmed armor " + e.getKey());
            } catch (RuntimeException invalid) {
                core.getLogger().warning("[Death] invalid armor " + e.getKey());
            }
        }
        return result;
    }

    // The caller supplies a plan validated by DeathDurability. Never skip an intermediate PDC revision.
    static void applyArmorSteps(DeathDurability.Plan plan, java.util.function.Supplier<WeaponCustody> read,
                                java.util.function.Consumer<WeaponCustody> advance) throws SQLException {
        var live=plan.before();
        long count=(long)plan.after().revision()-live.revision();
        var expected=new WeaponCustody(live.owner(),live.life(),live.epoch(),live.slot(),live.id(),live.template(),
                plan.after().revision());
        if (!plan.after().equals(expected) || !expected.matchesEquipment(plan.target(),live.epoch(),1)
                || count<1 || count>2 || (count==2 && plan.claim()==null)
                || !live.equals(read.get())) throw new SQLException("Invalid armor transition");
        for (int i=0;i<count;i++) {
            advance.accept(live);
            live=new WeaponCustody(live.owner(),live.life(),live.epoch(),live.slot(),live.id(),live.template(),
                    Math.incrementExact(live.revision()));
            if (!live.equals(read.get())) throw new SQLException("Armor moved during CAS");
        }
        if (!live.equals(plan.after())) throw new SQLException("Unexpected armor target");
    }

    private void advanceArmor(Player p, DeathDurability.Plan plan) throws SQLException {
        var before=plan.before();
        applyArmorSteps(plan,()->{
            current(p,before.life(),before.epoch());
            return PaperAssetResolver.readEquipment(p,before.slot(),before.epoch(),core.getItemRegistry());
        }, live->PaperAssetResolver.advanceRevision(p.getInventory().getItem(live.slot()),live,live.revision()+1));
    }

    static boolean needsCustody(EquipmentLoadout loadout) {
        return loadout.weapon().isPresent() || loadout.slots().keySet().stream().anyMatch(EquipmentSlot::isWearable);
    }

    private boolean reconcileArmor(Player p,long life,long session,boolean joining) {
        UUID id = p.getUniqueId();
        var slots = armorIds(id);
        if (slots.isEmpty()) return true;
        var before = equipment.getLoadout(id);
        try {
            locked(p,life,session,c -> {
                var character = current(p,life,session);
                for (var e : slots.entrySet()) {
                    var slot = e.getKey();
                    int worn = DeathDurability.Armor.index(slot);
                    int index = PaperAssetResolver.isId(p.getInventory().getItem(worn),e.getValue())
                            ? worn : PaperAssetResolver.locate(p,e.getValue());
                    var live = PaperAssetResolver.readEquipment(p,index,session,core.getItemRegistry());
                    if (live==null || !id.equals(live.owner()) || life!=live.life() || !e.getValue().equals(live.id())) {
                        if (joining && PaperAssetResolver.isId(p.getInventory().getItem(worn),e.getValue()))
                            throw new SQLException("Ambiguous worn armor");
                        if (before.get(slot).isPresent()) equipment.unequip(id,slot);
                        continue;
                    }
                    boolean admission=joining && index==worn;
                    var plan=admission ? deathStore.wornJoinPlan(c,slot,live,session,1)
                            : deathStore.armorPlan(c,slot,live);
                    equipment.validateEquip(character,slot,plan.target());
                    current(p,life,session);
                    if (plan.advance()) {
                        advanceArmor(p,plan);
                        core.getLogger().info("[Armor] CAS " + slot + " " + live.id() + " " +
                                live.revision() + " -> " + plan.after().revision() + " claim=" + plan.claim());
                    }
                    var after=PaperAssetResolver.readEquipment(p,index,session,core.getItemRegistry());
                    if (!plan.after().equals(after)) throw new SQLException("Armor moved");
                    if (admission && plan.advance()) {
                        current(p,life,session);
                        deathStore.recheckWornJoin(c,slot,after,epoch(id),1,plan);
                    }
                    refreshLabel(p,plan.after(),plan.target());
                    if (index!=worn) {
                        if (before.get(slot).isPresent()) equipment.unequip(id,slot);
                    } else if (!plan.target().equals(before.get(slot).orElse(null))) {
                        equipment.equip(character,slot,plan.target());
                    }
                }
                return null;
            });
        } catch (RuntimeException | SQLException problem) {
            for (var slot : slots.keySet()) equipment.unequip(id,slot);
            core.getLogger().warning("[Armor] reconciliation held " + id + " " + problem);
            if (joining) return false;
        }
        if (!joining && !before.equals(equipment.getLoadout(id)))
            recalc(p,current(p,life,session),session,"armor reconciliation");
        return true;
    }

    private final DeathWindow window = new DeathWindow();
    private final Map<UUID,UUID> checking = new HashMap<>();
    private final Map<UUID,UUID> writing = new HashMap<>();
    private final Set<UUID> held = new HashSet<>();
    private final DeathDurability deathStore;

    void discardCapture(com.ashenrealms.rpg.combat.SessionKey key) { window.discard(key); }

    void captureAtDeathClaim(Player p, DeathOperation op) {
        UUID id = p.getUniqueId();
        long life = core.getCharacterManager().generation(id), session = epoch(id);
        if (session <= 0 || life <= 0 || Bukkit.getPlayer(id) != p) {
            core.getLogger().warning("[Death] unbound character, no generation assigned");
            return;
        }
        ItemInstance saved = equipment.getLoadout(id).weapon().orElse(null);
        WeaponCustody proof = null;
        var state = DeathDurability.State.UNPROVEN;
        var mutation=pending.get(id);
        if ((mutation!=null && mutation.armor()==null) || writing.containsKey(id)) {
            state = DeathDurability.State.MUTATION_PENDING;
        } else if (saved == null) {
            state = DeathDurability.State.NO_WEAPON;
        } else if (!uncertain.contains(id) && !core.getDatabaseManager().requiresReconciliation()) {
            try {
                int slot = PaperAssetResolver.locate(p,saved.instanceId());
                var live = PaperAssetResolver.readUnique(p,slot,session,core.getItemRegistry());
                if (live != null && live.matches(saved,session,1) && id.equals(live.owner()) &&
                        life == live.life() && (saved.isBroken() || live.equals(active.get(id)))) {
                    proof = live;
                    state = saved.isBroken() ? DeathDurability.State.BROKEN : DeathDurability.State.EFFECTIVE;
                }
            } catch (RuntimeException invalid) {
                core.getLogger().warning("[Death] malformed custody evidence");
            }
        }
        var cause = p.getLastDamageCause();
        var entry = pending.get(id);
        var interrupted = entry!=null && entry.armor()==null && entry.op().epoch()==session && entry.op().generation()==life
                ? entry.change() : null;
        window.captureAtDeathClaim(new DeathDurability.Snapshot(id, life, session, op.token,
                p.getWorld().getUID(), cause == null ? "UNKNOWN" : cause.getCause().name(), op.routed,
                false, state, proof, proof == null ? -1 : saved.durability().current())
                .captureUpgrade(interrupted,saved).withArmor(wornAtClaim(p,life,session)));
    }

    void death(PlayerDeathEvent e, DeathOperation op) {
        Player p = e.getEntity();
        UUID id = p.getUniqueId();
        if (Bukkit.getPlayer(id) != p) return;
        var key = core.getCombat().key(p);
        boolean managed = core.getCombat().managed(p.getWorld());
        var snapshot = window.confirm(key,p.getWorld().getUID(),managed,e.isCancelled(),e.getKeepInventory());
        if (e.isCancelled()) return;
        if (snapshot == null || !op.token.equals(snapshot.token()) ||
                !op.matches(key,snapshot.generation(),snapshot.world())) {
            held.add(id);
            revoke(p,"unconfirmed death");
            core.getLogger().warning("[Death] missing matching snapshot " + op.token);
            return;
        }
        checking.remove(id);
        var operation=pending.get(id);
        DeathDurability.ArmorTicket ticket=null;
        if (operation!=null && operation.armor()!=null && operation.op().epoch()==snapshot.epoch()
                && operation.op().generation()==snapshot.generation() && pending.remove(id,operation)) {
            if (snapshot.pieces().stream().anyMatch(a->a.proof().equals(operation.change().before())))
                ticket=operation.armor().ticket();
            else core.getLogger().warning("[Armor] missing physical claim "+operation.op().tx());
        }
        revoke(p,"death");
        writing.put(id,snapshot.token());
        deathStore.submitConfirmed(snapshot,op.exempt,core.getCharacterManager(),ticket).whenComplete((receipt,error) -> onMain(() -> {
            if (epoch(id) != snapshot.epoch() || core.getCharacterManager().generation(id) != snapshot.generation()
                    || !writing.remove(id,snapshot.token())) return;
            boolean confirmed = error == null && receipt != null && snapshot.equals(receipt.snapshot());
            if (confirmed) core.getCombat().life().settle(key,op.claim,true);
            if (!confirmed) {
                held.add(id);
                core.getLogger().warning("[Death] reconciliation required " + snapshot.token() + " " + error);
                return;
            }
            core.getLogger().info("[Death] " + snapshot.token() + " sequence=" + receipt.deathId()
                    + " state=" + snapshot.state());
            requestCheck(id,snapshot.generation(),snapshot.epoch());
        }));
    }

    private void onMain(Runnable work) {
        if (core.isEnabled()) Bukkit.getScheduler().runTask(core, work);
    }

    void respawn(com.destroystokyo.paper.event.player.PlayerPostRespawnEvent e) {
        var p = e.getPlayer();
        if (Bukkit.getPlayer(p.getUniqueId()) != p) return;
        window.retire(core.getCombat().key(p));
        afterInventory(p);
    }

    @EventHandler(priority=EventPriority.MONITOR, ignoreCancelled=true)
    public void pickup(EntityPickupItemEvent e) {
        if (!(e.getEntity() instanceof Player p)) return;
        var saved = equipment.getLoadout(p.getUniqueId()).weapon().orElse(null);
        if ((saved != null && PaperAssetResolver.isId(e.getItem().getItemStack(),saved.instanceId()))
                || armorIds(p.getUniqueId()).values().stream().anyMatch(i -> PaperAssetResolver.isId(e.getItem().getItemStack(),i)))
            afterPickup(p);
    }

    // Main thread only. Keep the original admission, including its original deadline.
    private final Map<UUID,Join> waiting = new HashMap<>();
    // This exception only permits remaining OFF while the exact saved instance is absent.
    record Dropped(long session,ItemInstance item) {}
    private final Map<UUID,Dropped> unarmed=new HashMap<>();

    private void afterPickup(Player p) {
        UUID id=p.getUniqueId();
        long session=epoch(id), life=core.getCharacterManager().generation(id);
        Join captured=waiting.get(id);
        onMain(() -> {
            if (Bukkit.getPlayer(id)!=p || epoch(id)!=session
                    || core.getCharacterManager().generation(id)!=life) return;
            if (captured==null) {
                requestCheck(id,life,session);
            } else if (captured.canResume(waiting.get(id),id,life,session,checking.containsKey(id))) {
                requestCheck(id,life,session,captured);
            }
        });
    }

    private void afterInventory(Player p) {
        UUID id = p.getUniqueId();
        long session = epoch(id), life = core.getCharacterManager().generation(id);
        onMain(() -> requestCheck(id,life,session));
    }

    record Join(ResourceManager.Custody token, java.util.function.BooleanSupplier valid,
                Runnable admit, Runnable deny) {
        boolean canResume(Join current,UUID owner,long life,long session,boolean checking) {
            return this==current && !checking && token.owner().equals(owner)
                    && token.generation()==life && token.session()==session && valid.getAsBoolean();
        }
    }
    private record Verified(DeathDurability.Plan plan, ResourceManager.Deferred resources) {}

    public void verifyJoin(ResourceManager.Custody token, java.util.function.BooleanSupplier valid,
                           Runnable admit, Runnable deny) {
        if (!valid.getAsBoolean()) return;
        active.remove(token.owner());
        unarmed.remove(token.owner());
        Join join=new Join(token,valid,admit,deny);
        waiting.put(token.owner(),join);
        requestCheck(token.owner(),token.generation(),token.session(),join);
    }

    private void requestCheck(UUID id, long life, long session) {
        if (!core.getResourceManager().isCustodyPending(id)) requestCheck(id,life,session,null);
    }

    private void requestCheck(UUID id, long life, long session, Join join) {
        if (session <= 0 || life <= 0 || epoch(id) != session || writing.containsKey(id)
                || uncertain.contains(id) || pending.containsKey(id)
                || core.getCharacterManager().generation(id) != life) return;
        Player p = Bukkit.getPlayer(id);
        if (p == null || p.isDead()) return;
        if (join!=null) {
            if (!join.canResume(waiting.get(id),id,life,session,checking.containsKey(id))) return;
            var expected=new HashSet<>(armorIds(id).values());
            equipment.getLoadout(id).weapon().ifPresent(w -> expected.add(w.instanceId()));
            try {
                PaperAssetResolver.stagePickup(p,id,life,session,core.getItemRegistry(),expected);
            } catch (RuntimeException invalid) {
                waiting.remove(id,join);
                join.deny().run();
                return;
            }
        }
        if (join==null) reconcileArmor(p,life,session,false);
        if (active.containsKey(id)) return;
        var saved = equipment.getLoadout(id).weapon().orElse(null);
        if (saved == null) {
            if (join!=null) verifyUnarmed(p,id,life,session,join,null);
            return;
        }
        if (join!=null || new Dropped(session,saved).equals(unarmed.get(id))) {
            try {
                if (PaperAssetResolver.absentFromView(p,saved.instanceId())) {
                    if (join!=null) verifyUnarmed(p,id,life,session,join,saved);
                    return;
                }
            } catch (RuntimeException invalid) {
                held.add(id);
                return;
            }
        }
        UUID ticket = UUID.randomUUID();
        checking.put(id,ticket);
        try {
            var live = PaperAssetResolver.readUnique(p,PaperAssetResolver.locate(p,saved.instanceId()),
                    session,core.getItemRegistry());
            if (live == null || !live.owner().equals(id) || live.life() != life || !live.id().equals(saved.instanceId()))
                throw new IllegalStateException("Missing or ambiguous weapon");
            verifyAsync(ticket,live,null,join);
        } catch (RuntimeException invalid) {
            checking.remove(id,ticket);
            held.add(id);
        }
    }

    // A missing stack alone never proves an OFF transition. Keep the original join deadline.
    private void verifyUnarmed(Player p,UUID id,long life,long session,Join join,ItemInstance missing) {
        var ticket=UUID.randomUUID();
        checking.put(id,ticket);
        var resources=core.getResourceManager();
        core.getDatabaseManager().forGeneration(id,life,c -> {
            if (missing!=null && !deathStore.allowsUnarmedJoin(c,id,life,missing)) return null;
            return resources.readCustody(c,join.token());
        })
                .whenComplete((raw,error)->onMain(()->{
            if (checking.get(id)!=ticket || waiting.get(id)!=join || session!=epoch(id)
                    || core.getCharacterManager().generation(id)!=life) return;
            boolean resume=false;
            try {
                if (error!=null || !join.valid().getAsBoolean() || pending.containsKey(id)
                        || writing.containsKey(id) || uncertain.contains(id) || active.containsKey(id)
                        || Bukkit.getPlayer(id)!=p || p.isDead() || core.getDatabaseManager().requiresReconciliation())
                    throw new IllegalStateException("Unverified armor admission",error);
                if (missing!=null && !PaperAssetResolver.absentFromView(p,missing.instanceId())) {
                    checking.remove(id,ticket);
                    resume=true;
                    requestCheck(id,life,session,join);
                    return;
                }
                if (missing!=null && raw==null) {
                    resume=true; // No qualifying receipt. Wait for a real pickup or the original timeout.
                    return;
                }
                if (!reconcileArmor(p,life,session,true)) throw new IllegalStateException("Unverified armor");
                var data=current(p,life,session);
                var loadout=equipment.getLoadout(id);
                if (!Objects.equals(missing,loadout.weapon().orElse(null)) || (missing!=null
                        && !PaperAssetResolver.absentFromView(p,missing.instanceId())))
                    throw new IllegalStateException("Weapon changed");
                var stats=equipment.previewWithLoadout(data,missing==null ? loadout :
                        loadout.withUnequipped(EquipmentSlot.WEAPON),core.getStatManager());
                if (!join.valid().getAsBoolean() || !resources.completeCustody(raw,session,stats))
                    throw new IllegalStateException("Retired armor admission");
                if (missing!=null) {
                    unarmed.put(id,new Dropped(session,missing));
                    // previewWithLoadout only computed resource limits. Publish the session snapshot
                    // through the live weapon gate (still OFF) before completeAliveJoin.
                    recalc(p,data,session,"unarmed after death drop");
                    p.sendMessage("§eVũ khí không có trong túi sau khi tử trận. Bạn đang vào tay không. Nhặt lại đúng món để đối soát.");
                }
                held.remove(id);
                refreshOnJoin(p,life,session);
                join.admit().run();
            } catch (RuntimeException invalid) {
                core.getLogger().warning("[Armor] admission held "+id+" "+invalid);
                if (waiting.get(id)==join) join.deny().run();
            } finally {
                checking.remove(id,ticket);
                if (!resume) waiting.remove(id,join);
            }
        }));
    }

    /** Phase one admits only an exact transition. Phase two re-reads SQLite after the main-thread CAS. */
    private void verifyAsync(UUID ticket, WeaponCustody live, DeathDurability.Plan prior, Join join) {
        UUID id = live.owner();
        core.getDatabaseManager().forGeneration(id,live.life(), c -> {
            var plan = prior == null ? deathStore.plan(c,live) : deathStore.recheck(c,live,prior);
            if (!plan.target().isBroken()) {
                var row = core.getTransactionCoordinator().characterRepository().findByUuid(c,id).orElseThrow();
                equipment.validateEquip(row,EquipmentSlot.WEAPON,plan.target());
            }
            return new Verified(plan, join != null && prior != null
                    ? core.getResourceManager().readCustody(c,join.token()) : null);
        }).whenComplete((verified,error) -> onMain(() -> {
            if (ticket != checking.get(id) || epoch(id) != live.epoch()
                    || core.getCharacterManager().generation(id) != live.life()
                    || join != null && !join.valid().getAsBoolean()) return;
            Player p = Bukkit.getPlayer(id);
            try {
                if (error != null || p == null || writing.containsKey(id) || pending.containsKey(id) ||
                        uncertain.contains(id) || !retained(p,live)) throw new IllegalStateException("Custody held",error);
                var plan = verified.plan();
                if (prior == null) {
                    if (plan.advance()) {
                        PaperAssetResolver.advanceRevision(p.getInventory().getItem(live.slot()),live,
                                plan.after().revision());
                    }
                    if (!retained(p,plan.after())) throw new IllegalStateException("PDC changed");
                    verifyAsync(ticket,plan.after(),plan,join);
                    return;
                }
                var data = current(p,live.life(),live.epoch());
                var item = plan.target();
                equipment.syncUpdatedItemInLoadout(id,item);
                if (!item.equals(equipment.getLoadout(id).weapon().orElse(null)))
                    throw new IllegalStateException("Saved weapon changed");
                if (join != null) {
                    if (!reconcileArmor(p,live.life(),live.epoch(),true))
                        throw new IllegalStateException("Unverified armor admission");
                    var loadout = equipment.getLoadout(id);
                    var stats = equipment.previewWithLoadout(data, item.isBroken()
                            ? loadout.withUnequipped(EquipmentSlot.WEAPON) : loadout,core.getStatManager());
                    if (!join.valid().getAsBoolean() || !retained(p,live) ||
                            !core.getResourceManager().completeCustody(verified.resources(),epoch(id),stats))
                        throw new IllegalStateException("Retired resource admission");
                }
                if (item.isBroken()) {
                    recalc(p,data,live.epoch(),"broken");
                    refreshLabel(p,live,item);
                } else activate(p,recoveredButton(p,live,prior),item,"verified saved weapon");
                held.remove(id);
                if (join != null) {
                    waiting.remove(id,join);
                    refreshOnJoin(p,live.life(),live.epoch());
                    join.admit().run();
                    // An armor pickup may have landed between the two asynchronous reads.
                    if (!item.isBroken() && !armorIds(id).isEmpty()) afterInventory(p);
                }
                checking.remove(id,ticket);
            } catch (RuntimeException invalid) {
                if (checking.remove(id,ticket)) {
                    held.add(id);
                    if (join != null) {
                        waiting.remove(id,join);
                        join.deny().run();
                    }
                    if (p != null && epoch(id) == live.epoch()) suspend(p,"death held");
                    core.getLogger().warning("[Death] " + id + " " + invalid);
                }
            }
        }));
    }


    // Only the local Regalia trial owns this namespace. No equipment or stat decisions
    // depend on it. A shared real stack must also be visible to a declining viewer.
    private final Set<Player> visualQueue=Collections.newSetFromMap(new IdentityHashMap<>());

    private boolean regaliaEnabled() {
        return core.getAppearance()!=null && core.getAppearance().regaliaUrl()!=null;
    }

    static String wardrobe(EquipmentSlot slot,String template,com.ashenrealms.rpg.race.Race race,
                           com.ashenrealms.rpg.classes.PlayerClass role,Tier tier) {
        if (slot==null || !slot.isArmor() || role==null || race==null || tier==null ||
                !("armor_ashen_"+slot.name().toLowerCase(Locale.ROOT)).equals(template)) return null;
        return "sentinel/"+race.getId()+"_"+role.getId()+"_t"+tier.getValue();
    }

    static String verifiedLayer(EquipmentSlot slot, com.ashenrealms.rpg.character.IdentitySnapshot snapshot,
                                ItemInstance item,WeaponCustody live) {
        if (snapshot==null || snapshot.gender()==null || item==null || live==null || !slot.isArmor()
                || !snapshot.id().equals(live.owner()) || item.generation()!=snapshot.generation()
                || live.slot()!=DeathDurability.Armor.index(slot)
                || !live.matchesEquipment(item,snapshot.epoch(),1)) return null;
        return wardrobe(slot,item.templateId(),snapshot.race(),snapshot.playerClass(),item.tier());
    }

    public void identityChanged(Player p) { queueVisual(p); }

    private void queueVisual(Player p) {
        if (!regaliaEnabled() || !core.isEnabled() || !core.authenticated(p) || !visualQueue.add(p)) return;
        Bukkit.getScheduler().runTask(core,()->{
            visualQueue.remove(p);
            if (Bukkit.getPlayer(p.getUniqueId())==p && p.isOnline() && !p.isDead() && core.authenticated(p))
                renderArmor(p,regaliaEnabled());
        });
    }

    @EventHandler(priority=EventPriority.MONITOR,ignoreCancelled=true)
    public void tracking(io.papermc.paper.event.player.PlayerTrackEntityEvent event) {
        if (event.getEntity() instanceof Player wearer) queueVisual(wearer);
    }

    @EventHandler(priority=EventPriority.MONITOR)
    public void gearChanged(io.papermc.paper.event.entity.EntityEquipmentChangedEvent event) {
        if (event.getEntity() instanceof Player wearer && regaliaEnabled()
                && event.getEquipmentChanges().keySet().stream().anyMatch(RegaliaViews::armor))
            queueVisual(wearer);
    }

    @EventHandler(priority=EventPriority.MONITOR)
    public void viewerAdded(PlayerJoinEvent event) {
        if(!core.guardedLogin())admitViewer(event.getPlayer());
    }
    public void admitViewer(Player p) {
        if(!core.authenticated(p))return;
        // A saved stack may have outlived an interrupted session, or the local pack
        // may have been removed. Only retire our own layer on tagged Sentinel armor.
        for (int i=0;i<p.getInventory().getSize();i++) {
            var stack=p.getInventory().getItem(i);
            if (hasLayer(stack)) changeLayer(stack,null);
        }
        queueVisual(p);
    }

    @EventHandler(priority=EventPriority.MONITOR)
    public void viewerPack(PlayerResourcePackStatusEvent event) {
        if (!regaliaEnabled() || !RoyalUi.REGALIA_PACK.equals(event.getID())) return;
        var viewer=event.getPlayer();
        queueVisual(viewer);
        for (var wearer:viewer.getWorld().getPlayers()) {
            if (wearer!=viewer && wearer.getTrackedBy().contains(viewer)) queueVisual(wearer);
        }
    }

    @EventHandler(priority=EventPriority.LOWEST)
    public void viewerGone(PlayerQuitEvent event) {
        if (regaliaEnabled()) {
            renderArmor(event.getPlayer(),false);
        }
    }

    public void retireVisuals() {
        if (regaliaEnabled()) for (var player:Bukkit.getOnlinePlayers()) renderArmor(player,false);
    }

    private void renderArmor(Player p,boolean enabled) {
        UUID id=p.getUniqueId();
        var snapshot=enabled ? core.getIdentity().current(p) : null;
        boolean ownPack=RoyalUi.regalia(p);
        var views=new RegaliaViews();
        boolean verified=snapshot!=null && snapshot.gender()!=null && !pending.containsKey(id)
                && !uncertain.contains(id) && !writing.containsKey(id)
                && !core.getDatabaseManager().requiresReconciliation()
                && !core.getResourceManager().isCustodyPending(id);
        for (EquipmentSlot slot:EquipmentSlot.values()) {
            if (!slot.isArmor()) continue;
            int index=DeathDurability.Armor.index(slot);
            var stack=p.getInventory().getItem(index);
            if (stack==null || !stack.getType().name().equals("IRON_"+slot.name())) continue;
            try {
                String key=null;
                if (verified) {
                    var item=equipment.getLoadout(id).get(slot).orElse(null);
                    if (item!=null && item.generation()==snapshot.generation()) {
                        var live=PaperAssetResolver.readEquipment(p,index,snapshot.epoch(),core.getItemRegistry());
                        key=verifiedLayer(slot,snapshot,item,live);
                    }
                }
                changeLayer(stack,RegaliaViews.layer(enabled,ownPack,key,null));
                views.add(slot,stack,key);
            } catch (RuntimeException unavailable) {
                if (hasLayer(stack)) changeLayer(stack,null);
                core.getLogger().warning("Regalia deferred "+slot+" "+unavailable.getClass().getSimpleName());
            }
        }
        if (!views.isEmpty()) views.publish(p,enabled,core.getLogger());
    }

    // A cosmetic component update can itself emit a slot change. Never skip a real move,
    // PDC revision, amount change, durability mutation or non-visual component change.
    private static boolean layerOnly(ItemStack before,ItemStack after) {
        if (before==null || after==null || before.getType()!=after.getType()
                || before.getAmount()!=after.getAmount() || (!hasLayer(before) && !hasLayer(after))) return false;
        var a=before.clone();
        var b=after.clone();
        changeLayer(a,null);
        changeLayer(b,null);
        return a.equals(b);
    }

    private static boolean hasLayer(ItemStack stack) {
        if (stack==null || stack.getType().isAir()) return false;
        if (!PaperAssetResolver.isSentinelArmor(stack)) return false;
        var value=stack.getData(DataComponentTypes.EQUIPPABLE);
        return value!=null && value.assetId()!=null && value.assetId().namespace().equals("ashen")
                && value.assetId().value().startsWith("sentinel/");
    }

    private static void changeLayer(ItemStack stack,String layer) {
        if (!PaperAssetResolver.isSentinelArmor(stack)) return;
        var component=stack.getData(DataComponentTypes.EQUIPPABLE);
        if (component==null || component.assetId()==null) return;
        var old=component.assetId();
        boolean ours=old.namespace().equals("ashen") && old.value().startsWith("sentinel/");
        if (!ours && !old.asString().equals("minecraft:iron")) return;
        var target=layer==null ? net.kyori.adventure.key.Key.key("minecraft:iron")
                : net.kyori.adventure.key.Key.key("ashen",layer);
        if (!old.equals(target)) stack.setData(DataComponentTypes.EQUIPPABLE,component.toBuilder().assetId(target).build());
    }

    @EventHandler public void broken(PlayerItemBreakEvent e) {
        var b = bound(e.getPlayer());
        if (b != null && PaperAssetResolver.isId(e.getBrokenItem(), b.id())) revoke(e.getPlayer(), "broken");
    }

    @EventHandler(priority=EventPriority.MONITOR)
    public void changed(PlayerInventorySlotChangeEvent e) {
        var p = e.getPlayer();
        if (regaliaEnabled()) {
            if (e.getSlot()>=36 && e.getSlot()<40) {
                if (layerOnly(e.getOldItemStack(),e.getNewItemStack())) return;
                queueVisual(p);
            }
            else if (e.getSlot()>=0 && e.getSlot()<36 && hasLayer(e.getNewItemStack())) {
                int index=e.getSlot();
                Bukkit.getScheduler().runTask(core,()->{
                    if (!p.isOnline() || Bukkit.getPlayer(p.getUniqueId())!=p) return;
                    var moved=p.getInventory().getItem(index);
                    if (hasLayer(moved)) changeLayer(moved,null);
                });
            }
        }
        if ((e.getSlot()>=36 && e.getSlot()<40
                || e.getSlot()==DeathDurability.Armor.index(EquipmentSlot.RING)
                || e.getSlot()==DeathDurability.Armor.index(EquipmentSlot.AMULET)) && !p.isDead()
                && !core.getResourceManager().isCustodyPending(p.getUniqueId())
                && !armorIds(p.getUniqueId()).isEmpty()) afterInventory(p);
        var b = bound(p);
        if (b != null && !retained(p,b)) revoke(p, "inventory");
    }
}
