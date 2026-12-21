package studio;

import java.util.*;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.player.*;
import org.bukkit.inventory.ItemStack;
import org.bukkit.plugin.java.JavaPlugin;
import org.joml.Matrix4f;

/** Only for an empty, local, single-user art studio. No gameplay inventory writes. */
public final class SunwardStudio extends JavaPlugin implements Listener {
    static final UUID ACTOR=UUID.fromString("597b8668-c570-3381-8404-90fc22d4c220");
    static final UUID PACK=UUID.fromString("9c53f839-d0fd-4919-869a-330630ae35f3");
    static final String HASH="ef36193fd5914ef3b717a6b73f7aeb3e14476bd5";
    final Map<String,ItemDisplay> views=new LinkedHashMap<>();
    Player client;
    Location last;
    float phase;
    boolean ready;

    public void onEnable(){
        var server=getServer();
        if(!server.getIp().equals("127.0.0.1")||server.getPort()!=25736||server.getOnlineMode()
                ||server.getMaxPlayers()!=1 || !server.getWorlds().getFirst().getName().equals("sunward_studio")
                ||server.getPluginManager().getPlugin("AshenRPG")!=null) {
            server.getPluginManager().disablePlugin(this);return;
        }
        server.getPluginManager().registerEvents(this,this);
        Objects.requireNonNull(getCommand("sunward")).setExecutor((sender,cmd,label,args)->{
            if(sender!=client || !ready)return true;
            if(!views.isEmpty()){clear();return true;}
            try{
                for(String part:List.of("head","body","leftarm","rightarm","leftleg","rightleg","cape","tabard")){
                    var item=new ItemStack(Material.PAPER);
                    var meta=item.getItemMeta();
                    meta.setItemModel(new NamespacedKey("ashen_study","sunward/"+part));
                    item.setItemMeta(meta);
                    var e=client.getWorld().spawn(origin(),ItemDisplay.class,d->{
                        d.setPersistent(false);d.setGravity(false);d.setInvulnerable(true);
                        d.setVisibleByDefault(false);d.setItemStack(item);
                        d.setItemDisplayTransform(ItemDisplay.ItemDisplayTransform.NONE);
                        d.setTeleportDuration(1);d.setInterpolationDuration(1);
                        d.setTransformationMatrix(pose(part,0));
                    });
                    views.put(part,e);
                    client.showEntity(this,e);
                }
                getLogger().info("SUNWARD attached "+views.size());
            }catch(RuntimeException e){clear();throw e;}
            return true;
        });
        server.getScheduler().runTaskTimer(this,this::step,1L,1L);
    }
    Location origin(){
        var l=client.getLocation();l.setPitch(0);l.setYaw(0);return l;
    }
    Matrix4f pose(String key,float swing){
        float yaw=client.getBodyYaw();
        boolean head=key.equals("head"),arm=key.endsWith("arm"),leg=key.endsWith("leg");
        float side=key.startsWith("left")?-1f:1f;
        float x=arm?side*6:leg?side*2:0;
        float y=head?24:arm?22:key.equals("cape")?23:12;
        float pitch=head?(float)Math.toRadians(-client.getLocation().getPitch()):arm?side*swing:leg?-side*swing:
                key.equals("tabard")?Math.abs(swing):key.equals("cape")?-.53f*Math.abs(swing):0;
        if(head)yaw=client.getLocation().getYaw();
        return new Matrix4f().rotateY((float)Math.toRadians(180-yaw))
                .scale(.9375f).translate(x/16,(y+.15f)/16,0).rotateX(pitch).rotateY((float)Math.PI);
    }
    void step(){
        if(views.isEmpty())return;
        if(client==null||!client.isOnline()||client.isDead()||client.getPose()!=Pose.STANDING){clear();return;}
        Location now=origin();
        float distance=last==null?0:(float)now.distance(last);
        phase+=Math.min(.6f,distance*3.8f);
        float swing=(float)Math.sin(phase)*Math.min(.64f,distance*3);
        for(var entry:views.entrySet()){
            ItemDisplay e=entry.getValue();
            if(!e.isValid()||(distance>0&&!e.teleport(now))){clear();return;}
            e.setTransformationMatrix(pose(entry.getKey(),swing));
            e.setInterpolationDelay(0);
        }
        last=now;
    }
    @EventHandler public void join(PlayerJoinEvent e){
        if(!ACTOR.equals(e.getPlayer().getUniqueId()))return;
        client=e.getPlayer();
        client.addResourcePack(PACK,"http://127.0.0.1:25737/sunward.zip",HexFormat.of().parseHex(HASH),"Sunward studio",false);
    }
    @EventHandler public void status(PlayerResourcePackStatusEvent e){
        if(e.getPlayer()!=client||!PACK.equals(e.getID()))return;
        ready=e.getStatus()==PlayerResourcePackStatusEvent.Status.SUCCESSFULLY_LOADED;
        if(!ready)clear();
        getLogger().info("SUNWARD "+e.getStatus());
    }
    @EventHandler public void quit(PlayerQuitEvent e){if(e.getPlayer()==client){clear();client=null;ready=false;}}
    @EventHandler public void world(PlayerChangedWorldEvent e){if(e.getPlayer()==client)clear();}
    public void onDisable(){clear();}
    void clear(){
        int count=views.size();
        views.values().forEach(Entity::remove);views.clear();last=null;phase=0;
        if(count>0)getLogger().info("SUNWARD removed "+count);
    }
}
