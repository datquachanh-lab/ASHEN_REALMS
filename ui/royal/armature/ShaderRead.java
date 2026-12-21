import com.mojang.serialization.JsonOps;
import com.google.gson.JsonParser;
import java.util.*;
import java.nio.file.*;
/** Offline 1.21.4 resource manager check. No game window. */
class ShaderRead {
    public static void main(String[] args) throws Exception {
        List<atc> packs = new ArrayList<>();
        for(String name : args) {
            var info = new atb(name, wp.b(name), aub.b, Optional.empty());
            packs.add(new asz.a(Path.of(name)).a(info));
        }
        try(var resources = new aui(ate.a, packs)) {
            var loader = new gmq(null, Throwable::printStackTrace);
            var method = gmq.class.getDeclaredMethod("a",aup.class,bou.class);
            method.setAccessible(true);
            var defs = (gmq.c)method.invoke(loader, resources,null);
            var key = "minecraft:core/rendertype_armor_cutout_no_cull";
            var def = defs.a().entrySet().stream().filter(e -> e.getKey().toString().equals(key)).findFirst().orElseThrow().getValue();
            System.out.println(def.a()+" "+def.b()+" "+def.e());
            if(args.length==1){
                if(!def.a().toString().equals("minecraft:core/entity") || !def.a().equals(def.b()))
                    throw new AssertionError("native shader program");
                export(defs,def,Path.of("control"));
                return;
            }
            var item = akv.a("ashen","equipment/sentinel/human_vanguard_t1.json");
            try (var reader = resources.openAsReader(item)) {
                var model = hgz.a.parse(JsonOps.INSTANCE,
                    JsonParser.parseReader(reader)).getOrThrow();
                if(model.b().size()!=2) throw new AssertionError("equipment");
                for(var entry : model.b().entrySet()){
                    if(entry.getValue().size()!=1) throw new AssertionError("layers");
                    var path = entry.getValue().getFirst().a(entry.getKey());
                    try(var input = resources.open(path)){
                        var tex = javax.imageio.ImageIO.read(input);
                        System.out.println(path+" "+tex.getWidth()+"x"+tex.getHeight());
                    }
                }
            }
            if(!def.a().toString().equals("ashen:core/armature") || !def.a().equals(def.b()))
                throw new AssertionError("shader program");
            export(defs,def,Path.of(args[1]).getParent());
        }
    }
    private static void export(gmq.c defs,gms def,Path dir)throws Exception{
            int count = 0;
            for(Map.Entry<?,?> e : ((Map<?,?>)defs.b()).entrySet()) {
                if(!e.getKey().toString().startsWith(def.a().toString()+" (")) continue;
                var src = (String)e.getValue();
                System.out.println(e.getKey()+" "+src.length());
                if(!src.startsWith("#version 150") || src.contains("#error")) throw new AssertionError("GLSL import");
                Files.writeString(dir.resolve(src.contains("gl_Position")?"test.vsh":"test.fsh"),src.substring(0,src.indexOf(10)+1)+def.e().b()+src.substring(src.indexOf(10)+1));
                count++;
            }
            if(count!=2) throw new AssertionError();
    }
}
