import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.config.SkillConfigLoader;
import com.ashenrealms.rpg.gui.SkillReadout;
import com.ashenrealms.rpg.listeners.SkillHotbar;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.stats.*;
import com.google.gson.Gson;
import java.io.InputStreamReader;
import java.nio.file.*;
import java.util.*;
import java.util.logging.Logger;
import org.bukkit.configuration.file.YamlConfiguration;
import static java.nio.charset.StandardCharsets.UTF_8;

/** Export journal text from a packaged plugin and its own class, race and skill definitions. */
class JournalSamples {
    private static YamlConfiguration config(String name) throws Exception {
        var cfg=new YamlConfiguration();
        try (var in=JournalSamples.class.getResourceAsStream("/config/"+name+".yml")){
            cfg.load(new InputStreamReader(Objects.requireNonNull(in),UTF_8));
        }
        return cfg;
    }
    public static void main(String[] args)throws Exception {
        var log=Logger.getLogger("skill-prices");
        var stats=new StatManager(StatConfig.fromConfig(config("stats"),log),
            RaceModifierRegistry.fromConfig(config("races"),log),
            ClassModifierRegistry.fromConfig(config("classes"),log));
        var skills=SkillConfigLoader.load(config("skills"));
        var bar=new SkillHotbar(skills);
        var out=new TreeMap<String,List<List<String>>>();
        for (Race race:Race.values()) for (PlayerClass role:PlayerClass.values()) for(int level:new int[]{1,17,46}){
            var uuid=new UUID(1,1);
            var data=CharacterData.createNew(uuid,"Sample",race,1,0);
            data.setLevel(level);
            data.setPlayerClass(role);
            stats.recalculate(data);
            var book=new SkillReadout(data,stats,true);
            var row=new ArrayList<List<String>>();
            for(int i=0;i<7;i++){
                var binding=bar.binding(uuid,new UUID(2,2),race.getId(),role.getId(),i);
                var skill=skills.get(binding.skill());
                row.add(List.of(skill.id(),book.cost(skill),i==0?book.cadence(skill):""));
            }
            out.put(race.getId()+"/"+role.getId()+"/"+level,row);
        }
        if(out.size()!=84)throw new AssertionError();
        Files.writeString(Path.of(args[0]),new Gson().toJson(out),UTF_8);
    }
}
