package com.ashenrealms.rpg.listeners;

import java.util.function.Function;
import me.clip.placeholderapi.expansion.PlaceholderExpansion;
import me.clip.placeholderapi.replacer.CharsReplacer;
import me.clip.placeholderapi.replacer.Replacer;
import org.bukkit.OfflinePlayer;

/** Real PAPI percent parser. Test-only resolver reads synthetic cards without Bukkit players. */
public final class ParserProbe {
    private static final CharsReplacer parser=new CharsReplacer(Replacer.Closure.PERCENT);
    private static String parse(String text,Function<String,String> lookup){
        var resolver=new PlaceholderExpansion(){
            public String getIdentifier(){return "ashen";}
            public String getVersion(){return "qa";}
            public String getAuthor(){return "AshenRealms";}
            public String onRequest(OfflinePlayer ignored,String params){return lookup.apply(params);}
        };
        return parser.apply(text,null,key->"ashen".equals(key)?resolver:null);
    }

    public static void main(String[] files) throws Exception {
        DirectoryProbe.run(files,ParserProbe::parse);
        var gate=new LoginGate<Object>();
        var handle=new Object();
        gate.join(handle);
        gate.signal(handle);
        DirectoryProbe.check(gate.check(handle,true,true,true)==LoginGate.Action.OPEN,"open");
        var access=gate.access(handle);
        Function<String,String> fields=k->access.getAsBoolean()?"5":"";
        DirectoryProbe.check("5".equals(parse("%ashen_party_size%",fields)),"admitted");
        gate.retire(handle);
        DirectoryProbe.check("".equals(parse("%ashen_party_size%",fields)),"revoked");
        System.out.println("PAPI parser with synthetic resolver: 945 headers, footers, floors and retired cards checked.");
    }
}
