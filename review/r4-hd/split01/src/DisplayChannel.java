package com.ashenrealms.rpg.appearance;

import com.mojang.authlib.GameProfile;
import io.netty.channel.*;
import net.minecraft.network.protocol.game.*;
import net.minecraft.network.protocol.game.ClientboundPlayerInfoUpdatePacket.Entry;
import net.minecraft.network.protocol.game.ClientboundPlayerInfoUpdatePacket.Action;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.phys.Vec3;
import org.bukkit.craftbukkit.entity.CraftPlayer;
import org.bukkit.entity.Player;
import java.util.*;

/** Paper 1.21.4-232 offline lab. Runs on individual leaves between unbundler and encoder. */
final class DisplayChannel extends ChannelOutboundHandlerAdapter {
    final ViewerSlots slots;
    private volatile Map<UUID,UUID> plan = Map.of();
    // Only accessed by this connection's event loop. Retain through quit until REMOVE is sent.
    private final Map<UUID,UUID> visible = new HashMap<>();
    private ChannelPipeline pipeline;

    DisplayChannel(UUID viewer) { slots = new ViewerSlots(viewer); }
    void attach(Player viewer) {
        var pipe = ((CraftPlayer)viewer).getHandle().connection.connection.channel.pipeline();
        var names = pipe.names();
        if (names.indexOf("encoder") < 0 || names.indexOf("encoder") >= names.indexOf("unbundler"))
            throw new IllegalStateException("Unsupported pipeline");
        pipe.addAfter("encoder","ashen_local_r4",this);
        pipeline = pipe;
    }
    void detach() {
        if (pipeline != null && pipeline.context(this) != null) pipeline.remove(this);
    }
    void publish() { plan = slots.snapshot(); }

    private static Entry entry(Entry e, UUID id, boolean listed, boolean alias) {
        var profile = alias && e.profile()!=null ? new GameProfile(id,e.profile().getName()) : e.profile();
        return new Entry(id,profile,listed,e.latency(),e.gameMode(),e.displayName(),
                         e.showHat(),e.listOrder(),alias ? null : e.chatSession());
    }

    private static double velocity(double v) {
        // Undo integer truncation in AddEntity without drifting by one quantisation unit.
        return v == 0 ? 0 : v + Math.copySign(0.25/8000.0,v);
    }

    Object project(Object packet) {
        if (packet instanceof ClientboundPlayerInfoUpdatePacket info) {
            var snapshot = plan;
            List<Entry> entries = new ArrayList<>();
            for (Entry e : info.entries()) {
                UUID real = e.profileId();
                if (info.actions().contains(Action.ADD_PLAYER)) {
                    UUID id = snapshot.get(real);
                    if (id != null && !id.equals(real)) visible.put(real,id);
                }
                UUID display = visible.get(real);
                if (display == null) entries.add(e);
                else {
                    // Keep genuine entry for player chat, but display the alias only once in TAB.
                    entries.add(entry(e,real,false,false));
                    entries.add(entry(e,display,e.listed(),true));
                }
            }
            if (entries.size()!=info.entries().size())
                return new ClientboundPlayerInfoUpdatePacket(info.actions(), entries);
        } else if (packet instanceof ClientboundAddEntityPacket p && p.getType()==EntityType.PLAYER) {
            UUID display=visible.get(p.getUUID());
            if (display!=null)
                return new ClientboundAddEntityPacket(p.getId(),display,p.getX(),p.getY(),p.getZ(),
                    p.getXRot(),p.getYRot(),p.getType(),p.getData(),
                    new Vec3(velocity(p.getXa()),velocity(p.getYa()),velocity(p.getZa())),p.getYHeadRot());
        } else if (packet instanceof ClientboundPlayerInfoRemovePacket remove) {
            var ids = new ArrayList<>(remove.profileIds());
            for (UUID real:remove.profileIds()) {
                UUID display = visible.remove(real);
                if (display!=null) ids.add(display);
            }
            if (ids.size()!=remove.profileIds().size()) return new ClientboundPlayerInfoRemovePacket(ids);
        }
        return packet;
    }

    @Override public void write(ChannelHandlerContext ctx,Object msg,ChannelPromise promise) {
        ctx.write(project(msg),promise);
    }
}
