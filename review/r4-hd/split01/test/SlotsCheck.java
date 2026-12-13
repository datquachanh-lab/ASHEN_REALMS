package com.ashenrealms.rpg.appearance;
import java.util.*;
public class SlotsCheck {
 public static void main(String[] args) {
  Random rng = new Random(49);
  for(int i=0;i<500;i++) {
   List<UUID> people=new ArrayList<>();
   for(int j=0;j<=18;j++){
    UUID id;
    do { id=UUID.nameUUIDFromBytes(Long.toString(rng.nextLong()).getBytes(java.nio.charset.StandardCharsets.US_ASCII)); }
    while(i<18 && R4Roster.slot(id)!=i);
    people.add(id);
   }
   UUID self=people.getFirst();
   var v=new ViewerSlots(self);
   Set<Integer> used=new HashSet<>();
   used.add(R4Roster.slot(self));
   for (UUID p:people.subList(1,18)) {
    int natural=R4Roster.slot(p);
    UUID projected=v.add(p);
    if (!used.contains(natural) && !projected.equals(p)) throw new AssertionError();
    if (R4Roster.slim(natural)!=R4Roster.slim(R4Roster.slot(projected))
       && used.stream().filter(k->R4Roster.slim(k)==R4Roster.slim(natural)).count()!=9) throw new AssertionError();
    if(!used.add(R4Roster.slot(projected)) || !projected.equals(v.add(p)))throw new AssertionError();
   }
   try {v.add(people.getLast());throw new AssertionError();}catch(IllegalStateException expected){}
   var snapshot=new HashMap<>(v.snapshot());
   if(!self.equals(snapshot.get(self)))throw new AssertionError();
   var removed=people.get(3);v.remove(removed);snapshot.remove(removed);
   if(!v.snapshot().equals(snapshot))throw new AssertionError();
   v.add(people.getLast());
   if(!v.snapshot().entrySet().containsAll(snapshot.entrySet()))throw new AssertionError();
  }
  System.out.println("PASS 500 artificial rosters, 18 seats, 19th rejected, existing assignments stable on replacement");
 }
}
