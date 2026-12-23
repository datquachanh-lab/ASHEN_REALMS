package com.ashenrealms.rpg.character;

import com.ashenrealms.rpg.AshenRPG;
import org.bukkit.entity.Player;
import org.bukkit.event.inventory.InventoryType;
import java.util.*;

/** Main-thread session state. Neither a viewer failure nor PDC can change the database. */
public final class CharacterIdentityService {
    private final AshenRPG plugin;
    private final CharacterManager manager;
    private final Map<UUID,IdentitySnapshot> current = new HashMap<>();
    private final Map<UUID,IdentitySnapshot> pending = new HashMap<>();
    private final Map<UUID,Long> changed = new HashMap<>();
    private long revision;
    private AppearanceSink sink = view -> {};

    public CharacterIdentityService(AshenRPG plugin,CharacterManager manager) {
        this.plugin=plugin;
        this.manager=manager;
    }
    public void attach(AppearanceSink sink) { this.sink=Objects.requireNonNull(sink); }
    public void close() { current.clear(); pending.clear(); changed.clear(); sink=view->{}; }

    public static boolean canChoose(IdentitySnapshot actual, IdentitySnapshot menu, boolean permitted,
                                    boolean busy, CharacterGender choice, Long lastChange,long now) {
        return actual!=null && actual==menu && actual.generation()>0 && actual.epoch()>0
                && actual.race()!=null && permitted && !busy && choice!=null && choice!=menu.gender()
                && (lastChange==null || now-lastChange>=30_000_000_000L);
    }

    public static boolean project(AppearanceSink sink,IdentitySnapshot snapshot,boolean remove) {
        try {
            if (remove) sink.withdraw(snapshot.appearance());
            else sink.accept(snapshot.appearance());
            return true;
        } catch (RuntimeException failure) { return false; }
    }

    private void publish(IdentitySnapshot snapshot,boolean remove) {
        if (!project(sink,snapshot,remove)) plugin.getLogger().warning("Appearance adapter failed");
    }

    public void quit(UUID id,long epoch) {
        var s=current.get(id);
        if (s==null || s.epoch()!=epoch) return;
        current.remove(id);
        pending.remove(id);
        changed.remove(id);
        publish(s,true);
    }

    public void loaded(Player player) {
        UUID id=player.getUniqueId();
        long epoch=manager.sessions().currentEpoch(id);
        var data=manager.getCached(id).orElse(null);
        if (epoch<=0 || data==null || !data.hasRace() || manager.isLoading(id)
                || data.generation()<=0 || manager.generation(id)!=data.generation()
                || !player.isOnline() || plugin.getServer().getPlayer(id)!=player) return;
        var previous=current.get(id);
        if (previous!=null && previous.epoch()!=epoch) quit(id,previous.epoch());
        var s=new IdentitySnapshot(id,data.generation(),epoch,++revision,data.getRace(),data.getPlayerClass(),data.gender());
        current.put(id,s);
        publish(s,false);
        if (s.gender()==null) plugin.getServer().getScheduler().runTaskLater(plugin,()->{
            if (current(player)!=s || pending.containsKey(id)) return;
            if (player.getOpenInventory().getType()==InventoryType.CRAFTING)
                plugin.getGuiManager().openGenderSelection(player);
            else player.sendMessage("Gõ /ashen gender để chọn giới tính.");
        },10L);
    }

    public IdentitySnapshot current(Player player) {
        UUID id=player.getUniqueId();
        var s=current.get(id);
        if (s==null || !player.isOnline() || plugin.getServer().getPlayer(id)!=player ||
                manager.isLoading(id) || !manager.sessions().isCurrent(id,s.epoch())) return null;
        return manager.getCached(id).filter(d->d.generation()==s.generation() && d.getRace()==s.race()
                && d.getPlayerClass()==s.playerClass() && d.gender()==s.gender()).isPresent() ? s : null;
    }

    public void choose(Player player,IdentitySnapshot token,CharacterGender choice) {
        if (token==null || current(player)!=token || choice==token.gender() || !player.hasPermission(com.ashenrealms.rpg.commands.AshenCommand.PERM_RACE)) return;
        UUID id=token.id();
        Long last=changed.get(id);
        if (last!=null && System.nanoTime()-last<30_000_000_000L) {
            player.sendMessage("Chờ 30 giây giữa hai lần đổi giới tính.");
            return;
        }
        if (!canChoose(current(player),token,player.hasPermission(com.ashenrealms.rpg.commands.AshenCommand.PERM_RACE),
                pending.containsKey(id),choice,last,System.nanoTime()) || pending.putIfAbsent(id,token)!=null) return;
        manager.selectGender(id,token.generation(),token.epoch(),choice).whenComplete((ok,err)->{
            if (!plugin.isEnabled()) return;
            plugin.getServer().getScheduler().runTask(plugin,()->{
                if (!pending.remove(id,token) || !manager.sessions().isCurrent(id,token.epoch())
                        || !player.isOnline() || plugin.getServer().getPlayer(id)!=player) return;
                if (err!=null || !Boolean.TRUE.equals(ok)) {
                    player.sendMessage("Chưa lưu được giới tính. Vui lòng kiểm tra hồ sơ.");
                    return;
                }
                changed.put(id,System.nanoTime());
                loaded(player);
                var confirmed=current(player);
                if (confirmed==null || confirmed.generation()!=token.generation() || confirmed.gender()!=choice) return;
                boolean profile=player.hasPermission(com.ashenrealms.rpg.commands.AshenCommand.PERM_PROFILE);
                String hint=profile && token.gender()==null && confirmed.playerClass()==null && !player.isDead()
                        && plugin.getCombat()!=null ? plugin.getCombat().trainingHint(player) : null;
                player.sendMessage(com.ashenrealms.rpg.listeners.JourneyNotice.gender(token,confirmed,choice,profile,hint));
            });
        });
    }
}
