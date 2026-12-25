package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import java.util.logging.Level;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.block.Action;
import org.bukkit.event.player.PlayerInteractEvent;
import org.bukkit.inventory.EquipmentSlot;
import org.bukkit.util.BoundingBox;

/** One arena per floor. Explicit opt-in, a frozen roster and no grants from natural mobs or militia. */
final class GuardianArena implements Listener,AutoCloseable {
    private final PaperValthera adapter;
    private final PaperCombat combat;
    private final PaperSkills skills;
    private final Valthera rules;
    private final ValtheraJournal journal;
    private final boolean minimumContribution;
    private final Map<UUID,Member> queued=new LinkedHashMap<>();
    private final Set<UUID> entities=new HashSet<>();
    private int remaining;
    private boolean endless;
    private PartyManager.Roster reservation;
    private static PartyManager.Seat seat(Member m){
        return new PartyManager.Seat(m.life().session(),m.characterGeneration());
    }
    private CompletableFuture<GuardianTrial> verification;
    private GuardianTrial trial;
    private final GuardianContributionHud contributions=new GuardianContributionHud();
    private final GuardianBoundary boundary=new GuardianBoundary();
    interface Fight extends AutoCloseable {
        boolean alive();
        void tick(List<Member> players);
        void close();
    }
    private Fight fight;
    private final UpperHunts forest;
    private final Sylvaris priorForest;

    GuardianArena(PaperValthera adapter,PaperCombat combat,PaperSkills skills,Valthera rules) {
        this(adapter,combat,skills,rules,null);
    }
    GuardianArena(PaperValthera adapter,PaperCombat combat,PaperSkills skills,Valthera rules,Sylvaris forest) {
        this(adapter,combat,skills,rules,forest,forest);
    }
    GuardianArena(PaperValthera adapter,PaperCombat combat,PaperSkills skills,Valthera rules,UpperHunts forest,Sylvaris priorForest) {
        this.priorForest=priorForest;
        this.forest=forest;
        this.adapter=adapter;
        this.combat=combat;
        this.skills=skills;
        this.rules=rules;
        minimumContribution=combat.plugin.getConfig().getBoolean("progression.guardian-minimum-contribution",false);
        journal=new ValtheraJournal(combat.plugin.getDatabaseManager(),rules,combat.plugin.getCharacterManager()::syncCachedGold,false,false);
    }
    private static Valthera.Point at(Location p){return new Valthera.Point(p.getX(),p.getZ());}
    private Valthera.Point center(){return forest==null?rules.arenaCenter():new Valthera.Point(forest.arena().x(),forest.arena().z());}
    private int height(){return forest==null?rules.arenaHeight():forest.arena().y();}
    static Valthera.Giver giver(Valthera rules,UpperHunts region,int step){
        var chain=region==null?rules.quests():region.quests();
        var people=region==null?rules.givers():switch(region){
            case Frontier f -> f.givers();
            case Khazrund k -> k.givers();
            case Sylvaris s -> s.givers();
        };
        return people.stream().filter(g->g.id().equals(chain.giver(step))).findFirst().orElseThrow();
    }
    private String keeper(){return giver(rules,forest,5).name();}
    CompletableFuture<Boolean> checkKey(PartyManager.Seat seat){
        return GuardianTrial.hasKey(journal,seat.id(),seat.generation(),forest,priorForest,adapter.frontierRoute());
    }
    String missingKey(){return missingKey(giver(rules,forest,4));}
    private static String missingKey(Valthera.Giver contact){
        return "§eChưa xác nhận được chìa khóa của bạn. Xem bước 4 ở /ashen quest và gặp "+contact.name()
                    +" tại X "+contact.x()+" Y "+contact.y()+" Z "+contact.z()+".";
    }
    static Optional<String> keyAdvice(KeyDenied denial,Member current,Valthera.Giver contact){
        return denial.verifiedFor(current).map(ok->ok
                ?"§eChìa khóa của bạn hợp lệ. Nhóm chưa đủ điều kiện, hãy đăng ký lại khi sẵn sàng."
                :missingKey(contact));
    }
    private void adviseDenied(KeyDenied denial){
        var contact=giver(rules,forest,4);
        for(var m:queued.values()){
            var player=Bukkit.getPlayer(m.owner());
            if(player!=null && m.equals(capture(player)))
                keyAdvice(denial,m,contact).ifPresent(msg->player.sendMessage(msg));
        }
    }
    boolean inside(Location pos){
        if(forest!=null)return pos!=null && forest.worldName().equals(pos.getWorld().getName()) &&
                forest.inArena(at(pos)) && Math.abs(pos.getY()-height())<=12;
        return pos!=null && "floor_01_valthera".equals(pos.getWorld().getName()) && rules.inArena(at(pos))
                && Math.abs(pos.getY()-rules.arenaHeight())<=12;
    }
    private Member capture(Player p){
        if(p==null || !p.isOnline() || p.isDead() || p.getGameMode()!=GameMode.SURVIVAL || !inside(p.getLocation())
                || combat.safe(p) || combat.plugin.getResourceManager().isCustodyPending(p.getUniqueId()))return null;
        var life=skills.admittedLife(p);
        var data=combat.data(p);
        return life==null || data==null || !data.hasPlayerClass() || data.generation()<=0?null:
                new Member(life,data.generation(),data.getLevel());
    }
    boolean owns(Entity e){return entities.contains(e.getUniqueId());}
    boolean signed(UUID id){return queued.containsKey(id);}
    boolean waitingForEndless(){return endless && !queued.isEmpty() && trial==null && verification==null;}
    boolean endlessOpen(){
        var season=adapter.season();
        return season!=null && season.active(EternalCouncil.Ending.MORTAL_FREEDOM);
    }
    GuardianSignup.Mode padMode(boolean center){
        return GuardianSignup.mode(center,endlessOpen());
    }
    List<String> endlessNotice(Player player){
        if(!endlessOpen())return List.of("Tháp Vô Tận chưa mở. Ô giữa không đăng ký trận thường.");
        if(!queued.isEmpty()){
            if(!endless)return List.of("Sân đang có nhóm Guardian thường. Đợi lượt sau để đăng ký Vô Tận.");
            return notice(player);
        }
        return List.of("Vô Tận · Đứng trên hắc diện thạch khóc và gõ /ashen hunt join.",
                "Cả đội cần cùng chặng. Đăng ký mới kiểm tra đủ điều kiện.");
    }
    List<String> notice(Player viewer){
        if(combat.plugin.getDatabaseManager().requiresReconciliation())return List.of("Tạm dừng đăng ký để đối soát");
        return GuardianSignup.notice(skills.party.manager,skills.party.seat(viewer),reservation,
                queued.values().stream().map(GuardianArena::seat).toList(),remaining,endless,verification!=null,trial!=null);
    }
    boolean member(Player player){return trial!=null && trial.matches(capture(player));}
    UUID encounter(Player ally){return member(ally)?trial.encounter():null;}
    void protection(com.ashenrealms.rpg.combat.CombatHits.Protection event){
        if(trial!=null)trial.protection(event,capture(Bukkit.getPlayer(event.protector().uuid())),
                capture(Bukkit.getPlayer(event.ally().uuid())));
    }
    void damage(UUID host,ValtheraDeaths.Source source,double hp){
        if(trial==null || !trial.active(host) || source==null)return;
        var m=capture(Bukkit.getPlayer(source.life().id()));
        if(m!=null && m.life().equals(source.life()) && m.characterGeneration()==source.generation())
            trial.damage(host,m,hp);
    }
    void support(com.ashenrealms.rpg.skills.SkillPorts.Cast cast,UUID target,double gain){
        if(trial==null)return;
        var m=capture(Bukkit.getPlayer(cast.life().id()));
        if(m!=null && m.life().equals(cast.life()) && m.characterGeneration()==cast.actor().characterGeneration())
            trial.support(m,capture(Bukkit.getPlayer(target)),gain);
    }
    List<Member> present(){
        return trial==null?List.of():trial.team().stream().map(m->capture(Bukkit.getPlayer(m.owner())))
                .filter(trial::matches).toList();
    }
    private void boundaryNotices(List<Member> present,GuardianBoundary.Phase phase){
        if(!boundary.watching() && present.size()==trial.team().size())return;
        for(var signed:trial.team()){
            Member current=null;
            for(var m:present)if(m.owner().equals(signed.owner())){current=m;break;}
            boolean eligible=current!=null;
            if(!eligible)boundary.interrupt(signed);
            var p=Bukkit.getPlayer(signed.owner());
            if(p==null || !p.isOnline() || p.isDead() || p.getGameMode()!=GameMode.SURVIVAL
                    || !signed.life().world().equals(p.getWorld().getUID()))continue;
            if(!eligible){
                if(inside(p.getLocation()) || !signed.life().equals(skills.admittedLife(p)))continue;
                var row=combat.data(p);
                if(row==null || row.generation()!=signed.characterGeneration())continue;
                current=new Member(signed.life(),row.generation(),row.getLevel());
            }
            var notice=boundary.observe(signed,current,eligible,phase,Bukkit.getCurrentTick());
            if(notice!=null)p.sendMessage(notice.message);
        }
    }
    @EventHandler(priority=EventPriority.HIGH,ignoreCancelled=true)
    public void join(PlayerInteractEvent e){
        var p=e.getPlayer();
        if(e.getHand()!=EquipmentSlot.HAND || e.getAction()!=Action.RIGHT_CLICK_BLOCK || !p.isSneaking()
                || p.getInventory().getHeldItemSlot()<7
                || !p.getInventory().getItemInMainHand().getType().isAir() || !inside(p.getLocation())
                || e.getBlockFace()!=org.bukkit.block.BlockFace.UP)return;
        if(!atSignup(p.getLocation()))return;
        e.setCancelled(true);
        register(p,e.getClickedBlock()!=null && e.getClickedBlock().getType()==Material.CRYING_OBSIDIAN);
    }
    private boolean atSignup(Location pos){
        var point=at(pos);
        return point.distance(center())<=10 || forest instanceof Frontier f && f.atRally(point);
    }
    // Never move a real stack just to register. Resolve the floor and mode on the server.
    void joinFromGround(Player p){
        var feet=p.getLocation();
        if(!inside(feet) || !atSignup(feet)){
            p.sendMessage("§eĐến điểm đăng ký Guardian trước. Dùng /ashen hunt để tìm đường.");
            return;
        }
        Material ground=signupGround(feet);
        if(ground==null){
            p.sendMessage("§eĐứng trên mặt nền tại điểm đăng ký rồi thử lại.");
            return;
        }
        register(p,ground==Material.CRYING_OBSIDIAN);
    }
    static Material signupGround(Location feet){
        var block=feet.clone().subtract(0,.01,0).getBlock();
        if(!block.getType().isSolid())return null;
        return block.getCollisionShape().getBoundingBoxes().stream().anyMatch(box->
                GuardianSignup.standingOn(box,feet.getX()-block.getX(),feet.getY()-block.getY(),feet.getZ()-block.getZ()))
                ?block.getType():null;
    }
    private void register(Player p,boolean endlessPad){
        Member member=capture(p);
        if(combat.plugin.getDatabaseManager().requiresReconciliation()){
            p.sendMessage("§eTạm dừng đăng ký để đối soát.");
            return;
        }
        if(member==null){
            p.sendMessage("§eChưa thể đăng ký. Cần chế độ Sinh tồn, đã chọn lớp và nhân vật sẵn sàng.");
            return;
        }
        if(queued.containsKey(member.owner())){
            notice(p).forEach(line->p.sendMessage("§e"+line));
            return;
        }
        if(trial!=null || verification!=null || queued.size()>=5){
            p.sendMessage("§eĐấu trường đang bận hoặc nhóm đã đủ người.");
            return;
        }
        var mode=padMode(endlessPad);
        if(mode==GuardianSignup.Mode.CLOSED){
            p.sendMessage("§eTháp Vô Tận chưa mở. Chọn khối khác để đấu Guardian thường.");
            return;
        }
        boolean requested=mode==GuardianSignup.Mode.ENDLESS;
        if(!queued.isEmpty() && requested!=endless){
            p.sendMessage("§eHãy chọn cùng chế độ với nhóm đang chờ.");
            return;
        }
        var parties=skills.party.manager;
        if(queued.isEmpty())reservation=parties.roster(seat(member));
        if(!parties.compatible(reservation,seat(member))){
            p.sendMessage("§eSân đang chờ một nhóm khác. Đợi lượt tiếp theo.");
            return;
        }
        endless=requested;
        if(queued.putIfAbsent(member.owner(),member)==null) {
            skills.party.signed(member.life().session());
            if(queued.size()==1)remaining=200;
            notifyTeam((endless?"§dTháp Vô Tận":"§6Thử thách Guardian")+" · "+queued.size()
                    +(reservation==null?"/5 công khai":"/"+reservation.members().size()+" đội riêng")
                    +" · Kiểm tra sau "+((remaining+19)/20)+" giây.");
            if(forest instanceof Frontier f){
                var r=f.rally();
                notifyTeam("§eĐể trống tâm sân. Tập trung tại ("+r.x()+", "+r.y()+", "+r.z()+").");
            }
        }
    }
    private void remindMissing(List<PartyManager.Seat> signed){
        var missing=reservation.members().stream().filter(s->!signed.contains(s)).toList();
        for(var current:signed){
            var viewer=skills.party.resolve(current);
            if(viewer==null)continue;
            var names=new StringJoiner(", ");
            for(var seat:missing){
                var other=skills.party.resolve(seat);
                if(other!=null && other.getWorld()==viewer.getWorld() && viewer.canSee(other) && other.canSee(viewer))
                    names.add(other.getName());
            }
            viewer.sendMessage("§eCòn 5 giây · Thiếu "+missing.size()+" người đăng ký"
                    +(names.length()>0?" · "+names:"")+".");
        }
        for(var seat:missing){
            var other=skills.party.resolve(seat);
            if(other==null || !inside(other.getLocation()))continue;
            other.sendMessage("§eCòn 5 giây · Đứng trên "+(endless?"hắc diện thạch khóc":"nền thường")
                    +" tại điểm đăng ký và gõ /ashen hunt join.");
            other.sendMessage("§eHoặc chọn ô 8 hoặc 9 trống, cúi người và nhấp phải mặt trên.");
        }
    }
    private void notifyTeam(String msg){
        for(var m:queued.values()){
            Player p=Bukkit.getPlayer(m.owner());
            if (p!=null && m.life().equals(skills.admittedLife(p)))p.sendMessage(msg);
        }
    }
    void tick(){
        if(queued.isEmpty())return;
        if(combat.plugin.getDatabaseManager().requiresReconciliation()){reset();return;}
        if(trial!=null) {
            var present=present();
            if(present.isEmpty()){
                boundaryNotices(present,GuardianBoundary.Phase.EMPTY);
                reset();return;
            }
            if(fight==null || !fight.alive()){reset();return;}
            boundaryNotices(present,GuardianBoundary.Phase.ACTIVE);
            if(trial.minimum()>0)contributions.tick(trial,present);
            fight.tick(present);
            return;
        }
        var positions=new ArrayList<Entry>();
        var signed=new ArrayList<PartyManager.Seat>(queued.size());
        for(var m:queued.values()){
            var player=Bukkit.getPlayer(m.owner());
            if (!m.equals(capture(player))) {
                notifyTeam("§eThành viên đã rời đấu trường hoặc đổi phiên. Hãy lập lại nhóm.");
                reset();
                return;
            }
            positions.add(new Entry(m,at(player.getLocation())));
            signed.add(seat(m));
        }
        if(verification==null){
            switch(GuardianSignup.poll(skills.party.manager,reservation,signed,--remaining)){
                case WAIT -> {return;}
                case REMIND -> {remindMissing(signed);return;}
                case CHANGED -> {notifyTeam("§eĐội hình đã đổi. Sân đã trống, hãy đăng ký lại.");reset();return;}
                case INCOMPLETE -> {notifyTeam("§eHết thời gian đăng ký, đội còn thiếu người. Hãy tập trung rồi thử lại.");reset();return;}
                case VERIFY -> {}
            }
        }
        if(!skills.party.manager.complete(reservation,signed)){
            notifyTeam("§eĐội hình đã đổi hoặc còn thiếu người đăng ký. Hãy tập trung rồi đăng ký lại.");
            reset();
            return;
        }
        if(verification==null) {
            verification=endless?EndlessTower.prepare(rules,journal,positions,forest,priorForest,adapter.frontierRoute(),adapter.season())
                    :GuardianTrial.prepare(rules,journal,positions,forest,priorForest,adapter.frontierRoute());
            remaining=200;
            return;
        }
        if(!verification.isDone()){
            if(--remaining<=0){notifyTeam("§eChưa xác minh được chìa khóa.");reset();}
            return;
        }
        try {trial=verification.join();}
        catch(java.util.concurrent.CancellationException ex){
            notifyTeam("§eĐã hủy kiểm tra điều kiện. Hãy đăng ký lại.");
            reset();
            return;
        }
        catch(java.util.concurrent.CompletionException ex){
            if(ex.getCause() instanceof KeyDenied denial)adviseDenied(denial);
            else notifyTeam(endless && ex.getCause() instanceof IllegalStateException
                    ?"§eCần cấp 50, đủ bảy ấn và cùng chặng. Kiểm tra tại bục Eternal Nexus."
                    :"§eChưa thể xác minh điều kiện của nhóm. Hãy thử lại sau.");
            if(!(ex.getCause() instanceof IllegalStateException))
                combat.plugin.getLogger().log(Level.WARNING,"Guardian admission",ex);
            reset();
            return;
        }
        var w=Bukkit.getWorld(trial.team().iterator().next().life().world());
        var site=site(w,0);
        if(site==null){
            notifyTeam("§eChưa có vị trí an toàn cho Guardian. Hãy để trống tâm sân và đăng ký lại.");
            if(forest instanceof Frontier f){
                var r=f.rally();
                notifyTeam("§eTập trung tại X "+r.x()+" Y "+r.y()+" Z "+r.z()+".");
            }
            reset();
            return;
        }
        var base=forest==null?rules.registry().get(GuardianTrial.ID):forest.guardian();
        var mob=new Valthera.Mob(base.id(),base.tier(),base.minLevel(),base.maxLevel(),trial.hp(rules),
                base.xp(),base.goldMin(),base.goldMax(),base.name(),base.defense(),base.resistance(),
                forest==null?420:base.poise(),base.damage(),forest==null?.20:base.speed());
        Husk h=spawn(site,mob);
        if(!skills.party.manager.complete(reservation,queued.values().stream().map(GuardianArena::seat).toList())){
            notifyTeam("§eĐội hình thay đổi khi gọi Guardian. Hãy đăng ký lại.");
            reset();
            return;
        }
        trial.begin(h.getUniqueId(),present(),minimumContribution?Math.ceilDiv(trial.hp(rules),100):0);
        if(trial.minimum()>0)notifyTeam("§eCần đóng góp "+trial.minimum()+" HP. Hỗ trợ chỉ tính cho người tự gây đủ sát thương.");
        if(trial.stage()!=null)notifyTeam("§d"+trial.stage().label());
        fight=forest==null?new GuardianFight(this,combat,skills,h,trial,rules):new WardenFight(this,combat,skills,h,trial,rules,forest);
        notifyTeam("§6"+base.name()+" · "+trial.hp(rules)+" HP · "+queued.size()+" người");
    }
    record Footprint(int x,int z,int radius){
        boolean overlaps(int bx,int bz,int r){
            return Math.abs(bx-x)<=radius+r && Math.abs(bz-z)<=radius+r;
        }
        int flank(int cx,int cz,int offset,int r){
            if(!overlaps(cx+offset,cz,r))return cx+offset;
            return x+Integer.signum(offset)*(radius+r+1);
        }
    }
    private static final int SEARCH_RADIUS=8;
    private static final int[] Y_OFFSETS={0,1,-1,2,-2,3,-3};
    // Main-thread snapshot for this search only. Each summon sees earlier spawns.
    static boolean obstructed(List<BoundingBox> bodies,Location site,double reach){
        if(bodies.isEmpty())return false;
        var box=BoundingBox.of(site,reach,reach,reach);
        for(var body:bodies)if(box.overlaps(body))return true;
        return false;
    }
    private Location site(World world,int offset) {
        if(world==null)return null;
        var shape=forest==null?rules.clearance(offset==0?GuardianTrial.ID:"valthera_fallen_militia"):
                forest.book().require(forest.worldName(),offset==0?forest.guardian().id():forest.reinforcement()).clearance();
        int anchor=(int)center().x()+offset,cz=(int)center().z();
        List<Footprint> occupied=new ArrayList<>();
        if(offset!=0){
            var bossId=forest==null?GuardianTrial.ID:forest.guardian().id();
            for(UUID id:entities){
                if(!(world.getEntity(id) instanceof Husk h) || !h.isValid() || h.isDead())continue;
                boolean boss=ValtheraHost.owns(h,bossId);
                var size=boss?(forest==null?rules.clearance(bossId):forest.book().require(forest.worldName(),bossId).clearance()):shape;
                var p=h.getLocation();
                var body=new Footprint(p.getBlockX(),p.getBlockZ(),size.radius());
                occupied.add(body);
                if(boss)anchor=body.flank((int)center().x(),cz,offset,shape.radius());
            }
        }
        double reach=shape.radius()+.85;
        var origin=new Location(world,anchor+.5,height(),cz+.5);
        var bodies=world.getNearbyLivingEntities(origin,reach+SEARCH_RADIUS,reach+3,reach+SEARCH_RADIUS)
                .stream().map(LivingEntity::getBoundingBox).toList();
        for(int r=0;r<=SEARCH_RADIUS;r++)for(int dy:Y_OFFSETS)
            for(int dx=-r;dx<=r;dx++)for(int dz=-r;dz<=r;dz++){
                if(Math.max(Math.abs(dx),Math.abs(dz))!=r)continue;
                int x=anchor+dx,z=cz+dz,y=height()+dy;
                var loc=new Location(world,x+.5,y,z+.5);
                if(offset!=0 && (!inside(loc) || occupied.stream().anyMatch(b->b.overlaps(x,z,shape.radius()))))continue;
                if(obstructed(bodies,loc,reach))continue;
                if(ValtheraHost.fits(loc,shape) && world.getNearbyLivingEntities(loc,reach).isEmpty())return loc;
            }
        return null;
    }
    private Husk spawn(Location pos,Valthera.Mob spec) {
        var h=forest==null?ValtheraHost.spawn(combat.plugin,pos,spec,8):
                spec.tier()==Valthera.Tier.WORLD_GUARDIAN?ValtheraHost.spawnUpperGuardian(combat.plugin,pos,forest,spec)
                :ValtheraHost.spawnNative(combat.plugin,pos,forest.book(),spec.id(),spec.maxLevel());
        if(!h.isValid() || h.isDead())throw new IllegalStateException("Guardian spawn rejected");
        entities.add(h.getUniqueId());
        try {adapter.registerArena(h,spec);}
        catch(RuntimeException err){h.remove();throw err;}
        return h;
    }
    void summon(World w) {
        var militia=forest==null?rules.registry().get("valthera_fallen_militia"):
                forest.book().require(forest.worldName(),forest.reinforcement()).mob();
        for(int offset:new int[]{-5,5}) {
            var point=site(w,offset);
            if(point!=null)spawn(point,militia);
        }
    }
    static List<String> receiptLines(ValtheraLoot.Result result,com.ashenrealms.rpg.items.ItemRegistry registry){
        String heading=result.creditedNow()?"§aGuardian · Đã nhận":"§bGuardian · Thưởng lần thắng đầu";
        return receiptLines(result,registry,heading);
    }
    static List<String> historyLines(ValtheraLoot.GuardianReceipt record,com.ashenrealms.rpg.items.ItemRegistry registry){
        var lines=new ArrayList<>(receiptLines(record.reward(),registry,"§bGuardian · Tầng "+record.floor()+" · Đã ghi nhận"));
        lines.add("§7Mã trận "+record.encounter());
        return List.copyOf(lines);
    }
    private static List<String> receiptLines(ValtheraLoot.Result result,com.ashenrealms.rpg.items.ItemRegistry registry,String heading){
        var lines=new ArrayList<String>();
        lines.add(heading+" §f· "+result.xp()+" XP §6· "+result.gold()+" vàng");
        var items=new ArrayList<String>();
        new TreeMap<>(result.materials()).forEach((key,count)->{
            String label=registry==null?key:registry.findMaterial(key)
                    .map(com.ashenrealms.rpg.items.MaterialDefinition::displayName).orElse(key);
            items.add(label+" ×"+count);
        });
        if(!items.isEmpty())lines.add("§e"+String.join(" §7· §e",items));
        return List.copyOf(lines);
    }
    void end(UUID id,Optional<ValtheraLoot.Kill> claim,com.ashenrealms.rpg.skills.SkillPorts.Cast cast,ValtheraLoot loot,double lethalHp){
        entities.remove(id);
        if(trial==null || !trial.active(id))return;
        var atDeath=present();
        var winners=trial.finish(claim.orElse(null),cast.life(),atDeath,lethalHp);
        var stage=trial.stage();
        var settlement=loot.guardianTeam(winners);
        for(var victory:winners) {
            var m=victory.recipient();
            settlement.whenComplete((results,error)->{
                var result=results==null?null:results.get(m.owner());
                if(error!=null)combat.plugin.getLogger().log(Level.SEVERE,"Reconcile Guardian "+id+" "+m,error);
                else combat.plugin.getLogger().info("Guardian "+id+" "+m.owner()+" "+result);
                if(combat.plugin.isEnabled())combat.mailbox.post(()->{
                    Player p=Bukkit.getPlayer(m.owner());
                    if(p==null || !m.life().equals(skills.admittedLife(p)) || combat.data(p)==null
                            || combat.data(p).generation()!=m.characterGeneration())return;
                    if(error!=null || result==null){
                        p.sendMessage(ChatNotice.WARNING.line("Chưa xác minh được thưởng Guardian. Báo quản trị viên mã trận "+id+"."));
                        p.sendMessage("§7Tra biên nhận bằng /ashen quest boss "+id);
                        return;
                    }
                    if(!result.creditedNow()){
                        p.sendMessage("§eTrận Guardian này đã được ghi nhận trước đó.");
                        return;
                    }
                    var rewards=receiptLines(result,combat.plugin.getItemRegistry());
                    p.sendMessage(ChatNotice.REWARD.line(rewards.getFirst()));
                    rewards.stream().skip(1).forEach(p::sendMessage);
                    p.sendMessage("§7Xem lại bằng /ashen quest boss "+id);
                    if(stage!=null)p.sendMessage("§d"+stage.label()+" · Đã ghi nhận! Tiếp theo · Vòng "+(stage.number()/7+1)
                            +" · Tầng "+(stage.number()%7+1));
                    else p.sendMessage("§6Gặp "+keeper()+" để đối chiếu ấn tầng. Xem lại lần thắng đầu bằng /ashen quest.");
                });
            });
        }
        if(winners.isEmpty() && trial.minimum()>0)notifyTeam("§eKhông xác minh được người đủ điều kiện nhận thưởng Guardian.");
        if(!winners.isEmpty())boundaryNotices(atDeath,GuardianBoundary.Phase.FINISH);
        if(!winners.isEmpty())for(var m:present()){
            Player player=Bukkit.getPlayer(m.owner());
            if(player!=null)player.sendMessage(winners.stream().anyMatch(v->v.recipient().equals(m))
                    ?(stage!=null?"§6Guardian đã ngã xuống! Đang xác minh chặng.":"§6Guardian đã ngã xuống! Đang xác minh phần thưởng.")
                    :trial.minimum()>0?"§eChưa đủ "+trial.minimum()+" HP đóng góp cho trận Guardian này."
                    :"§eChưa ghi nhận sát thương lên Guardian hoặc hồi máu, tạo khiên, đỡ đòn thay người đánh boss.");
        }
        reset();
    }
    void reset(){
        boundary.clear();
        contributions.clear();
        if(trial!=null)trial.abandon();
        if(fight!=null)fight.close();
        fight=null;
        trial=null;
        verification=null;
        endless=false;
        reservation=null;
        queued.clear();
        for(UUID id:List.copyOf(entities))adapter.retireArena(id);
        entities.clear();
    }
    public void close(){HandlerList.unregisterAll(this);reset();}
}
