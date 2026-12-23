package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import java.util.*;
import java.util.logging.Level;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.player.*;
import org.bukkit.inventory.EquipmentSlot;
import org.bukkit.metadata.FixedMetadataValue;

/** Server-owned quest givers. No editing terrain or forcing chunks to load. */
final class ValtheraGivers implements Listener, AutoCloseable {
    private final PaperCombat combat;
    private final PaperSkills skills;
    private final Valthera rules;
    private final Sylvaris forest;
    private final Khazrund mines;
    private final FrontierRoute route;
    private final ValtheraJournal journal;
    private final Map<Valthera.Giver,Villager> active=new HashMap<>();
    private final Set<UUID> pending=new HashSet<>();
    private final Set<com.ashenrealms.rpg.character.GuildManager.Member> inquiries=new HashSet<>();
    private volatile boolean closed;
    final EternalCouncil.Cycle cycle;
    final boolean heritageEnabled;
    final FactionReputation reputation;
    final AshenSurge surge;
    final CouncilSeason season;
    private record Donation(FactionReputation.Quote quote,com.ashenrealms.rpg.skills.SkillPorts.Life life,int tick){}
    private final Map<UUID,Donation> donations=new HashMap<>();
    private record Flame(com.ashenrealms.rpg.skills.SkillPorts.Life life,long generation,int tick){}
    private final Map<UUID,Flame> flames=new HashMap<>();
    record Offer(EternalCouncil.Altar altar,long gen,Life visit,int tick){
        boolean accepts(EternalCouncil.Altar target,long generation,Life current,int now){
            return visit.equals(current) && gen==generation && altar.equals(target)
                    && Integer.compareUnsigned(now-tick,200)<=0;
        }
    }
    private final Map<UUID,Offer> offers=new HashMap<>();

    ValtheraGivers(PaperCombat combat,PaperSkills skills,Valthera rules,Sylvaris forest,Khazrund mines) {
        this(combat,skills,rules,forest,mines,null);
    }
    ValtheraGivers(PaperCombat combat,PaperSkills skills,Valthera rules,Sylvaris forest,Khazrund mines,FrontierRoute route) {
        this.route=route;
        this.mines=mines;
        this.forest=forest;
        this.combat=combat;
        this.skills=skills;
        var cfg=combat.plugin.getConfig();
        heritageEnabled=cfg.getBoolean("progression.heritage-quests",false);
        cycle=cfg.getBoolean("eternal-council.enabled",false)
                ?new EternalCouncil.Cycle(cfg.getString("eternal-council.cycle"),cfg.getInt("eternal-council.quorum")):null;
        reputation=cycle!=null && cfg.getBoolean("eternal-council.reputation",false)
                ?new FactionReputation(combat.plugin.getDatabaseManager()):null;
        this.rules=rules;
        journal=new ValtheraJournal(combat.plugin.getDatabaseManager(),rules,combat.plugin.getCharacterManager()::syncCachedGold,
                cfg.getBoolean("eternal-council.aetherion-raid",false));
        var effects=java.util.EnumSet.noneOf(EternalCouncil.Ending.class);
        if(cfg.getBoolean("eternal-council.endless-tower",false))effects.add(EternalCouncil.Ending.MORTAL_FREEDOM);
        if(cfg.getBoolean("eternal-council.divine-ascension",false))effects.add(EternalCouncil.Ending.DIVINE_ASCENSION);
        if(cfg.getBoolean("eternal-council.ashen-surge",false))effects.add(EternalCouncil.Ending.SHATTERED_REBIRTH);
        if(cfg.getBoolean("eternal-council.eternal-seal",false) && cfg.getBoolean("progression.passive-recovery",true))
            effects.add(EternalCouncil.Ending.ETERNAL_SEAL);
        season=cycle!=null && !effects.isEmpty()?new CouncilSeason(combat.plugin.getDatabaseManager(),cycle,effects):null;
        surge=season!=null && effects.contains(EternalCouncil.Ending.SHATTERED_REBIRTH)?new AshenSurge(season):null;
        if(season!=null)refreshSeason();
    }
    private java.util.concurrent.CompletableFuture<EternalCouncil.Ending> refreshSeason(){
        return season.refresh().whenComplete((active,error)->{
            if(error!=null)combat.plugin.getLogger().log(Level.WARNING,"Council effect unavailable",error);
            else if(active!=null)combat.plugin.getLogger().info("Council effect active · "+cycle.id()+" · "+active.id);
        });
    }
    private void forget(Player player){
        donations.remove(player.getUniqueId());
        offers.remove(player.getUniqueId());
        flames.remove(player.getUniqueId());
    }
    @EventHandler public void quit(PlayerQuitEvent event){forget(event.getPlayer());}
    @EventHandler public void changed(PlayerChangedWorldEvent event){
        var p=event.getPlayer();
        forget(p);
        if(!closed && cycle!=null && combat.dawnwatchEnabled() && TowerPortal.FINALE.equals(p.getWorld().getName()))
            p.sendMessage("§6Eternal Nexus · §f/ashen quest để xem bốn kết cục và phiếu của bạn. §b/ashen tower để về Nexus.");
    }
    java.util.concurrent.CompletableFuture<List<String>> councilGuide(UUID id,long gen){
        if(cycle==null)return java.util.concurrent.CompletableFuture.completedFuture(
                List.of("§eHội đồng chưa mở. Gõ /ashen tower để về Nexus."));
        return journal.councilGuide(id,gen,route,cycle).thenApply(result->CouncilGuide.lines(cycle,result,season));
    }
    @EventHandler(priority=EventPriority.NORMAL,ignoreCancelled=true)
    public void tribute(PlayerInteractEvent event){
        if(closed||reputation==null||!combat.dawnwatchEnabled()
                ||event.getAction()!=org.bukkit.event.block.Action.RIGHT_CLICK_BLOCK)return;
        var b=event.getClickedBlock();
        if(b==null||b.getType()!=Material.LECTERN)return;
        int floor=FactionReputation.desk(b.getWorld().getName(),b.getX(),b.getY(),b.getZ());
        if(floor==0)return;
        event.setCancelled(true);
        if(event.getHand()!=EquipmentSlot.HAND)return;
        var p=event.getPlayer();
        var id=p.getUniqueId();
        var life=skills.admittedLife(p);
        var data=combat.data(p);
        if(life==null||data==null||p.isDead()||p.getGameMode()!=GameMode.SURVIVAL||p.getWorld()!=b.getWorld()
                ||p.getLocation().distanceSquared(b.getLocation().add(.5,.5,.5))>25
                ||combat.plugin.getResourceManager().isCustodyPending(id)||pending.contains(id))return;
        if(!data.hasPlayerClass()||!data.isTutorialCompleted()||data.getLevel()<20){
            p.sendMessage("§eChọn lớp, hoàn tất hướng dẫn và đạt cấp 20 để gia nhập phe.");return;
        }
        if(!p.getInventory().getItemInMainHand().getType().isAir()){
            p.sendMessage("§eChọn ô trống rồi nhấp phải để xem danh vọng.");return;
        }
        long gen=data.generation();
        var offer=donations.remove(id);
        var accepted=p.isSneaking() && offer!=null && offer.life.equals(life) && offer.quote.floor()==floor
                && Integer.compareUnsigned(Bukkit.getCurrentTick()-offer.tick,200)<=0 ? offer.quote:null;
        pending.add(id);
        reputation.view(id,gen,floor,accepted).whenComplete((result,error)->{
            if(error!=null)combat.plugin.getLogger().log(Level.WARNING,"Reputation "+id+" generation "+gen,error);
            if(closed||!combat.plugin.isEnabled())return;
            Bukkit.getScheduler().runTask(combat.plugin,()->{
                pending.remove(id);
                if(closed||!p.isOnline()||p.isDead()||!life.equals(skills.admittedLife(p))
                        ||combat.data(p)==null||combat.data(p).generation()!=gen)return;
                if(error!=null){p.sendMessage("§cChưa đối soát được danh vọng. Hãy liên hệ quản trị viên.");return;}
                if(result.faction()==null){p.sendMessage("§eChọn phe tại sáu bục dọc Z −24 trước khi hiến nạp.");return;}
                p.sendMessage("§6"+result.faction().title+" §f· "+result.points()+" danh vọng · Guardian "+result.guardians()+"/7");
                p.sendMessage("§bHôm nay · Săn quái thường hoặc tinh anh chênh tối đa 5 cấp · "+result.hunts()+"/5 · +10 danh vọng");
                if(result.donated()){
                    p.sendMessage(result.paid()?"§aĐã hiến 4 nguyên liệu tầng "+floor+" · +5 danh vọng":"§eĐã hiến hôm nay. Hẹn lại lúc 0 giờ Việt Nam.");
                    return;
                }
                var quote=result.quote();
                p.sendMessage("§eTầng "+floor+" · "+FactionReputation.material(floor)+" · Có "+quote.balance()+" · Cần 4 · +5 danh vọng");
                if(quote.balance()<FactionReputation.COST)return;
                if(accepted!=null){p.sendMessage("§eDữ liệu đã đổi, chưa trừ nguyên liệu. Đọc lại rồi xác nhận.");return;}
                donations.put(id,new Donation(quote,life,Bukkit.getCurrentTick()));
                p.sendMessage("§eGiữ Shift và nhấp phải lại cùng bục trong 10 giây để hiến. Mỗi ngày một lần cho cả bảy tầng.");
            });
        });
    }
    @EventHandler(priority=EventPriority.NORMAL,ignoreCancelled=true)
    public void heritage(PlayerInteractEvent event){
        if(closed || !heritageEnabled || !combat.dawnwatchEnabled()
                || event.getAction()!=org.bukkit.event.block.Action.RIGHT_CLICK_BLOCK)return;
        var block=event.getClickedBlock();
        if(block==null)return;
        var world=block.getWorld();
        var quest=Heritage.at(world.getName());
        if(quest==null)return;
        int site=quest.index(block.getX(),block.getY(),block.getZ(),block.getType().name());
        if(site<0)return;
        event.setCancelled(true);
        if(event.getHand()!=EquipmentSlot.HAND)return;
        var p=event.getPlayer();
        var id=p.getUniqueId();
        var data=combat.data(p);
        var life=skills.admittedLife(p);
        if(life==null || data==null || p.isDead() || p.getWorld()!=world || p.getGameMode()!=GameMode.SURVIVAL
                || p.getLocation().distanceSquared(block.getLocation().add(.5,.5,.5))>25
                || combat.plugin.getResourceManager().isCustodyPending(id) || pending.contains(id))return;
        if(data.getRace()!=quest.race || data.getLevel()<quest.minLevel || !data.hasPlayerClass() || !data.isTutorialCompleted()){
            p.sendMessage("§e"+quest.title+" · "+quest.race+" · Cấp "+quest.minLevel+" · Cần hoàn tất hướng dẫn và chọn lớp.");
            return;
        }
        if(!p.getInventory().getItemInMainHand().getType().isAir()){
            p.sendMessage("§eChọn ô trống rồi nhấp phải để làm nhiệm vụ chủng tộc.");return;
        }
        long gen=data.generation();
        int now=Bukkit.getCurrentTick();
        Flame flame=flames.get(id);
        boolean carried=flame!=null && flame.life.equals(life) && flame.generation==gen
                && Integer.compareUnsigned(now-flame.tick,600)<=0;
        pending.add(id);
        journal.heritage(id,gen,quest,site,forest,route,carried).whenComplete((result,error)->{
            if(error!=null)combat.plugin.getLogger().log(Level.WARNING,"Heritage "+id+" generation "+gen,error);
            if(closed || !combat.plugin.isEnabled())return;
            Bukkit.getScheduler().runTask(combat.plugin,()->{
                pending.remove(id);
                if(closed || !p.isOnline() || !life.equals(skills.admittedLife(p)) || combat.data(p)==null
                        || combat.data(p).generation()!=gen || p.getWorld()!=world || p.isDead())return;
                if(error!=null){p.sendMessage("§cChưa xác minh được nhiệm vụ chủng tộc.");return;}
                if(result.ignited())flames.put(id,new Flame(life,gen,now));
                if(site==2)flames.remove(id);
                p.sendMessage("§6"+quest.title+" §f· "+result.message());
            });
        });
    }
    @EventHandler(priority=EventPriority.NORMAL,ignoreCancelled=true)
    public void council(PlayerInteractEvent event){
        if(closed || cycle==null || !combat.dawnwatchEnabled()
                || event.getAction()!=org.bukkit.event.block.Action.RIGHT_CLICK_BLOCK)return;
        var block=event.getClickedBlock();
        if(block==null || block.getType()!=Material.LECTERN)return;
        var world=block.getWorld();
        var altar=EternalCouncil.Altar.at(world.getName(),block.getX(),block.getY(),block.getZ());
        if(altar==null)return;
        event.setCancelled(true);
        if(event.getHand()!=EquipmentSlot.HAND)return;
        Player p=event.getPlayer();
        UUID id=p.getUniqueId();
        var visit=skills.admittedLife(p);
        var data=combat.data(p);
        if(data==null || visit==null || p.isDead() || p.getWorld()!=world
                || p.getGameMode()!=GameMode.SURVIVAL || p.getLocation().distanceSquared(block.getLocation().add(.5,.5,.5))>25
                || combat.plugin.getResourceManager().isCustodyPending(id) || pending.contains(id))return;
        if(!p.getInventory().getItemInMainHand().getType().isAir()){
            p.sendMessage("§eChọn ô trống rồi nhấp phải bục để đọc lời thề.");return;
        }
        long gen=data.generation();
        if(gen<=0 || data.getLevel()<20 || !data.hasPlayerClass() || !data.isTutorialCompleted()){
            p.sendMessage("§eHội đồng yêu cầu hoàn tất hướng dẫn, chọn lớp và đạt cấp 20.");return;
        }
        var offer=offers.remove(id);
        boolean confirm=p.isSneaking() && offer!=null && offer.accepts(altar,gen,visit,Bukkit.getCurrentTick());
        pending.add(id);
        journal.council(id,gen,route,cycle,altar,confirm).thenCompose(result->{
            if(season!=null && result.winner()!=null && result.recorded())
                return refreshSeason().handle((effect,failure)->result);
            return java.util.concurrent.CompletableFuture.completedFuture(result);
        }).whenComplete((result,error)->{
            if(error!=null)combat.plugin.getLogger().log(Level.WARNING,"Council "+id+" generation "+gen,error);
            if(closed || !combat.plugin.isEnabled())return;
            Bukkit.getScheduler().runTask(combat.plugin,()->{
                pending.remove(id);
                if(closed || !p.isOnline() || !visit.equals(skills.admittedLife(p)) || combat.data(p)==null
                        || combat.data(p).generation()!=gen || p.getWorld()!=world || p.isDead())return;
                if(error!=null){p.sendMessage("§cChưa xác minh được lựa chọn. Hãy liên hệ quản trị viên.");return;}
                if(altar.faction()!=null && result.faction()!=null){
                    p.sendMessage("§6Phe đã chọn · "+result.faction().title+" §f· "+result.faction().aligned.title);
                    if(reputation!=null)p.sendMessage("§bGõ /ashen reputation để xem tiến độ. Hiến nguyên liệu tại các bục Z −32.");
                    return;
                }
                if(altar.choice()!=null){
                    int total=result.counts().values().stream().mapToInt(Integer::intValue).sum();
                    p.sendMessage("§6Hội đồng · "+cycle.id()+" §f· "+total+" phiếu · Ngưỡng "+cycle.quorum());
                    if(result.needsRaid()){
                        p.sendMessage(CouncilGuide.RAID_REQUIRED);
                        p.sendMessage(AetherionRaid.GUIDE);
                        return;
                    }
                    if(result.accountVoted())p.sendMessage(CouncilGuide.ballot(result));
                    if(result.winner()!=null){
                        p.sendMessage("§6Kết cục · "+result.winner().title+" §f· "+result.winner().story);
                        if(season!=null && season.active(EternalCouncil.Ending.MORTAL_FREEDOM)){
                            journal.endless(id,gen,route,season).whenComplete((step,failed)->{
                                if(closed || !combat.plugin.isEnabled())return;
                                Bukkit.getScheduler().runTask(combat.plugin,()->{
                                    if(closed || !p.isOnline() || !visit.equals(skills.admittedLife(p)) || combat.data(p)==null
                                            || combat.data(p).generation()!=gen || p.getWorld()!=world || p.isDead())return;
                                    if(failed!=null)p.sendMessage("§cKhông xác minh được tiến độ Tháp Vô Tận.");
                                    else p.sendMessage("§d"+step.label()+" §f· Tại đúng tầng, gõ /ashen hunt endless để tới ô giữa. Đứng trên hắc diện thạch khóc rồi gõ /ashen hunt join.");
                                });
                            });
                        }
                        CouncilGuide.outcome(result,season).forEach(p::sendMessage);
                        if(result.recorded())Bukkit.broadcast(Component.text("Eternal Nexus · "+result.winner().title,NamedTextColor.GOLD));
                        return;
                    }
                    if(total>=cycle.quorum())p.sendMessage("§eĐang hòa, chờ phiếu tiếp theo.");
                    if(!result.canVote() || confirm)return;
                }
                offers.put(id,new Offer(altar,gen,visit,Bukkit.getCurrentTick()));
                p.sendMessage("§6"+altar.title()+" §f· "+(altar.faction()!=null?"Ủng hộ "+altar.faction().aligned.title:altar.choice().story));
                if(altar.choice()!=null)p.sendMessage(CouncilGuide.preview(altar.choice(),season));
                p.sendMessage("§eGiữ Shift và nhấp phải lại trong 10 giây để chốt. "+
                        (altar.faction()!=null?"Một phe mỗi đời nhân vật.":"Một phiếu mỗi tài khoản trong mùa."));
            });
        });
    }
    private static Location site(World w,Valthera.Giver giver) {
        for(int r=0;r<=3;r++) for(int dy:new int[]{0,1,-1,2,-2})
            for(int dx=-r;dx<=r;dx++) for(int dz=-r;dz<=r;dz++) {
                if (Math.max(Math.abs(dx),Math.abs(dz))!=r) continue;
                int x=giver.x()+dx,y=giver.y()+dy,z=giver.z()+dz;
                if (!w.isChunkLoaded(x>>4,z>>4) || !w.getBlockAt(x,y-1,z).getType().isOccluding()
                        || !w.getBlockAt(x,y,z).getType().isAir() || !w.getBlockAt(x,y+1,z).getType().isAir()) continue;
                var at=new Location(w,x+.5,y,z+.5);
                if (w.getWorldBorder().isInside(at)) return at;
            }
        return null;
    }
    void refresh(World w,List<Location> viewers) {
        boolean syl=forest!=null && Sylvaris.WORLD.equals(w.getName());
        boolean mine=mines!=null && Khazrund.WORLD.equals(w.getName());
        var frontier=route==null?null:route.world(w.getName());
        boolean hub=TowerPortal.HUB.equals(w.getName()) && combat.dawnwatchEnabled();
        if(!hub && frontier==null && !mine && !syl && !TowerPortal.FLOORS.getFirst().equals(w.getName()))return;
        for (var giver:hub?NexusDesk.ALL:frontier!=null?frontier.givers():mine?mines.givers():syl?forest.givers():rules.residents()) {
            var previous=active.get(giver);
            var center=new Location(w,giver.x(),giver.y(),giver.z());
            boolean nearby=viewers.stream().anyMatch(p->p.getWorld()==w && p.distanceSquared(center)<48*48);
            if (previous!=null) {
                if (nearby && previous.isValid() && previous.getWorld()==w
                        && previous.getLocation().distanceSquared(center)<36) continue;
                previous.remove();
                active.remove(giver);
            }
            if (!nearby) continue;
            var at=site(w,giver);
            if (at==null) continue;
            var npc=w.spawn(at,Villager.class,v->{
                v.setMetadata("NPC",new FixedMetadataValue(combat.plugin,true));
                v.setPersistent(false);
                v.setAI(false);
                v.setInvulnerable(true);
                v.setSilent(true);
                v.setCollidable(false);
                v.setGravity(false);
                v.setAdult();
                v.setAgeLock(true);
                v.setProfession(giver.id().equals("npc_world_01_merchant")?Villager.Profession.FARMER:
                        giver.id().equals("npc_world_01_vault")?Villager.Profession.TOOLSMITH:
                        giver.id().endsWith("blacksmith")?Villager.Profession.WEAPONSMITH:
                        giver.id().endsWith("gatekeeper")?Villager.Profession.ARMORER:Villager.Profession.LIBRARIAN);
                String hint=!hub && NexusDesk.floorForge(w.getName(),giver)?" · Shift + chuột phải mở Lò Rèn":"";
                v.customName(Component.text(giver.name()+hint,NamedTextColor.GOLD));
                v.setCustomNameVisible(true);
            });
            if (npc.isValid()) active.put(giver,npc);
        }
    }
    @EventHandler(priority=EventPriority.HIGHEST,ignoreCancelled=true)
    public void preventTransport(org.bukkit.event.vehicle.VehicleEnterEvent event) {
        if (event.getEntered() instanceof Villager v && active.containsValue(v)) event.setCancelled(true);
    }
    boolean owns(Entity entity) {
        return !closed && entity instanceof Villager v && active.containsValue(v);
    }
    @EventHandler(priority=EventPriority.HIGHEST)
    public void interact(PlayerInteractEntityEvent event) {
        if (!(event.getRightClicked() instanceof Villager v)) return;
        for (var e:active.entrySet()) if (v.equals(e.getValue())) {
            boolean allowed=!event.isCancelled();
            event.setCancelled(true);
            if (allowed && event.getHand()==EquipmentSlot.HAND) talk(event.getPlayer(),v,e.getKey());
            return;
        }
    }
    private void service(Player p,NexusDesk desk){
        var row=combat.data(p);
        if(row==null || row.generation()<=0 || combat.key(p)==null || pending.contains(p.getUniqueId())
                || combat.plugin.getResourceManager().isCustodyPending(p.getUniqueId())
                || combat.plugin.getDatabaseManager().requiresReconciliation())return;
        switch(desk){
            case MARKET -> combat.auction(p,new String[0]);
            case GUILD -> combat.guild(p,row.getGuildId()==null?new String[]{"guild"}:new String[]{"guild","vault"});
            case GUIDE -> p.sendMessage("§e"+NexusDesk.guide(row.isTutorialCompleted(),row.hasPlayerClass(),
                    row.isTutorialCompleted()?null:skills.trainingHint(p)));
            case ENVOY -> p.sendMessage(cycle==null?"§eHội đồng chưa mở.":
                    "§6Hội đồng · §fHoàn thành hướng dẫn, chọn lớp và đạt cấp 20. Đến sáu bục tại Z −24, chọn tay trống và nhấp phải để đọc lời thề.");
            case ARCHIVE -> {
                var cmd=combat.plugin.getCommand("ashen");
                if(cmd!=null)cmd.execute(p,"ashen",new String[]{"quest","relics"});
                p.sendMessage(reputation==null?"§eSổ danh vọng chưa mở.":
                    "§6Danh vọng · §fBảy bục tại Z −32 tương ứng bảy tầng. Nhấp phải bằng tay trống để tra cứu. Chỉ giữ Shift khi muốn xác nhận hiến nạp.");
            }
            case TRAVEL,FORGE -> {
                var cmd=combat.plugin.getCommand("ashen");
                if(cmd==null)p.sendMessage("§eDịch vụ chưa sẵn sàng.");
                else cmd.execute(p,"ashen",new String[]{desk==NexusDesk.TRAVEL?"tower":"blacksmith"});
            }
        }
    }
    private void wallet(Player p,Villager v){
        var visit=skills.admittedLife(p);
        var member=skills.guild.member(p);
        var db=combat.plugin.getDatabaseManager();
        if(visit==null||member==null||pending.contains(p.getUniqueId())||db.requiresReconciliation()){
            p.sendMessage("§eHoàn thành hướng dẫn, chọn lớp và đợi nhân vật sẵn sàng.");
            return;
        }
        if(!inquiries.add(member))return;
        db.forGeneration(member.id(),member.generation(),c->
            com.ashenrealms.rpg.database.DawnwatchWallet.read(c,member.id(),member.generation())
        ).whenComplete((balance,error)->{
            if(closed||!combat.plugin.isEnabled())return;
            Bukkit.getScheduler().runTask(combat.plugin,()->{
                inquiries.remove(member);
                if(closed||!visit.equals(skills.admittedLife(p))||!member.equals(skills.guild.member(p))||!v.isValid()||p.getWorld()!=v.getWorld()
                        ||p.getLocation().distanceSquared(v.getLocation())>25||!p.hasLineOfSight(v))return;
                if(error!=null||db.requiresReconciliation()){
                    p.sendMessage("§cElena chưa xác minh được số dư. Hãy thử lại sau.");
                    return;
                }
                p.sendMessage("§6Elena · Ví Valthera §f"+balance.gold()+" vàng §7(gold)");
                p.sendMessage("§fMảnh sắt × "+balance.iron()+" §7(mat_floor_01)");
                p.sendMessage("§fLõi đá × "+balance.moss()+" §7(mat_floor_02)");
                p.sendMessage("§fĐá nâng cấp T1 × "+balance.stones()+" §7(stone_t1)");
                p.sendMessage("§eĐứng cách nhau tối đa 8 khối. Hai bên cần xác nhận. Đấu giá tại Nexus.");
                p.sendMessage(Component.text("/trade <tên> <mã đưa> <số> <mã nhận> <số>",NamedTextColor.AQUA)
                        .clickEvent(net.kyori.adventure.text.event.ClickEvent.suggestCommand("/trade ")));
            });
        });
    }
    private void talk(Player p,Villager v,Valthera.Giver giver) {
        if (closed || !p.isOnline() || !v.isValid() || p.getWorld()!=v.getWorld() || p.isDead()
                || p.getGameMode()!=GameMode.SURVIVAL || !skills.ready(p)
                || p.getLocation().distanceSquared(v.getLocation())>25 || !p.hasLineOfSight(v)) return;
        boolean syl=forest!=null && forest.givers().contains(giver);
        boolean mine=mines!=null && mines.givers().contains(giver);
        var world=p.getWorld();
        if(TowerPortal.HUB.equals(world.getName())){
            var desk=NexusDesk.find(world.getName(),giver);
            if(desk!=null && combat.dawnwatchEnabled())service(p,desk);
            return;
        }
        if(world.getName().equals(TowerPortal.FLOORS.getFirst())&&rules.residents().contains(giver)){
            if(giver.id().equals("npc_world_01_merchant")){wallet(p,v);return;}
            if(giver.id().equals("npc_world_01_vault")){service(p,NexusDesk.GUILD);return;}
        }
        var frontier=route==null?null:route.world(world.getName());
        var heritage=heritageEnabled?Heritage.at(world.getName()):null;
        if(heritage!=null && combat.data(p)!=null && combat.data(p).getRace()==heritage.race && giver.id().endsWith("_quest"))
            p.sendMessage("§b"+heritage.title+" · Cấp "+heritage.minLevel+" · "+heritage.hint(0));
        if(frontier!=null?!frontier.givers().contains(giver):
                !(mine?Khazrund.WORLD:syl?Sylvaris.WORLD:TowerPortal.FLOORS.getFirst()).equals(world.getName()))return;
        if(p.isSneaking() && NexusDesk.floorForge(world.getName(),giver)){
            service(p,NexusDesk.FORGE);
            return;
        }
        UUID id=p.getUniqueId();
        var data=combat.data(p);
        var visit=skills.admittedLife(p);
        if (data==null || data.generation()<=0 || visit==null
                || combat.plugin.getResourceManager().isCustodyPending(id) || !pending.add(id)) return;
        long gen=data.generation();
        (frontier!=null?journal.visitFrontier(id,gen,giver.id(),route,frontier.floor()):
                mine?journal.visitMines(id,gen,giver.id(),forest,mines):
                syl?journal.visitForest(id,gen,giver.id(),forest):journal.visit(id,gen,giver.id())).whenComplete((result,error)->{
            if (error!=null) combat.plugin.getLogger().log(Level.SEVERE,giver.id()+" quest "+id+" generation "+gen,error);
            if (closed || !combat.plugin.isEnabled()) return;
            Bukkit.getScheduler().runTask(combat.plugin,()->{
                pending.remove(id);
                if (closed || !p.isOnline() || p.isDead() || !visit.equals(skills.admittedLife(p)) || combat.data(p)==null
                        || combat.data(p).generation()!=gen || p.getWorld()!=world) return;
                if (error!=null) {
                    p.sendMessage("§cChưa thể xác minh tiến độ. Hãy liên hệ quản trị viên.");
                    return;
                }
                if(result.award()!=null && result.completed()==5 && result.passageOpen()
                        && (frontier==null || frontier.floor()<7)){
                    p.sendMessage("§bTrước khi rời tầng, xem /ashen quest để kiểm tra đá nâng đồ đang dùng.");
                }
                if(!result.supplies().isEmpty()){
                    var registry=combat.plugin.getItemRegistry();
                    var parts=new ArrayList<String>();
                    for(var s:result.supplies()){
                        String name=registry==null?s.id():registry.findMaterial(s.id())
                                .map(com.ashenrealms.rpg.items.MaterialDefinition::displayName).orElse(s.id());
                        parts.add((s.available()>=s.required()?"§a":"§e")+name+" "+s.available()+"/"+s.required());
                    }
                    p.sendMessage("§6Túi nguyên liệu · "+String.join(" §7· ",parts));
                }
                int floor=frontier!=null?frontier.floor():mine?3:syl?2:1;
                if(result.award()!=null){
                    p.sendMessage(ChatNotice.REWARD.line(TowerPortal.floorName(floor)+" §f· Hoàn thành "+result.completed()+"/5\n"
                            +QuestRewards.describe(floor,result.award())));
                    p.sendMessage("§7Xem lại · /ashen quest rewards "+floor);
                    if(result.completed()==5)p.sendMessage("§d✦ Thần Ấn · §fĐọc ký ức vừa mở bằng §b/ashen quest relics "+floor);
                }
                p.sendMessage(ChatNotice.QUEST.line(frontier!=null?frontier.guide(result):mine?mineGuide(result):syl?forestGuide(result):guide(rules,result)));
                if(floor!=1)return;
                if(result.floorTwoOpen() && combat.dawnwatchEnabled()
                        && combat.plugin.getConfig().getBoolean("progression.nexus-sylvaris-gate",false))
                    p.sendMessage("§bVề Nexus qua cổng (95, 66, 212), rồi vào cổng 2 tại (-24, 100, 50).");
            });
        });
    }
    java.util.concurrent.CompletableFuture<EndlessTower.Stage> endlessStage(UUID id,long gen){
        return journal.endless(id,gen,route,season);
    }
    java.util.concurrent.CompletableFuture<ValtheraJournal.Visit> inspect(UUID id,long gen,int floor){
        return journal.inspect(id,gen,floor,forest,route,combat.plugin.getEnhancementConfig(),combat.plugin.getItemRegistry());
    }
    java.util.concurrent.CompletableFuture<List<String>> relics(UUID id,long gen,int floor){
        return journal.rewards(id,gen,forest,route,0).thenApply(history->DivineMark.lines(floor,history));
    }
    java.util.concurrent.CompletableFuture<List<String>> rewards(UUID id,long gen,int floor){
        return journal.rewards(id,gen,forest,route,floor).thenApply(history->QuestRewards.lines(floor,history));
    }
    List<String> questLines(int floor,ValtheraJournal.Visit visit){
        var lines=new ArrayList<String>();
        lines.add("§6Tầng "+floor+" · Hoàn thành "+visit.completed()+"/5 · Cấp "+visit.level()+"/"+visit.requiredLevel());
        if(visit.completed()==5 && visit.passageOpen() && visit.guardianDefeated() && visit.firstGuardian()!=null)
            lines.add("§aĐã ghi nhận Ấn tầng "+floor+".");
        else lines.add("§e"+switch(floor){
            case 1->guide(rules,visit);
            case 2->forestGuide(visit);
            case 3->mineGuide(visit);
            default->route.floor(floor).guide(visit);
        });
        var budget=visit.forgeBudget();
        if(budget!=null){
            var hint=budget.first().hint();
            if(!hint.isEmpty())lines.add(hint);
            if(budget.first()!=ValtheraJournal.FirstForge.REVIEW)lines.add(budget.summary(visit.gold()));
        }
        for(var s:visit.supplies()){
            String name=combat.plugin.getItemRegistry().findMaterial(s.id())
                    .map(com.ashenrealms.rpg.items.MaterialDefinition::displayName).orElse(s.id());
            long need=Math.max(0,s.required()-s.available());
            lines.add((need==0?"§a":"§e")+name+" · "+s.available()+"/"+s.required()+(need==0?" · Đủ":" · Thiếu "+need));
        }
        if(visit.completed()==1||visit.completed()==3)
            lines.add("§b/ashen hunt · Xem bãi và hướng tới mục tiêu");
        if(visit.firstGuardian()!=null)
            lines.addAll(GuardianArena.receiptLines(visit.firstGuardian(),combat.plugin.getItemRegistry()));
        return List.copyOf(lines);
    }
    static String mineGuide(ValtheraJournal.Visit v){
        return switch(v.completed()){
            case 0 -> "Gặp Borin tại (-32, 62, -18) ở Ironhearth Hold.";
            case 1 -> "Mỏ nhiệt và Hang pha lê · "+v.counts().getOrDefault("mine",0)
                    +"/12 Basalt Crab, Clockwork Scarab, Crystal Bat hoặc Ember Salamander. Mang 4 Hợp Kim Hắc Luyện và 2 Lõi Cổ Ngữ về Borin.";
            case 2 -> v.forgeHint(4,"Dain (32, 62, -18).");
            case 3 -> "Hạ Clockwork Valkyrie, Crystal Drake hoặc Magma Elemental · "+v.counts().getOrDefault("elite",0)
                    +"/3. Mini boss · "+v.counts().getOrDefault("mini",0)+"/1. Gặp Torin (0, 62, 92).";
            case 4 -> v.guardianDefeated()?"Đã hạ Iron Colossus. Nhận ấn tại Torin (0, 62, 92).":
                    "Iron Colossus · Đến (0, 62, 852), chọn ô trống 8 hoặc 9, giữ Shift và nhấp phải vào nền thường.";
            default -> v.floorFourOpen()?"Đã ghi nhận quyền tầng 4.":"Đạt cấp 23 rồi gặp lại Torin.";
        };
    }
    static String forestGuide(ValtheraJournal.Visit result){
        var counts=result.counts();
        return switch(result.completed()){
            case 0 -> "Đến gặp Elder Lyra tại (-32, 70, -18) để nhận nhiệm vụ.";
            case 1 -> "Trảng đom đóm và Tán hoa · Hạ Amber Beetle, Blossom Mantis, Bloom Weaver hoặc Canopy Owl ("
                +counts.getOrDefault("glade",0)+"/10). Mang 4 Gỗ Cổ Thụ và 2 Tinh Thể Linh Hồn về Lyra (-32, 70, -18).";
            case 2 -> result.forgeHint(3,"Theren (32, 70, -18).");
            case 3 -> "Săn Antler Alpha, Canopy Wyvern hoặc Elder Treant ("+counts.getOrDefault("elite",0)
                +"/3) và mini boss ("+counts.getOrDefault("mini",0)+"/1). Gặp Faelar (0, 70, 92).";
            case 4 -> result.guardianDefeated()?"Đã hạ Warden. Nhận ấn tại Faelar (0, 70, 92).":
                    "Đến (0, 72, 842). Giữ Shift và nhấp phải vào nền thường với ô 8 hoặc 9 trống để đăng ký. Hạ Warden rồi về gặp Faelar.";
            default -> result.floorThreeOpen()?"Đã mở quyền vào tầng 3 · Khazrund."
                    :"Đã lưu Ấn Sylvaris và Verdant Seed. Đạt cấp 16 rồi gặp Faelar (0, 70, 92).";
        };
    }
    private static String site(Valthera rules,String role){
        var npc=rules.givers().stream().filter(g->g.id().equals("npc_world_01_"+role)).findFirst().orElseThrow();
        return npc.x()+", "+npc.y()+", "+npc.z();
    }
    java.util.concurrent.CompletableFuture<ValtheraJournal.Directory> directory(UUID id,long gen){
        return journal.directory(id,gen,forest,route);
    }
    java.util.concurrent.CompletableFuture<Boolean> passage(java.util.UUID id,long gen){
        return journal.hasFloorTwoAccess(id,gen);
    }
    java.util.concurrent.CompletableFuture<Boolean> admitted(UUID id,long gen,int floor){
        return journal.admitted(id,gen,route,floor);
    }
    java.util.concurrent.CompletableFuture<Boolean> finale(UUID id,long gen){
        return journal.finale(id,gen,route);
    }
    java.util.concurrent.CompletableFuture<Boolean> sunfang(java.util.UUID id,long gen){
        return mines==null?java.util.concurrent.CompletableFuture.completedFuture(false):
                journal.hasFloorFourAccess(id,gen,forest,mines);
    }
    java.util.concurrent.CompletableFuture<Boolean> ironhearth(java.util.UUID id,long gen){
        return forest==null?java.util.concurrent.CompletableFuture.completedFuture(false):
                journal.hasFloorThreeAccess(id,gen,forest);
    }

    static String guide(Valthera rules,ValtheraJournal.Visit visit) {
        var c=visit.counts();
        var wolf=rules.lairs().stream().filter(l->l.mob().equals(Warhound.ID)).findFirst().orElseThrow();
        var a=rules.arenaCenter();
        var h=rules.firstHunt();
        return switch(visit.completed()) {
            case 0 -> "Gặp Commander Aldric tại "+site(rules,"quest")+" để nhận nhiệm vụ.";
            case 1 -> "Rừng thông · Đi tới X "+(int)h.x()+", Z "+(int)h.z()+". Hạ lợn rừng, sói hoặc sang Phế tích vịnh hạ giáo đồ, dân binh ("+c.getOrDefault("meadow",0)+"/8). Mang 4 mảnh sắt và 2 lõi đá về Aldric tại "+site(rules,"quest")+".";
            case 2 -> visit.forgeHint(rules.quests().forgeTier(),"Gareth tại "+site(rules,"blacksmith")+".");
            case 3 -> "Vance · Săn Briar Stalker tại Rừng thông, Hollow Sharpshooter ở Phế tích vịnh hoặc Mercenary Halberdier ở Rừng tuyết ("+c.getOrDefault("elite",0)
                    +"/2) và mini boss ("+c.getOrDefault("mini",0)+"/1). "
                    +(c.getOrDefault("mini",0)==0?"Hang Chiến khuyển tại "+wolf.x()+", "+wolf.y()+", "+wolf.z()+". Đứng cách 18–44 khối. ":"")
                    +"Gặp Vance tại "+site(rules,"gatekeeper")+".";
            case 4 -> visit.guardianDefeated()?"Đã hạ Guardian. Nhận ấn tại Vance ("+site(rules,"gatekeeper")+").":
                    "Tâm sân "+(int)a.x()+", "+rules.arenaHeight()+", "+(int)a.z()+". Đứng chờ tại "+(int)a.x()+", "+rules.arenaHeight()+", "+((int)a.z()-8)+". Chọn ô trống 8 hoặc 9, giữ Shift và nhấp phải vào nền thường để đăng ký. Nhóm chốt sau 10 giây.";
            default -> visit.floorTwoOpen()?"Đã mở khóa tầng 2 · Sylvaris. Bạn vẫn ở Valthera."
                    :visit.level()<visit.requiredLevel()?"Đã lưu Ấn Valthera và Solar Heart. Đạt cấp "
                    +visit.requiredLevel()+" rồi gặp lại Vance để mở tầng 2 (hiện cấp "+visit.level()+")."
                    :"Gặp Vance tại "+site(rules,"gatekeeper")+" để mở tầng 2 · Sylvaris.";
        };
    }
    @Override public void close() {
        closed=true;
        HandlerList.unregisterAll(this);
        active.values().forEach(Entity::remove);
        active.clear();
        inquiries.clear();
        pending.clear();
        offers.clear();
        donations.clear();
        flames.clear();
    }
}
