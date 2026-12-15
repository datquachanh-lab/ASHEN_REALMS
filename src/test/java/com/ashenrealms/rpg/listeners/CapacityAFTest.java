package com.ashenrealms.rpg.listeners;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
class CapacityAFTest {
 record Item(int id,int count,int rev,SkillHotbar.Binding icon){}
 static class Bag implements SkillHotbar.Bag<Item>{
  Item[] slots=new Item[36]; int writes;
  public Item item(int i){return slots[i];}
  public void set(int i,Item s){slots[i]=s;writes++;}
  public boolean marked(Item s){return s.icon()!=null;}
  public boolean matches(Item s,SkillHotbar.Binding b){return b.equals(s.icon());}
  public Item icon(SkillHotbar.Binding b){return new Item(-1,1,0,b);}
 }
 @Test void capacityAndReissue(){
  var id=new UUID(1,1);
  var now=new ArrayList<SkillHotbar.Binding>();
  var old=new ArrayList<SkillHotbar.Binding>();
  for(int i=0;i<7;i++){
   now.add(new SkillHotbar.Binding(id,i,"skill"+i,new UUID(1,2),1));
   old.add(new SkillHotbar.Binding(id,i,"skill"+i,new UUID(1,1),1));
  }
  int cases=0;
  for(int mask=0;mask<16384;mask++)for(int free=0;free<=7;free++){
   Bag bag=new Bag(); Item[] originals=new Item[36];
   int real=0;
   for(int i=0;i<36;i++){
    Item it=new Item(i,i%2==0?1:64,100+i,null);
    if(i<7) switch((mask>>(2*i))&3){
     case 0 -> it=null;
     case 1 -> it=bag.icon(old.get(i));
     case 2 -> it=bag.icon(now.get(i));
     case 3 -> real++;
    }
    bag.slots[i]=it;
   }
   for(int k=0;k<free;k++)bag.slots[7+(mask+11*k)%29]=null;
   originals=bag.slots.clone();
   assertEquals(real<=free,SkillHotbar.sync(bag,now));
   int used=0;
   for(int i=0;i<7;i++){
    if(originals[i]!=null && originals[i].icon()==null && ++used>free)
      assertSame(originals[i],bag.slots[i]);
    else assertEquals(now.get(i),bag.slots[i].icon());
   }
   int first=bag.writes;
   assertEquals(real<=free,SkillHotbar.sync(bag,now));
   assertEquals(first,bag.writes);
   for(int j=7;j<36;j++)if(originals[j]!=null)assertSame(originals[j],bag.slots[j]);
   for(Item it:bag.slots)if(it!=null && it.icon()==null){
    assertSame(originals[it.id()],it);
    originals[it.id()]=null;
   }
   for(Item left:originals)assertTrue(left==null||left.icon()!=null);
   cases++;
  }
  assertEquals(131072,cases);
 }
}