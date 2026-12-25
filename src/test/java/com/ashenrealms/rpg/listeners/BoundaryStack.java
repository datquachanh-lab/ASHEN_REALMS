package com.ashenrealms.rpg.listeners;
import com.ashenrealms.rpg.items.*;
import java.util.*;

// Offline only. Backing container from the existing PDC test; never a Bukkit inventory.
public final class BoundaryStack {
    private final WeaponMetadataTest container = new WeaponMetadataTest();
    public int writes;
    public BoundaryStack(UUID owner, UUID id, String template) {
        container.setup();
        container.tags.put("item_owner",owner.toString());
        container.tags.put("item_instance_id",id.toString());
        container.tags.put("item_template_id",template);
    }
    public int rev(){ return (Integer)container.tags.get("item_revision"); }
    public void apply(WeaponCustody before, int revision) {
        PaperAssetResolver.compareAndSet(container.pdc,before,revision);
        writes++;
    }
}
