import com.sun.jdi.*;
import com.sun.jdi.event.BreakpointEvent;
import com.sun.jdi.request.EventRequest;
import java.nio.file.*;
import java.util.*;

public final class Eclipse102Watch {
    public static void main(String[] args)throws Exception{
        var connector=Bootstrap.virtualMachineManager().attachingConnectors().stream()
                .filter(c->c.name().equals("com.sun.jdi.SharedMemoryAttach")).findFirst().orElseThrow();
        var options=connector.defaultArguments();
        options.get("name").setValue(args[0]);
        var vm=connector.attach(options);
        try{
            var classes=vm.classesByName("com.ashenrealms.rpg.listeners.GuardianFight");
            if(classes.size()!=1)throw new IllegalStateException("expected one fight class");
            var method=classes.getFirst().methodsByName("particle","(Lorg/bukkit/Location;Z)V").getFirst();
            byte[] code=method.bytecodes();
            // Paper remap expands ldc to ldc_w for the particle scale.
            if(code.length!=83 || (code[71]&255)!=19 || (code[77]&255)!=185 || (code[82]&255)!=177)
                throw new IllegalStateException("unexpected particle bytecode "+code.length);
            var request=vm.eventRequestManager().createBreakpointRequest(method.locationOfCodeIndex(82));
            request.setSuspendPolicy(EventRequest.SUSPEND_EVENT_THREAD);
            request.enable();
            Files.createFile(Path.of("attached"));
            int count=0;
            long deadline=System.nanoTime()+60_000_000_000L;
            while(!Files.exists(Path.of("observed")) && System.nanoTime()<deadline){
                var events=vm.eventQueue().remove(200);
                if(events==null)continue;
                try{
                    for(var e:events)if(e instanceof BreakpointEvent hit && hit.request().equals(request)){
                        var params=hit.thread().frame(0).getArgumentValues();
                        if(!((BooleanValue)params.get(1)).value())throw new IllegalStateException("not red");
                        var p=(ObjectReference)params.getFirst();
                        var type=p.referenceType();
                        var fields=List.of(type.fieldByName("x"),type.fieldByName("y"),type.fieldByName("z"));
                        var v=p.getValues(fields);
                        System.out.println(v.get(fields.get(0))+" "+v.get(fields.get(1))+" "+v.get(fields.get(2)));
                        count++;
                    }
                }finally{events.resume();}
            }
            if(!Files.exists(Path.of("observed")) || count!=1716)throw new IllegalStateException("points "+count);
        }finally{vm.dispose();}
    }
}
