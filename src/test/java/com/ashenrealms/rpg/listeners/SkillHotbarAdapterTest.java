package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.skills.PaperBridgeHarness;
import org.bukkit.NamespacedKey;
import org.bukkit.event.inventory.*;
import org.bukkit.event.player.*;
import org.bukkit.inventory.ItemStack;
import org.bukkit.persistence.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.*;
import java.util.*;
import java.util.concurrent.atomic.AtomicInteger;
import java.lang.reflect.Proxy;
import static com.ashenrealms.rpg.resources.ResourceType.*;
import static org.junit.jupiter.api.Assertions.*;

class SkillHotbarAdapterTest extends PaperBridgeHarness {
    record Stack(String type,int count,Map<String,Object> meta,SkillHotbar.Binding binding) {}
    final SkillHotbar layout=new SkillHotbar(catalog);
    final UUID issued=UUID.randomUUID();
    final Stack real=new Stack("map",7,Map.of("pages",List.of("a","b"),"enchants",Map.of("x",2)),null);
    List<SkillHotbar.Binding> plan(String race,String profession) {
        List<SkillHotbar.Binding> result=new ArrayList<>();
        for(int i=0;i<7;i++) result.add(layout.binding(caster.id(),issued,race,profession,i));
        return result;
    }
    final class Bag implements SkillHotbar.Bag<Stack> {
        final Stack[] slots=new Stack[36];final List<Stack> drops=new ArrayList<>();boolean accept;
        public Stack item(int i){return slots[i];}public void set(int i,Stack s){slots[i]=s;}
        public boolean marked(Stack s){return s.binding()!=null;}
        public boolean matches(Stack s,SkillHotbar.Binding b){return b.equals(s.binding());}
        public Stack icon(SkillHotbar.Binding b){return new Stack("icon",1,Map.of(),b);}
        public boolean drop(Stack s){if(accept)drops.add(s);return accept;}
    }
    @ParameterizedTest @CsvSource({"empty,true","full,true","full,false","utility,true"})
    void evacuatesWholeStacksInPriorityOrderAndRetriesWithoutLoss(String mode,boolean accept) {
        Bag bag=new Bag();bag.accept=accept;
        if(!mode.equals("empty"))Arrays.fill(bag.slots,real);
        if(mode.equals("utility"))bag.slots[7]=null;
        bag.slots[0]=real;bag.slots[1]=real;
        long original=Arrays.stream(bag.slots).filter(real::equals).count();
        var plan=plan("human","warden");
        assertEquals(accept,SkillHotbar.sync(bag,plan));
        if(!accept)assertSame(real,bag.slots[0]);
        if(mode.equals("empty")) {assertSame(real,bag.slots[9]);assertSame(real,bag.slots[10]);assertNull(bag.slots[7]);}
        if(mode.equals("utility"))assertSame(real,bag.slots[7]);
        assertEquals(original,Arrays.stream(bag.slots).filter(real::equals).count()+bag.drops.size());
        bag.accept=true;assertTrue(SkillHotbar.sync(bag,plan));
        List<Stack> first=Arrays.asList(bag.slots.clone());int dropped=bag.drops.size();
        assertTrue(SkillHotbar.sync(bag,plan));assertEquals(first,Arrays.asList(bag.slots));assertEquals(dropped,bag.drops.size());
        for(int i=0;i<7;i++)assertEquals(plan.get(i),bag.slots[i].binding());
    }
    @Test void characterStageGrantsTutorialRacialThenFullKitOnly() {
        assertTrue(plan(null,null).stream().allMatch(Objects::isNull));var tutorial=plan("human",null);
        assertEquals("tutorial_blade",tutorial.get(0).skill());assertTrue(tutorial.get(0).weapon());
        assertEquals("human_resolve",tutorial.get(5).skill());assertEquals(2,tutorial.stream().filter(Objects::nonNull).count());
        var full=plan("drakari","ranger");assertEquals(7,full.stream().distinct().count());assertEquals("basic_ranger",full.getFirst().skill());
        assertEquals("dragon_roar",full.get(5).skill());assertNull(layout.binding(caster.id(),issued,"human","warden",7));
    }
    @Test void typedPdcRejectsCopiedOwnerWrongSlotMissingWeaponFlagAndOldIssuance() {
        var tags=new HashMap<Object,Object>();
        var data=(PersistentDataContainer)Proxy.newProxyInstance(getClass().getClassLoader(),new Class[]{PersistentDataContainer.class},(p,m,a)->
                switch(m.getName()){case "set" -> tags.put(a[0],a[2]);case "get" -> tags.get(a[0]);case "has" ->tags.containsKey(a[0]);default->throw new AssertionError(m);});
        var paper=new PaperHotbar("ashenrpg");var b=plan("human","ranger").get(1);paper.stamp(data,b);assertTrue(paper.authentic(data,b));
        assertFalse(paper.authentic(data,new SkillHotbar.Binding(defender.id(),b.index(),b.skill(),issued)));
        assertFalse(paper.authentic(data,new SkillHotbar.Binding(caster.id(),b.index(),b.skill(),UUID.randomUUID())));
        assertFalse(paper.authentic(data,plan("human","ranger").get(2)));
        tags.clear();var weapon=plan("human",null).get(0);paper.stamp(data,weapon);assertTrue(paper.authentic(data,weapon));
        tags.put(new NamespacedKey("ashenrpg","skill_icon"),(byte)1);assertFalse(paper.authentic(data,weapon));
    }
    @ParameterizedTest @CsvSource({"0,true,true,false,true","3,true,true,false,true","6,true,true,false,true",
            "1,false,true,false,true","0,true,true,true,true","7,true,false,false,false","8,true,true,false,true"})
    void unifiedSwapOwnsOneDodgeAndHonorsUtilityAndExternalCancellation(int index,boolean eligible,boolean guarded,
            boolean cancelled,boolean expectedCancel) {
        var swap=new PlayerSwapHandItemsEvent(null,null,null);swap.setCancelled(cancelled);
        double before=value(caster,STA);AtomicInteger calls=new AtomicInteger();
        DodgeListener.dispatchSwap(swap,index,eligible,guarded,()->{calls.incrementAndGet();combatLife.dodge(caster.session(),false,0);});
        int attempts=!cancelled && index<7 && eligible?1:0;
        assertEquals(expectedCancel,swap.isCancelled());assertEquals(attempts,calls.get());assertEquals(before-25*attempts,value(caster,STA));
    }
    @Test void insufficientStaminaStillCancelsSwapAndLeavesTheWindupIntact() {
        var a=new com.ashenrealms.rpg.skills.SkillPorts.Actor(caster,"vanguard","human",1,100,100,0,Map.of());
        var windup=skills.casts().start(a,3,"heavy_strike").orElseThrow();
        pools.consume(caster.id(),STA,value(caster,STA));var e=new PlayerSwapHandItemsEvent(null,null,null);
        DodgeListener.dispatchSwap(e,2,true,true,()->assertFalse(combatLife.dodge(caster.session(),false,0)));
        assertTrue(e.isCancelled());assertSame(windup,skills.casts().windup(caster.session()));assertEquals(0,value(caster,STA));
    }
    @ParameterizedTest @EnumSource(value=ClickType.class,names={"LEFT","RIGHT","SHIFT_LEFT","SHIFT_RIGHT","DOUBLE_CLICK","NUMBER_KEY","SWAP_OFFHAND","DROP","CONTROL_DROP","MIDDLE"})
    void containerCraftBundleAndEquipmentClicksCheckSourceCursorAndDestinations(ClickType type) {
        assertTrue(SkillInventoryListener.clickBlocked(type,7,false,false,true,false,false,false));
        assertTrue(SkillInventoryListener.clickBlocked(type,7,false,true,false,true,false,false));
        assertTrue(SkillInventoryListener.clickBlocked(type,7,true,true,false,false,false,false));
        assertFalse(SkillInventoryListener.clickBlocked(type,7,false,false,false,false,false,false));
        if(type==ClickType.NUMBER_KEY)assertTrue(SkillInventoryListener.clickBlocked(type,6,false,false,false,false,false,false));
        if(type==ClickType.SWAP_OFFHAND)assertTrue(SkillInventoryListener.clickBlocked(type,-1,false,false,false,false,false,true));
        assertTrue(SkillInventoryListener.reserved(true,6));assertFalse(SkillInventoryListener.reserved(false,6));
    }
    static final class DummyStack extends ItemStack { @Override public ItemStack clone() { return this; } }
    @Test void hopperAndDeathDropsPreserveRealItemsAndProtectDisplayTransfers() {
        ItemStack protectedIcon=new DummyStack(),realItem=new DummyStack();
        var guard=new SkillInventoryListener(s->s==protectedIcon);
        var moved=new InventoryMoveItemEvent(null,protectedIcon,null,true) {
            @Override public ItemStack getItem(){return protectedIcon;}
        };
        guard.move(moved);assertTrue(moved.isCancelled());
        var drops=new ArrayList<>(List.of(protectedIcon,realItem,protectedIcon));guard.clearDrops(drops);
        assertEquals(1,drops.size());assertSame(realItem,drops.getFirst());
        assertTrue(SkillInventoryListener.displayBlocked(true,true));assertFalse(SkillInventoryListener.displayBlocked(true,false));
    }
    @Test void dragAndArmorStandRespectBothTransferDirections() {
        var icon=new DummyStack();var real=new DummyStack();
        var guard=new SkillInventoryListener(stack->stack==icon);
        var drag=new InventoryDragEvent(null,null,icon,false,Map.of());
        guard.drag(drag);assertTrue(drag.isCancelled());
        for(boolean taking:List.of(false,true)) {
            var stand=new PlayerArmorStandManipulateEvent(null,null,taking?real:icon,taking?icon:real,
                    org.bukkit.inventory.EquipmentSlot.HAND,org.bukkit.inventory.EquipmentSlot.HAND);
            guard.stand(stand);assertTrue(stand.isCancelled());
        }
    }
    @Test void craftingWithProtectedIngredientClearsResult() {
        var icon=new DummyStack();var cleared=new AtomicInteger();
        var inventory=(org.bukkit.inventory.CraftingInventory)Proxy.newProxyInstance(getClass().getClassLoader(),
                new Class[]{org.bukkit.inventory.CraftingInventory.class},(proxy,method,args)->switch(method.getName()) {
                    case "getMatrix" -> new ItemStack[]{null,icon};
                    case "setResult" -> {assertNull(args[0]);cleared.incrementAndGet();yield null;}
                    default -> throw new AssertionError(method);
                });
        new SkillInventoryListener(stack->stack==icon).craft(new PrepareItemCraftEvent(inventory,null,false));
        assertEquals(1,cleared.get());
    }
    @Test void protectedWorldDropIsCancelledAndUtilityDropIsAllowed() {
        var icon=new DummyStack();var real=new DummyStack();
        var guard=new SkillInventoryListener(stack->stack==icon);
        for(var stack:List.of(icon,real)) {
            var item=(org.bukkit.entity.Item)Proxy.newProxyInstance(getClass().getClassLoader(),
                    new Class[]{org.bukkit.entity.Item.class},(proxy,method,args)->{
                        if(method.getName().equals("getItemStack"))return stack;
                        throw new AssertionError(method);
                    });
            var event=new PlayerDropItemEvent(null,item);guard.drop(event);assertEquals(stack==icon,event.isCancelled());
        }
    }
}
