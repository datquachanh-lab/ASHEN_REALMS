package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.skills.*;
import java.util.*;

/** Server-side slot bindings and item movement on the inventory owner thread. */
public final class SkillHotbar {
    public record Binding(UUID owner,int index,String skill,UUID issuance,long generation) {
        public Binding(UUID owner,int index,String skill,UUID issuance) {
            this(owner,index,skill,issuance,0);
        }
        public boolean weapon() { return index==0; }
    }
    private final Map<String,String> slots=new HashMap<>();
    public SkillHotbar(SkillCatalog catalog) {
        for (var definition:catalog.definitions())
            slots.put(definition.ownerId()+"/"+definition.slot(),definition.id());
    }
    public Binding binding(UUID owner,UUID issuance,String race,String profession,int index) {
        if (race==null || index<0 || index>6) return null;
        String id=index==0 && profession==null?"tutorial_blade":slots.get((index==5?race:profession)+"/"+(index+1));
        return id==null?null:new Binding(owner,index,id,issuance);
    }
    public interface Bag<T> {
        // A cursor stack can need its original slot back when Paper closes the menu.
        default boolean carrying() { return false; }
        default boolean occupiedByWeapon(T item) { return false; }
        T item(int index);
        void set(int index,T item);
        boolean marked(T item);
        boolean matches(T item,Binding expected);
        T icon(Binding expected);
        // A full player inventory defers the binding. Keep the physical stack in place.
        default boolean drop(T item) { return false; }
    }
    /** Empty stacks are represented by null. Failed drops leave the original stack and metadata in place. */
    public static <T> boolean sync(Bag<T> bag,List<Binding> bindings) {
        if (bag.carrying()) return false;
        List<T> originals=new ArrayList<>(7);
        ArrayDeque<Integer> destinations=new ArrayDeque<>();
        for (int i=0;i<7;i++) originals.add(bag.item(i));
        for (int n=0;n<29;n++) {
            int i=n<27?9+n:7+n-27;
            if(bag.item(i)==null)destinations.add(i);
        }
        boolean complete=true;
        for (int index=0;index<7;index++) {
            T original=originals.get(index);
            if(!Objects.equals(original,bag.item(index))) { complete=false;continue; }
            Binding expected=bindings.get(index);
            if (index==0 && original!=null && bag.occupiedByWeapon(original)) continue;
            if(original!=null && !bag.marked(original)) {
                while(!destinations.isEmpty() && bag.item(destinations.peek())!=null)destinations.remove();
                if(!destinations.isEmpty())bag.set(destinations.remove(),original);
                else if(!bag.drop(original)) { complete=false;continue; }
                bag.set(index,null);original=null;
            }
            if(expected==null) { if(original!=null)bag.set(index,null); }
            else if(original==null || !bag.matches(original,expected))bag.set(index,bag.icon(expected));
        }
        return complete;
    }
    public static boolean swap(boolean externalCancel,int slot,boolean eligible,boolean protectedHand,Runnable dodge) {
        if (externalCancel) return true;
        boolean attempt=slot>=0 && slot<7 && eligible;
        if (attempt) dodge.run();
        return attempt || protectedHand;
    }
    public static final class Input {
        private record Key(UUID id,int index,boolean left) {}
        private final Set<Key> seen=new HashSet<>();
        private int tick;
        public boolean admit(int currentTick,UUID owner,int index,boolean left,boolean main,Binding expected,boolean matches) {
            if (tick!=currentTick) { seen.clear(); tick=currentTick; }
            return main && matches && expected!=null && expected.owner().equals(owner) && expected.index()==index
                    && (left?index==0:index>=1 && index<=6) && seen.add(new Key(owner,index,left));
        }
    }
}
