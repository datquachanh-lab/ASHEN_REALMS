package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.CharacterGender;
import com.ashenrealms.rpg.character.IdentitySnapshot;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.race.Race;
import java.nio.file.Path;
import java.util.UUID;

/** Synthetic snapshots only. Does not emulate ItemStack, rendering or packet delivery. */
public final class WornKeyCheck {
    public static void main(String[] args) throws Exception {
        var jar = Path.of(args[0]).toRealPath();
        for (var c : new Class<?>[]{PaperWeapons.class,RegaliaViews.class,WeaponCustody.class}) {
            if (!Path.of(c.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath().equals(jar))
                throw new AssertionError(c);
        }
        var owner = new UUID(1,5);
        for (int i=1; i<args.length; i+=2) {
            String template=args[i];
            var slot=EquipmentSlot.valueOf(args[i+1]);
            if (!slot.isArmor()) {
                if (RegaliaViews.position(slot)!=null) throw new AssertionError(slot);
                continue;
            }
            int index=switch(slot) {
                case HELMET -> 39;
                case CHESTPLATE -> 38;
                case LEGGINGS -> 37;
                case BOOTS -> 36;
                default -> throw new AssertionError(slot);
            };
            var instance=new UUID(2,index);
            for (var race:Race.values()) for (var role:PlayerClass.values()) for (var gender:CharacterGender.values()) {
                var snap=new IdentitySnapshot(owner,2,9,1,race,role,gender);
                for (var tier:Tier.values()) {
                    int rev=tier.getValue()+1;
                    var item=new ItemInstance(instance,owner,template,Rarity.COMMON,tier,
                            new DurabilityState(80,80),rev,0,SocketState.EMPTY,2);
                    var live=new WeaponCustody(owner,2,9,index,instance,template,rev);
                    var old=new WeaponCustody(owner,2,9,index,instance,template,rev-1);
                    var layer=PaperWeapons.verifiedLayer(slot,snap,item,live);
                    if (layer==null || PaperWeapons.verifiedLayer(slot,snap,item,old)!=null ||
                            !layer.equals(RegaliaViews.layer(true,true,layer,null)) ||
                            RegaliaViews.layer(true,false,layer,null)!=null ||
                            RegaliaViews.layer(false,true,layer,null)!=null) throw new AssertionError(live);
                    System.out.println(template+" "+race.getId()+" "+role.getId()+" "+gender+" "+tier.getValue()+" "+layer);
                }
            }
        }
    }
}
