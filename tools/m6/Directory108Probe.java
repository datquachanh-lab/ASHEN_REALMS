package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.GuildManager;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.TowerPortal;
import me.clip.placeholderapi.PlaceholderAPI;
import org.bukkit.Bukkit;
import org.bukkit.OfflinePlayer;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.entity.Player;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.scheduler.BukkitRunnable;

import java.io.File;
import java.lang.reflect.Method;
import java.lang.reflect.Proxy;
import java.util.*;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.function.BooleanSupplier;

/** Disposable sandbox only. No session admission, login or character writes. */
public final class Directory108Probe extends JavaPlugin {
    private static final UUID ID=new UUID(0,108);
    private static final String ALL="%ashen_location%|%ashen_level%|%ashen_race%|%ashen_class%|%ashen_guild%|%ashen_party_size%|%ashen_floor%";
    private static final String BLANK="||||||";
    private static final List<String> NAMES=List.of("Valthera","Sylvaris","Khazrund","Drak’Gor","Noctharis","Draconis","Aetherion","Nexus","Eternal Nexus");
    private final List<String> worlds=new ArrayList<>(TowerPortal.FLOORS);
    private final List<PlayerClass> jobs=new ArrayList<>(List.of(PlayerClass.values()));
    private Object cache;
    private Method card,put,retire;
    private String heading,footer;
    private int total;
    private Player first,second;

    static void check(boolean value,String label){
        if(!value)throw new AssertionError(label);
    }
    static Object read(Object target,String name)throws Exception{
        var f=target.getClass().getDeclaredField(name);
        f.setAccessible(true);
        return f.get(target);
    }
    static Player proxy(){
        return (Player) Proxy.newProxyInstance(Player.class.getClassLoader(),new Class<?>[]{Player.class},
            (self,m,args)->switch(m.getName()){
                case "getUniqueId" -> ID;
                case "hashCode" -> ID.hashCode();
                case "equals" -> args[0] instanceof Player p && ID.equals(p.getUniqueId());
                case "isOnline" -> false;
                default -> throw new AssertionError(m);
            });
    }
    static String parse(OfflinePlayer p,String line){
        return PlaceholderAPI.setPlaceholders(p,line);
    }
    @Override public void onEnable(){
        new BukkitRunnable(){
            int index;
            @Override public void run(){
                try {
                    check(Bukkit.getOnlinePlayers().isEmpty(),"requires empty server");
                    if(index==0)prepare();
                    int wi=index%9;
                    Race race=Race.values()[index/9];
                    for(PlayerClass job:jobs)for(int size:new int[]{5,2,0})verify(race,job,wi,size);
                    if(++index==63){
                        cancel();
                        check(total==945 && ((Map<?,?>)read(cache,"entries")).isEmpty(),"coverage or cleanup");
                        getLogger().info("Directory108 verified cards=945 retired=945 revoked=945 expired=945 remaining=0");
                    }
                }catch(Throwable e){
                    cancel();
                    getLogger().log(java.util.logging.Level.SEVERE,"directory integration failed at "+total,e);
                }
            }
        }.runTaskTimer(this,40,1);
    }
    void prepare()throws Exception{
        var pm=Bukkit.getPluginManager();
        var core=(AshenRPG)pm.getPlugin("AshenRPG");
        var tab=Objects.requireNonNull(pm.getPlugin("TAB"));
        check(tab.isEnabled() && pm.isPluginEnabled("AshenPlaceholders") && core.guardedLogin(),"plugins");
        var config=YamlConfiguration.loadConfiguration(new File(tab.getDataFolder(),"config.yml"));
        var design=Objects.requireNonNull(config.getConfigurationSection("header-footer.designs.ashen"));
        check("%ashen_level%!=".equals(design.getString("display-condition")),"condition");
        heading=String.join("\n",design.getStringList("header"));
        footer=String.join("\n",design.getStringList("footer"));
        cache=read(read(read(core,"skills"),"directory"),"cache");
        check(((Map<?,?>)read(cache,"entries")).isEmpty(),"initial cache");
        var type=cache.getClass();
        card=type.getDeclaredMethod("card",Life.class,CharacterData.class,String.class,int.class);
        put=type.getDeclaredMethod("put",Object.class,card.getReturnType(),long.class,BooleanSupplier.class);
        retire=type.getDeclaredMethod("retire",Life.class);
        for(Method m:List.of(card,put,retire))m.setAccessible(true);
        first=proxy();
        second=proxy();
        check(first!=second && first.equals(second),"same UUID");
        worlds.add(TowerPortal.HUB);
        worlds.add(TowerPortal.FINALE);
        jobs.add(null);
        check(jobs.size()==5 && worlds.size()==9 && Race.values().length==7,"matrix");
    }
    void verify(Race race,PlayerClass job,int wi,int size)throws Exception{
        int n=++total;
        var a=new Life(new SessionKey(ID,n),1,new UUID(1,n));
        var b=new Life(new SessionKey(ID,10000+n),1,new UUID(2,n));
        var row=CharacterData.createNew(ID,"QA",race,1,123).withIdentity(2,null);
        row.setLevel(size==0?1:50);
        if(job!=null)row.setPlayerClass(job);
        if(size>0)row.setGuildId(new GuildManager.Guild(ID,2,new UUID(3,n),"BìnhMinh").key());
        var access=new AtomicBoolean(true);
        BooleanSupplier granted=access::get;
        var data=card.invoke(null,a,row,worlds.get(wi),size);
        String floor=wi<7?Integer.toString(wi+1):"";
        String place=(wi<7?"Tầng "+floor+" · ":"")+NAMES.get(wi);
        String role=job==null?"Chưa chọn":job.getDisplayName();
        String guild=size==0?"—":"BìnhMinh";
        String title="&6✦  ASHEN REALMS  ✦\n&e"+place+"  ·  Cấp "+row.getLevel()+"  &f·  "+race.getDisplayName()+" / "+role;
        String bottom="&6Bang  &f"+guild+"    &6✦    Tổ đội  &b"+size+"/5";
        try{
            put.invoke(cache,first,data,System.nanoTime(),granted);
            check(BLANK.equals(parse(second,ALL)),"foreign handle");
            check(title.equals(parse(first,heading)) && bottom.equals(parse(first,footer)),"template");
            check(floor.equals(parse(first,"%ashen_floor%")),"floor");
            check("%ashen_gold%|%ashen_uuid%".equals(parse(first,"%ashen_gold%|%ashen_uuid%")),"private fields");
            put.invoke(cache,first,data,System.nanoTime()-2_000_000_000L,granted);
            check(BLANK.equals(parse(first,ALL)),"expiry");
            put.invoke(cache,first,data,System.nanoTime(),granted);
            check(bottom.equals(parse(first,footer)),"restored");
            access.set(false);
            check(BLANK.equals(parse(first,ALL)),"revoked");
            put.invoke(cache,second,card.invoke(null,b,row,TowerPortal.HUB,0),System.nanoTime(),(BooleanSupplier)()->true);
            retire.invoke(cache,a);
            check(BLANK.equals(parse(first,ALL)) && "Nexus|0".equals(parse(second,"%ashen_location%|%ashen_party_size%")),"old retire");
        }finally{
            retire.invoke(cache,a);
            retire.invoke(cache,b);
        }
    }
}
