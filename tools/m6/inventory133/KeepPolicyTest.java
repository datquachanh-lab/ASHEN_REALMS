package qa.inventory;

import java.nio.file.*;
import java.util.*;
import java.io.IOException;

public final class KeepPolicyTest implements KeepPolicy.Rules {
    private final Map<String,KeepPolicy.State> state=new HashMap<>();
    private int writes;
    private int fail;
    private boolean ignore;
    public Map<String,KeepPolicy.State> read(){return state;}
    public void write(String name,UUID id,boolean keep){
        require(id.equals(state.get(name).id()));
        writes++;
        if(!ignore)state.put(name,new KeepPolicy.State(id,keep));
        if(writes==fail)throw new IllegalStateException("injected after mutation");
    }
    private static void require(boolean ok){if(!ok)throw new AssertionError();}
    private void rejected(String mode,Map<String,UUID> pins,Path backup){
        int count=writes;
        var old=Map.copyOf(state);
        try{
            KeepPolicy.apply(mode,pins,backup,this);
            throw new AssertionError("accepted unsafe input");
        }catch(IllegalArgumentException|IllegalStateException|IOException expected){
            require(count==writes && state.equals(old));
        }
    }
    public static void main(String[] args)throws Exception{
        new KeepPolicyTest().exercise(Path.of(args[0]));
    }
    private void exercise(Path file)throws Exception{
        UUID a=UUID.randomUUID(),b=UUID.randomUUID(),c=UUID.randomUUID();
        state.put("a",new KeepPolicy.State(a,false));
        state.put("b",new KeepPolicy.State(b,true));
        state.put("c",new KeepPolicy.State(c,false));
        var old=Map.copyOf(state);
        var pins=Map.of("a",a,"b",b);
        rejected("restore",pins,file);
        rejected("typo",pins,file);
        rejected("keep",Map.of("d",a),file);
        rejected("keep",Map.of("a",c),file);
        require(!Files.exists(file));
        fail=2;
        try{KeepPolicy.apply("keep",pins,file,this);throw new AssertionError();}
        catch(IllegalStateException expected){require(state.equals(old) && writes==4);}
        String original=Files.readString(file);
        require(original.equals(KeepPolicy.encode(old)));
        ignore=true;
        try{KeepPolicy.apply("keep",pins,file,this);throw new AssertionError();}
        catch(IllegalStateException expected){require(state.equals(old));}
        ignore=false;
        require(KeepPolicy.apply("keep",pins,file,this)==2 && state.values().stream().allMatch(KeepPolicy.State::keep));
        require(KeepPolicy.apply("keep",pins,file,this)==0 && original.equals(Files.readString(file)));
        state.put("c",new KeepPolicy.State(UUID.randomUUID(),true));
        rejected("restore",pins,file);
        state.put("c",new KeepPolicy.State(a,true));
        rejected("keep",pins,file);
        state.put("c",new KeepPolicy.State(c,true));
        require(KeepPolicy.apply("restore",pins,file,this)==2 && state.equals(old));
        require(KeepPolicy.apply("restore",pins,file,this)==0);
        Files.writeString(file,original.substring(0,original.length()-1));
        rejected("keep",pins,file);
        Files.writeString(file,original.replace("false","invalid"));
        rejected("keep",pins,file);
        System.out.println("Inventory133 mixed defaults, restart, restore, identity rejection, corruption and rollback verified");
    }
}
