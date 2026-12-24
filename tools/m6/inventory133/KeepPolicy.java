package qa.inventory;

import java.io.IOException;
import java.nio.file.*;
import java.util.*;

final class KeepPolicy {
    record State(UUID id, boolean keep) {}
    interface Rules {
        Map<String,State> read();
        void write(String name, UUID expected, boolean keep);
    }

    // The first snapshot is exclusive. A truncated or foreign snapshot must stop all writes.
    static String encode(Map<String,State> worlds){
        StringBuilder text=new StringBuilder();
        new TreeMap<>(worlds).forEach((name,value)->text.append(name).append(' ')
                .append(value.id()).append(' ').append(value.keep()).append('\n'));
        return text.toString();
    }

    private static Map<String,State> decode(String text){
        var result=new TreeMap<String,State>();
        for(var line:text.lines().toList()){
            String[] fields=line.split(" ");
            if(fields.length!=3)throw new IllegalArgumentException("Invalid row");
            result.put(fields[0],new State(UUID.fromString(fields[1]),Boolean.parseBoolean(fields[2])));
        }
        if(!text.equals(encode(result)))throw new IllegalArgumentException("Invalid snapshot");
        return result;
    }

    static int apply(String mode, Map<String,UUID> pins, Path snapshot, Rules api)throws IOException {
        boolean restore="restore".equals(mode);
        if(!restore && !"keep".equals(mode))throw new IllegalArgumentException("Invalid mode");
        var before=Map.copyOf(api.read());
        if(!before.keySet().containsAll(pins.keySet()) || pins.isEmpty()
            || before.values().stream().map(State::id).distinct().count()!=before.size())
            throw new IllegalStateException("Incomplete or duplicate world");
        pins.forEach((name,id)->{
            if(!id.equals(before.get(name).id()))throw new IllegalStateException("Foreign map "+name);
        });
        if(!restore && Files.notExists(snapshot,LinkOption.NOFOLLOW_LINKS))
            Files.writeString(snapshot,encode(before),StandardOpenOption.CREATE_NEW);
        if(!Files.isRegularFile(snapshot,LinkOption.NOFOLLOW_LINKS))throw new IOException("Missing snapshot");
        var original=decode(Files.readString(snapshot));
        if(!original.keySet().equals(before.keySet()))throw new IllegalStateException("World list changed");
        var wanted=new TreeMap<String,State>();
        original.forEach((name,value)->{
            if(!value.id().equals(before.get(name).id()))throw new IllegalStateException("World changed "+name);
            wanted.put(name,new State(value.id(),!restore || value.keep()));
        });
        var changed=new ArrayList<String>();
        try {
            for(var name:wanted.keySet()){
                if(before.get(name).equals(wanted.get(name)))continue;
                changed.add(name);
                State target=wanted.get(name);
                api.write(name,target.id(),target.keep());
            }
            if(!api.read().equals(wanted))throw new IllegalStateException("Rule verification failed");
            return changed.size();
        }catch(RuntimeException failure){
            for(String name:changed.reversed()){
                State old=before.get(name);
                try{api.write(name,old.id(),old.keep());}
                catch(RuntimeException rollback){failure.addSuppressed(rollback);}
            }
            throw failure;
        }
    }
}
