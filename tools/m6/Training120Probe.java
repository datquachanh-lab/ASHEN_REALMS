package qa;

import com.ashenrealms.rpg.commands.AshenCommand;
import org.bukkit.Bukkit;
import org.bukkit.boss.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.List;

public final class Training120Probe extends JavaPlugin {
    public void onEnable() {
        Bukkit.getScheduler().runTaskLater(this,()->{
            try { verify(); } catch (Throwable t) {
                getLogger().log(java.util.logging.Level.SEVERE,"Training HUD check failed",t);
            }
        },60L);
    }

    private void verify() throws Exception {
        if(!Bukkit.getOnlinePlayers().isEmpty())throw new IllegalStateException("Isolation");
        var core=Bukkit.getPluginManager().getPlugin("AshenRPG");
        for(String key:List.of("valthera-training","nexus-training-gate","nexus-dawnwatch-gate"))
            if(!core.getConfig().getBoolean("progression."+key))throw new IllegalStateException(key);
        var loader=AshenCommand.class.getClassLoader();
        String pkg="com.ashenrealms.rpg.listeners.";
        var hud=Class.forName(pkg+"TrainingHud",true,loader);
        var progress=Class.forName(pkg+"ValtheraTraining$Progress",true,loader);
        var frame=hud.getDeclaredMethod("frame",progress,boolean.class,boolean.class);
        var paint=hud.getDeclaredMethod("paint",BossBar.class,frame.getReturnType());
        frame.setAccessible(true);
        paint.setAccessible(true);
        var bar=Bukkit.createBossBar("start",BarColor.PINK,BarStyle.SOLID);
        int count=0;
        try {
            for(var step:progress.getEnumConstants())for(boolean safe:List.of(true,false))for(boolean armed:List.of(true,false)){
                String key=step.toString();
                double expected=key.equals("START")?0:key.startsWith("NEED_")?.5:1;
                BarColor color=key.equals("UNCONFIRMED")?BarColor.RED:key.equals("VERIFYING") || !armed?BarColor.YELLOW:
                        safe?BarColor.BLUE:BarColor.GREEN;
                String text=switch(key){
                    case "VERIFYING" -> "Đang xác nhận";
                    case "UNCONFIRMED" -> "/ashen profile";
                    default -> !armed?"chỗ trống":safe?"/ashen hunt":key.equals("NEED_BLADE")?"Nhấp trái":
                            key.equals("NEED_DODGE")?"Nhấn F":"Đánh trúng";
                };
                var state=frame.invoke(null,step,safe,armed);
                for(int i=0;i<2;i++){
                    paint.invoke(null,bar,state);
                    if(!bar.getTitle().contains(text) || bar.getColor()!=color || bar.getProgress()!=expected
                            || !bar.getPlayers().isEmpty())throw new IllegalStateException(key+" "+bar.getTitle());
                }
                count++;
            }
        } finally { bar.removeAll(); }
        getLogger().info("Training120 verified "+count+" bar states");
    }
}
