import com.sun.jdi.*;
import com.sun.jdi.event.BreakpointEvent;
import com.sun.jdi.request.EventRequest;
import java.nio.file.*;
import java.util.*;

public final class Warden104Watch {
    public static void main(String[] args)throws Exception{
        var connector=Bootstrap.virtualMachineManager().attachingConnectors().stream()
                .filter(c->c.name().equals("com.sun.jdi.SharedMemoryAttach")).findFirst().orElseThrow();
        var options=connector.defaultArguments();
        options.get("name").setValue(args[0]);
        var vm=connector.attach(options);
        try{
            var classes=vm.classesByName("com.ashenrealms.rpg.listeners.WardenFight");
            if(classes.size()!=1)throw new IllegalStateException("expected one fight class");
            var method=classes.getFirst().methodsByName("warn","()V").getFirst();
            var code=method.bytecodes();
            if(code.length!=162 || (code[150]&255)!=185 || (code[161]&255)!=177)
                throw new IllegalStateException("unexpected bytecode");
            var point=method.variablesByName("p").getFirst();
            var request=vm.eventRequestManager().createBreakpointRequest(method.locationOfCodeIndex(150));
            var end=vm.eventRequestManager().createBreakpointRequest(method.locationOfCodeIndex(161));
            for(var r:List.of(request,end)){
                r.setSuspendPolicy(EventRequest.SUSPEND_EVENT_THREAD);
                r.enable();
            }
            Files.createFile(Path.of("attached"));
            int count=0;
            long deadline=System.nanoTime()+60_000_000_000L;
            while(!Files.exists(Path.of("observed")) && System.nanoTime()<deadline){
                var events=vm.eventQueue().remove(200);
                if(events==null)continue;
                try{
                    for(var e:events)if(e instanceof BreakpointEvent hit){
                        if(hit.request().equals(end)){
                            System.out.println("END");
                            count++;
                            continue;
                        }
                        var p=(ObjectReference)hit.thread().frame(0).getValue(point);
                        var type=p.referenceType();
                        var fields=List.of(type.fieldByName("x"),type.fieldByName("y"),type.fieldByName("z"));
                        var v=p.getValues(fields);
                        System.out.println(v.get(fields.get(0))+" "+v.get(fields.get(1))+" "+v.get(fields.get(2)));
                    }
                }finally{events.resume();}
            }
            if(!Files.exists(Path.of("observed")) || count!=96)throw new IllegalStateException( "pulses "+count);
        }finally{vm.dispose();}
    }
}
