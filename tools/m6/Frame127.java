package ashen.map;

import com.github.retrooper.packetevents.protocol.entity.data.*;
import com.github.retrooper.packetevents.protocol.entity.type.EntityTypes;
import com.github.retrooper.packetevents.wrapper.PacketWrapper;
import com.github.retrooper.packetevents.wrapper.play.server.*;
import io.github.retrooper.packetevents.util.SpigotConversionUtil;
import io.netty.buffer.Unpooled;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.protocol.game.*;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.entity.decoration.ItemFrame;
import org.bukkit.*;
import org.bukkit.entity.Player;
import org.bukkit.inventory.ItemStack;
import org.bukkit.plugin.java.JavaPlugin;
import su.nezushin.nminimap.NMinimap;
import su.nezushin.nminimap.packets.hooks.impl.PacketEventsEntityHook;
import su.nezushin.nminimap.util.PacketEventsUtil;

/** Private adapter for the pinned 1.21.4 bundle. Never intercept global entity packets. */
public final class Frame127 extends JavaPlugin {
    private static void require(boolean ok,String what){
        if(!ok)throw new IllegalStateException(what);
    }
    private static Object field(Object obj,String name)throws Exception{
        var f=obj.getClass().getDeclaredField(name);
        f.setAccessible(true);
        return f.get(obj);
    }
    @Override public void onEnable(){
        var plugin=Bukkit.getPluginManager().getPlugin("NMinimap");
        try{
            require(Bukkit.getMinecraftVersion().equals("1.21.4")
                && plugin instanceof NMinimap && plugin.isEnabled()
                && plugin.getPluginMeta().getVersion().equals("1.0.9-quickfix-3")
                && Bukkit.getPluginManager().getPlugin("packetevents").getPluginMeta().getVersion().equals("2.15.1"),
                "Unexpected minimap dependencies");
            var manager=((NMinimap)plugin).getPacketManager();
            var f=manager.getClass().getDeclaredField("entityHook");
            f.setAccessible(true);
            require(manager.isReady() && f.get(manager).getClass()==PacketEventsEntityHook.class,"Unsupported hook");
            var hook=new Frames(manager);
            f.set(manager,hook);
            Bukkit.getScheduler().runTaskLater(this,()->{
                try{
                    require(((NMinimap)plugin).getPacketManager()==manager && f.get(manager)==hook,"Hook changed");
                    int id=(int)field(manager,"facingItemFrameEntityId");
                    var item=(ItemStack)field(manager,"mapItem");
                    require(id<=-1000000 && item!=null && item.getType()==Material.FILLED_MAP,"Map missing");
                    require(Set.of(id,field(manager,"upItemFrameEntityId"),field(manager,"downItemFrameEntityId")).size()==3,"Frame IDs");
                    verify(id,item);
                    getLogger().info("Frame127 verified 6 directions, map at 8, rotation reserved at 9");
                }catch(Throwable t){fail(plugin,t);}
            },20L);
        }catch(Throwable t){fail(plugin,t);}
    }
    private void fail(org.bukkit.plugin.Plugin plugin,Throwable t){
        getLogger().log(java.util.logging.Level.SEVERE,"Cannot guarantee frame compatibility",t);
        if(plugin!=null && plugin.isEnabled())Bukkit.getPluginManager().disablePlugin(plugin);
    }
    private static final class Frames extends PacketEventsEntityHook {
        private final Object manager;
        private final Map<UUID,Integer> sent=new ConcurrentHashMap<>();
        Frames(Object manager){this.manager=manager;}
        private Object read(String name){
            try{return field(manager,name);}catch(Exception ex){throw new IllegalStateException(ex);}
        }
        private static int direction(Player p){
            return PacketEventsUtil.getBlockFace(p.getFacing().getOppositeFace());
        }
        @Override public synchronized void spawnItemFrame(Player p,int id,ItemStack item,boolean down){
            boolean front=id==(int)read("facingItemFrameEntityId");
            int face=front?direction(p):(down?0:1);
            PacketEventsUtil.sendPackets(p,packets(id,item,p.getLocation(),face));
            if(front)sent.put(p.getUniqueId(),face);
        }
        @Override public synchronized void teleportItemFrame(Player p,int id){
            if(!sent.containsKey(p.getUniqueId()))return;
            int face=direction(p);
            var pos=p.getEyeLocation().add(0,-1,0).add(p.getLocation().getDirection().multiply(5));
            // Frame facing is immutable on 1.21.4. Replace only the free-facing virtual frame.
            if(!Objects.equals(sent.get(p.getUniqueId()),face)){
                super.removeEntities(p,id);
                PacketEventsUtil.sendPackets(p,packets(id,(ItemStack)read("mapItem"),pos,face));
                sent.put(p.getUniqueId(),face);
            }else PacketEventsUtil.sendPackets(p,new WrapperPlayServerEntityTeleport(id,
                SpigotConversionUtil.fromBukkitLocation(pos),false));
        }
        @Override public synchronized void removeEntities(Player p,int... ids){
            sent.remove(p.getUniqueId());
            super.removeEntities(p,ids);
        }
    }
    private static PacketWrapper<?>[] packets(int id,ItemStack map,Location loc,int face){
        return new PacketWrapper<?>[]{
            new WrapperPlayServerSpawnEntity(id,UUID.randomUUID(),EntityTypes.ITEM_FRAME,
                SpigotConversionUtil.fromBukkitLocation(loc),0f,face,null),
            new WrapperPlayServerEntityMetadata(id,List.of(
                new EntityData<>(0,EntityDataTypes.BYTE,(byte)32),
                new EntityData<>(8,EntityDataTypes.ITEMSTACK,SpigotConversionUtil.fromBukkitItemStack(map))))};
    }
    // Round-trip actual PacketEvents payloads through this server's codecs without a viewer.
    private static void verify(int id,ItemStack map){
        require(ItemFrame.DATA_ITEM.id()==8 && ItemFrame.DATA_ROTATION.id()==9,"Frame layout");
        for(int face=0;face<6;face++){
            var pair=packets(id,map,new Location(null,0,100,0),face);
            var buf=new RegistryFriendlyByteBuf(Unpooled.buffer(),MinecraftServer.getServer().registryAccess());
            try{
                pair[0].setBuffer(buf);
                pair[0].write();
                var spawn=ClientboundAddEntityPacket.STREAM_CODEC.decode(buf);
                require(spawn.getId()==id && spawn.getData()==face
                    && spawn.getType()==net.minecraft.world.entity.EntityType.ITEM_FRAME && !buf.isReadable(),"Spawn");
                buf.clear();
                pair[1].setBuffer(buf);
                pair[1].write();
                var meta=ClientboundSetEntityDataPacket.STREAM_CODEC.decode(buf);
                var items=meta.packedItems();
                require(!buf.isReadable() && meta.id()==id && items.size()==2
                    && items.getFirst().id()==0 && Byte.valueOf((byte)32).equals(items.getFirst().value())
                    && items.getLast().id()==8 && items.getLast().serializer()==ItemFrame.DATA_ITEM.serializer()
                    && items.getLast().value() instanceof net.minecraft.world.item.ItemStack stack
                    && stack.is(net.minecraft.world.item.Items.FILLED_MAP)
                    && stack.get(net.minecraft.core.component.DataComponents.MAP_ID)!=null
                    && stack.get(net.minecraft.core.component.DataComponents.MAP_ID).id()
                        ==((org.bukkit.inventory.meta.MapMeta)map.getItemMeta()).getMapId(),"Metadata");
            }finally{buf.release();}
        }
    }
}
