package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.crafting.*;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.EternalCouncil.*;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.*;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.combat.SessionKey;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.CompletionException;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraJournalTest {
    UUID actor;
    final Map<UUID,Long> huntingGold=new HashMap<>();
    final GenerationIdentityTest f=new GenerationIdentityTest();
    Valthera rules;
    ValtheraLoot loot;
    ValtheraJournal journal;
    final String commander="npc_world_01_quest",smith="npc_world_01_blacksmith",warden="npc_world_01_gatekeeper";
    final String wolf="valthera_ashen_wolf",elite="valthera_briar_stalker",mini="valthera_armored_warbear";
    @BeforeEach void open(@TempDir Path dir) throws Exception {
        openRace(dir,com.ashenrealms.rpg.race.Race.HUMAN);
    }
    void openRace(Path dir,com.ashenrealms.rpg.race.Race race) throws Exception {
        f.dir=dir;
        f.open();
        actor=f.u;
        assertTrue(f.db.forCharacter(actor,c->f.players.insert(c,
                com.ashenrealms.rpg.character.CharacterData.createNew(actor,"QA",race,1,123))).join());
        rules=Valthera.load();
        bind();
    }
    void bind(){
        journal=new ValtheraJournal(f.db,rules,f.manager::syncCachedGold);
        loot=new ValtheraLoot(f.db,rules,f.manager);
    }
    @AfterEach void close(){f.close();}
    ValtheraJournal.Visit visit(String giver){return journal.visit(actor,1,giver).join();}
    ValtheraLoot.Kill kill(String mob) {
        var kill=new ValtheraLoot.Kill(UUID.randomUUID(),actor,1,mob,8,8);
        var reward=loot.settle(kill).join();
        assertTrue(reward.creditedNow());
        var mobRules=rules.registry().get(mob);
        assertTrue(reward.gold()>=mobRules.goldMin() && reward.gold()<=mobRules.goldMax());
        huntingGold.merge(actor,reward.gold(),Long::sum);
        return kill;
    }
    void meadow(){
        for(int n=0;n<8;n++) kill(wolf);
        f.db.forGeneration(actor,1,c->{
            f.wallet.credit(c,actor,"mat_floor_01",4);
            f.wallet.credit(c,actor,"mat_floor_02",2);
            return null;
        }).join();
    }
    @Test void questSuppliesReadActualWalletAndClearAtTurnIn(){
        var first=visit(commander);
        assertEquals(2,first.supplies().size());
        assertEquals(List.of("mat_floor_01","mat_floor_02"),first.supplies().stream().map(ValtheraJournal.Supply::id).toList());
        assertEquals(List.of(4,2),first.supplies().stream().map(ValtheraJournal.Supply::required).toList());
        f.db.forGeneration(actor,1,c->{f.wallet.credit(c,actor,"mat_floor_01",6);return true;}).join();
        var now=visit(smith);
        assertEquals(first.supplies().getFirst().available()+6,now.supplies().getFirst().available());
        assertEquals(first.supplies().getLast(),now.supplies().getLast());
        assertEquals(now.supplies(),visit(commander).supplies());
        meadow();
        assertTrue(visit(commander).supplies().isEmpty());
    }
    @Test void duplicateTalkAndGeneration() {
        long epoch=f.manager.sessions().beginSession(f.u).sessionEpoch();
        f.manager.loadPlayer(f.u,"QA",epoch).join();
        assertEquals(0,visit(smith).completed());
        var first=journal.visit(f.u,1,commander);
        var second=journal.visit(f.u,1,commander);
        assertEquals(150,first.join().award().gold());
        assertNull(second.join().award());
        assertEquals(150,f.row().getGold());
        assertEquals(150,f.manager.getCached(f.u).orElseThrow().getGold());
        assertThrows(CompletionException.class,()->journal.visit(f.u,2,commander).join());
        assertFalse(journal.hasKey(f.u,1).join());
    }
    @Test void noRetroactiveOrDuplicateKills() throws Exception {
        var old=kill(wolf);
        visit(commander);
        assertFalse(loot.settle(old).join().creditedNow());
        for(int n=0;n<7;n++)assertFalse(loot.settle(kill(wolf)).join().creditedNow());
        kill(elite);
        f.restart();
        bind();
        assertEquals(7,visit(commander).counts().get("meadow"));
        assertEquals(1,visit(commander).completed());
    }
    @Test void walletOverflowRollsBackGoldAndQuest() {
        visit(commander);
        meadow();
        f.db.forGeneration(f.u,1,c->{
            f.wallet.credit(c,f.u,"stone_t1",Long.MAX_VALUE-f.wallet.getBalance(c,f.u,"stone_t1"));
            return null;
        }).join();
        assertThrows(CompletionException.class,()->visit(commander));
        assertEquals(150+huntingGold.get(actor),f.row().getGold());
        assertEquals(1,visit(smith).completed());
    }
    void reachKey() throws Exception {
        visit(commander);
        meadow();
        assertEquals(2,visit(commander).completed());
        assertEquals(450+huntingGold.get(actor),f.db.forGeneration(actor,1,c->f.players.findGold(c,actor).orElseThrow()).join().longValue());
        assertNull(visit(smith).award());
        var registry=ItemConfigLoader.loadFromPaths(Path.of("src/main/resources/config/items.yml"),
                Path.of("src/main/resources/config/runes.yml"));
        var config=CraftingConfigLoader.loadEnhancement(Path.of("src/main/resources/config/enhancement.yml"));
        var rule=config.findUpgradeRule(Tier.T1).orElseThrow();
        var item=ItemInstance.createNew(UUID.randomUUID(),actor,registry.requireTemplate("armor_ashen_helmet"),Rarity.COMMON).issuedFor(1);
        f.db.forGeneration(actor,1,c->{
            f.items.insert(c,item);
            var issued=UUID.randomUUID();
            String recipe="recipe_armor_ashen_helmet";
            assertTrue(f.ledger.recordPendingDelivery(c,issued,actor,"CRAFT_T1",DualMaterialCraftingEngine.craftPayload(recipe,item),recipe));
            assertFalse(f.ledger.markDelivered(c,issued));
            assertTrue(f.ledger.attempt(c,f.ledger.findByTxId(c,issued).orElseThrow(),null,"delivery",false));
            assertTrue(f.ledger.attempt(c,f.ledger.findByTxId(c,issued).orElseThrow(),"delivery",null,true));
            f.wallet.credit(c,actor,registry.findStone(rule.stoneTier()).orElseThrow().id(),rule.stoneCost());
            return null;
        }).join();
        assertEquals(2,visit(smith).completed());
        var tx=new TierUpgradeEngine(f.coordinator(),registry,config,()->0).upgrade(UUID.randomUUID(),actor,item.instanceId(),0).join();
        assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED,tx.status());
        kill(mini);
        assertEquals(3,visit(smith).completed());
        kill(elite);kill(elite);
        assertEquals(0,visit(warden).counts().get("mini"));
        assertFalse(journal.hasKey(actor,1).join());
        kill(mini);
        var award=visit(warden);
        assertEquals(4,award.completed());
        assertTrue(award.award().proofs().contains("challenge_key_world_01"));
        f.restart();
        bind();
        assertTrue(journal.hasKey(actor,1).join());
        assertNull(visit(warden).award());
        assertEquals(1200+huntingGold.get(actor)-rule.goldCost(),f.db.forGeneration(actor,1,c->f.players.findGold(c,actor).orElseThrow()).join().longValue());
        var raw=new ValtheraLoot.Kill(UUID.randomUUID(),actor,1,GuardianTrial.ID,8,8);
        assertThrows(CompletionException.class,()->loot.settle(raw).join());
        assertEquals(4,visit(warden).completed());
        UUID other=UUID.randomUUID();
        assertTrue(f.db.forCharacter(other,c->f.players.insert(c,f.fresh(other))).join());
        assertFalse(journal.hasKey(other,1).join());
        assertThrows(CompletionException.class,()->journal.hasKey(actor,2).join());
    }

    final UUID world=UUID.randomUUID();
    final Valthera.Point arena=new Valthera.Point(480,480);
    Member member(long epoch) {return new Member(new Life(new SessionKey(f.u,epoch),5,world),1,1);}
    GuardianTrial prepare(Member m){
        return GuardianTrial.prepare(rules,journal,List.of(new Entry(m,arena))).join();
    }
    @Test void guardianAdviceIsBoundToEachVerifiedLifeAndNeverSubstitutesForAdmission() throws Exception{
        reachKey();
        var eligible=member(9);
        UUID id=UUID.randomUUID();
        assertTrue(f.db.forCharacter(id,c->f.players.insert(c,f.fresh(id))).join());
        var missing=new Member(new Life(new SessionKey(id,3),4,world),1,1);
        var a=new Entry(eligible,arena);
        var b=new Entry(missing,arena);
        for(var roster:List.of(List.of(a,b),List.of(b,a))){
            var failure=assertThrows(CompletionException.class,()->GuardianTrial.prepare(rules,journal,roster).join());
            var denied=assertInstanceOf(KeyDenied.class,failure.getCause());
            assertEquals(Optional.of(true),denied.verifiedFor(eligible));
            assertEquals(Optional.of(false),denied.verifiedFor(missing));
            assertTrue(denied.verifiedFor(member(10)).isEmpty());
            assertTrue(denied.verifiedFor(new Member(missing.life(),2,1)).isEmpty());
            assertTrue(denied.verifiedFor(null).isEmpty());
        }
        var stale=new Entry(new Member(eligible.life(),2,1),arena);
        var error=assertThrows(CompletionException.class,()->GuardianTrial.prepare(rules,journal,List.of(b,stale)).join());
        assertFalse(error.getCause() instanceof KeyDenied);
        assertTrue(prepare(eligible).matches(eligible));
        assertFalse(journal.hasKey(id,1).join());
    }
    @Test void admissionRefusesMissingProofWrongWorldDuplicateOrOutside() {
        var a=member(1);
        assertThrows(CompletionException.class,()->prepare(a));
        var e=new Entry(a,arena);
        assertThrows(IllegalArgumentException.class,()->GuardianTrial.prepare(rules,journal,List.of(e,e)));
        var other=new Member(new Life(new SessionKey(UUID.randomUUID(),4),5,UUID.randomUUID()),1,1);
        assertThrows(IllegalArgumentException.class,()->GuardianTrial.prepare(rules,journal,List.of(e,new Entry(other,arena))));
        assertThrows(IllegalArgumentException.class,()->GuardianTrial.prepare(rules,journal,List.of(new Entry(a,new Valthera.Point(526,480)))));
    }
    @Test void sylvarisSettlementNeedsProofAndSurvivesReplay() throws Exception {
        readyAtEight();
        var forest=new Sylvaris();
        var service=new ValtheraLoot(f.db,rules,f.manager,forest);
        var k=new ValtheraLoot.Kill(UUID.randomUUID(),actor,1,"sylvaris_amber_beetle",9,8);
        assertThrows(CompletionException.class,()->service.settle(k).join());
        assertTrue(visit(warden).floorTwoOpen());
        assertThrows(CompletionException.class,()->service.settle(k).join());
        long epoch=f.manager.sessions().beginSession(actor).sessionEpoch();
        f.manager.loadPlayer(actor,"QA",epoch).join();
        assertTrue(f.manager.completeValtheraTraining(actor,1,epoch).join());
        assertTrue(f.manager.selectClass(actor,com.ashenrealms.rpg.classes.PlayerClass.VANGUARD).join().isSuccess());
        long gold=f.row().getGold();
        var result=service.settle(k).join();
        assertTrue(result.creditedNow());
        assertTrue(result.xp()>0 && result.gold()>0);
        assertEquals(gold+result.gold(),f.row().getGold());
        f.restart();bind();
        var retry=new ValtheraLoot(f.db,rules,f.manager,forest).settle(k).join();
        assertFalse(retry.creditedNow());
        assertEquals(result.receipt(),retry.receipt());
        assertEquals(result.materials(),retry.materials());
        assertEquals(gold+result.gold(),f.row().getGold());
    }

    @Test void forestJournalSeparateProofsAndT3AfterRestart() throws Exception {
        var forest=new Sylvaris();
        String lyra=forest.quests().giver(1),theren=forest.quests().giver(3),faelar=forest.quests().giver(4);
        assertThrows(CompletionException.class,()->journal.visitForest(actor,1,lyra,forest).join());
        readyAtEight();
        assertTrue(visit(warden).floorTwoOpen());
        long epoch=f.manager.sessions().beginSession(actor).sessionEpoch();
        f.manager.loadPlayer(actor,"QA",epoch).join();
        assertTrue(f.manager.completeValtheraTraining(actor,1,epoch).join());
        assertTrue(f.manager.selectClass(actor,com.ashenrealms.rpg.classes.PlayerClass.VANGUARD).join().isSuccess());
        assertThrows(CompletionException.class,()->journal.visitForest(actor,2,lyra,forest).join());
        assertEquals(0,journal.visitForest(actor,1,commander,forest).join().completed());
        var service=new ValtheraLoot(f.db,rules,f.manager,forest);
        var old=new ValtheraLoot.Kill(UUID.randomUUID(),actor,1,"sylvaris_amber_beetle",9,8);
        service.settle(old).join();
        assertEquals(300,journal.visitForest(actor,1,lyra,forest).join().award().gold());
        assertFalse(service.settle(old).join().creditedNow());
        assertEquals(0,journal.visitForest(actor,1,lyra,forest).join().counts().get("glade"));
        for(int i=0;i<10;i++){
            var k=new ValtheraLoot.Kill(UUID.randomUUID(),actor,1,"sylvaris_amber_beetle",9,8);
            assertTrue(service.settle(k).join().creditedNow());
            assertFalse(service.settle(k).join().creditedNow());
        }
        f.restart();bind();
        assertEquals(10,journal.visitForest(actor,1,theren,forest).join().counts().get("glade"));
        var item=f.db.forGeneration(actor,1,c->{
            f.wallet.credit(c,actor,"mat_floor_03",4);
            f.wallet.credit(c,actor,"mat_floor_04",2);
            f.wallet.credit(c,actor,"stone_t2",1);
            return f.items.findByOwner(c,actor).getFirst();
        }).join();
        var award=journal.visitForest(actor,1,lyra,forest).join().award();
        assertEquals(600,award.gold());
        assertEquals(Map.of("stone_t2",2),award.stones());
        assertNull(journal.visitForest(actor,1,lyra,forest).join().award());
        assertEquals(2,journal.visitForest(actor,1,theren,forest).join().completed());
        var registry=ItemConfigLoader.loadFromPaths(Path.of("src/main/resources/config/items.yml"),
            Path.of("src/main/resources/config/runes.yml"));
        var config=CraftingConfigLoader.loadEnhancement(Path.of("src/main/resources/config/enhancement.yml"));
        var tx=new TierUpgradeEngine(f.coordinator(),registry,config,()->0)
            .upgrade(UUID.randomUUID(),actor,item.instanceId(),item.revision()).join();
        assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED,tx.status());
        assertEquals(3,journal.visitForest(actor,1,theren,forest).join().completed());
        assertNull(journal.visitForest(actor,1,theren,forest).join().award());
        var counts=journal.visitForest(actor,1,faelar,forest).join().counts();
        assertEquals(Map.of("elite",0,"mini",0),counts);
        var hunting=new ValtheraLoot(f.db,rules,f.manager,forest);
        var boss=new ValtheraLoot.Kill(UUID.randomUUID(),actor,1,"sylvaris_heartwood_hydra",16,8);
        var drops=hunting.settle(boss).join();
        assertEquals(Set.of("mat_floor_03","mat_floor_04","stone_t2"),drops.materials().keySet());
        assertFalse(hunting.settle(boss).join().creditedNow());
        assertEquals(Map.of("elite",0,"mini",1),journal.visitForest(actor,1,faelar,forest).join().counts());
        for(int i=0;i<3;i++)assertTrue(hunting.settle(new ValtheraLoot.Kill(
            UUID.randomUUID(),actor,1,"sylvaris_antler_alpha",11,8)).join().creditedNow());
        var gate=journal.visitForest(actor,1,faelar,forest).join();
        assertEquals(4,gate.completed());
        assertEquals(900,gate.award().gold());
        assertEquals(Set.of("challenge_key_world_02"),gate.award().proofs());
        assertNull(journal.visitForest(actor,1,faelar,forest).join().award());
        assertTrue(journal.hasForestKey(actor,1,forest).join());
        assertFalse(journal.hasFloorThreeAccess(actor,1,forest).join());
        var entrant=new Member(new Life(new SessionKey(actor,7),1,UUID.randomUUID()),1,8);
        var roster=List.of(new Entry(entrant,new Valthera.Point(0,850)));
        assertThrows(IllegalArgumentException.class,()->GuardianTrial.prepare(rules,journal,roster));
        var fight=GuardianTrial.prepare(rules,journal,roster,forest).join();
        assertEquals(8398,fight.hp(rules));
        var encounter=UUID.randomUUID();
        fight.begin(encounter,List.of(entrant));
        var clear=new ValtheraLoot.Kill(encounter,actor,1,Sylvaris.GUARDIAN,16,8);
        assertThrows(CompletionException.class,()->hunting.settle(clear).join());
        var victory=fight.finish(clear,entrant.life(),List.of(entrant)).getFirst();
        assertTrue(fight.finish(clear,entrant.life(),List.of(entrant)).isEmpty());
        var reward=hunting.guardian(victory).join();
        assertTrue(reward.creditedNow());
        assertTrue(reward.materials().get("mat_floor_03")>=20 && reward.materials().get("mat_floor_03")<=30);
        assertTrue(reward.materials().get("mat_floor_04")>=10 && reward.materials().get("mat_floor_04")<=15);
        assertTrue(reward.materials().get("stone_t2")>=8 && reward.materials().get("stone_t2")<=12);
        assertFalse(hunting.guardian(victory).join().creditedNow());
        assertNull(journal.visitForest(actor,1,lyra,forest).join().award());
        var finish=journal.visitForest(actor,1,faelar,forest).join();
        assertEquals(Set.of("floor_02_seal","verdant_seed"),finish.award().proofs());
        assertEquals(1500,finish.award().gold());
        assertFalse(finish.floorThreeOpen());
        assertFalse(journal.hasFloorThreeAccess(actor,1,forest).join());
        f.restart();bind();
        assertTrue(f.db.forGeneration(actor,1,c->{
            var data=f.players.findByUuid(c,actor).orElseThrow();
            data.setLevel(16);
            return f.players.update(c,data);
        }).join());
        assertFalse(journal.visitForest(actor,1,lyra,forest).join().floorThreeOpen());
        var opened=journal.visitForest(actor,1,faelar,forest).join();
        assertNull(opened.award());
        assertTrue(opened.floorThreeOpen());
        assertTrue(journal.hasFloorThreeAccess(actor,1,forest).join());
        assertTrue(journal.hasFloorTwoAccess(actor,1).join());
        assertTrue(visit(warden).floorTwoOpen());
    }

    @Test void desertDropsAndQuestRequireThreeVerifiedPassages() throws Exception {
        var forest=new Sylvaris();
        var mines=new Khazrund(forest.book);
        var desert=new Frontier(forest.book,4);
        var next=new Frontier(forest.book,5);
        assertThrows(IllegalArgumentException.class,()->new FrontierRoute(forest,mines,List.of(next)));
        var route=new FrontierRoute(forest,mines,List.of(desert,next));
        String npc=desert.quests().giver(1);
        var mini=new ValtheraLoot.Kill(UUID.randomUUID(),actor,1,"drakgor_bone_leviathan",30,23);
        var locked=new ValtheraLoot(f.db,rules,f.manager,forest,mines,route);
        assertThrows(CompletionException.class,()->locked.settle(mini).join());
        assertThrows(CompletionException.class,()->journal.visitFrontier(actor,1,npc,route,4).join());
        colossusVictoryStaysInKhazrundAndProjectsOnlyAfterLevel23();
        assertTrue(journal.admitted(actor,1,route,4).join());
        assertFalse(journal.admitted(actor,1,route,5).join());
        var service=new ValtheraLoot(f.db,rules,f.manager,forest,mines,route);
        assertThrows(CompletionException.class,()->service.settle(new ValtheraLoot.Kill(UUID.randomUUID(),actor,1,
                "noctharis_bell_acolyte",31,23)).join());
        assertThrows(CompletionException.class,()->service.settle(new ValtheraLoot.Kill(UUID.randomUUID(),actor,1,
                desert.guardian().id(),30,23)).join());
        var first=journal.visitFrontier(actor,1,npc,route,4).join();
        assertEquals(600,first.award().gold());
        assertTrue(desert.guide(first).contains("Bone Vulture"));
        long before=f.row().getGold();
        var receipt=service.settle(mini).join();
        assertTrue(receipt.creditedNow());
        assertEquals(Set.of("mat_floor_07","mat_floor_08","stone_t4"),receipt.materials().keySet());
        assertTrue(receipt.materials().get("stone_t4")>=3 && receipt.materials().get("stone_t4")<=5);
        f.restart();bind();
        var resumed=new ValtheraLoot(f.db,rules,f.manager,forest,mines,route);
        assertFalse(resumed.settle(mini).join().creditedNow());
        assertEquals(before+receipt.gold(),f.row().getGold());
        for(int i=0;i<14;i++)resumed.settle(new ValtheraLoot.Kill(UUID.randomUUID(),actor,1,"drakgor_bone_vulture",24,23)).join();
        var second=journal.visitFrontier(actor,1,npc,route,4).join();
        assertEquals(Map.of("stone_t4",2),second.award().stones());
        assertNull(journal.visitFrontier(actor,1,desert.quests().giver(3),route,4).join().award());
        assertFalse(journal.hasFrontierKey(actor,1,route,4).join());
        assertFalse(journal.admitted(actor,1,route,5).join());
        assertThrows(CompletionException.class,()->journal.visitFrontier(actor,2,npc,route,4).join());
    }

    @Test void councilRejectsUnqualifiedCharacters(){
        var season=new Cycle("winter",5);
        assertThrows(CompletionException.class,()->journal.council(actor,1,null,season,new Altar(Faction.DRAGON_THRONE,null),true).join());
        assertThrows(CompletionException.class,()->journal.council(actor,1,null,season,new Altar(null,Ending.ETERNAL_SEAL),true).join());
    }
    @Test void sevenSealsOnOneGenerationNeverCreateAnEighthFloor() throws Exception {
        var route=earnSeals();
        var forest=route.forest();
        var mines=route.mines();
        councilAndCap(route,forest,mines);
    }
    private void prepareDirectory(){
        assertTrue(f.db.forGeneration(actor,1,c->f.players.updateTutorialCompleted(c,actor,true)
                && f.players.updatePlayerClass(c,actor,com.ashenrealms.rpg.classes.PlayerClass.VANGUARD,false)).join());
    }
    @Test void inspectNeverTurnsInEvenWithAllRequirements()throws Exception{
        var forest=new Sylvaris();
        assertThrows(CompletionException.class,()->journal.inspect(actor,1,1,forest,null).join());
        prepareDirectory();
        assertThrows(CompletionException.class,()->journal.inspect(actor,2,1,forest,null).join());
        assertThrows(CompletionException.class,()->journal.inspect(actor,1,2,forest,null).join());
        var start=journal.inspect(actor,1,1,forest,null).join();
        assertEquals(0,start.completed());
        assertNull(start.award());
        assertNotNull(visit(commander).award());
        meadow();
        var ready=journal.inspect(actor,1,1,forest,null).join();
        assertEquals(1,ready.completed());
        assertEquals(8,ready.counts().get("meadow"));
        assertEquals(2,ready.supplies().size());
        assertTrue(ready.supplies().stream().allMatch(s->s.available()>=s.required()));
        var repeat=journal.inspect(actor,1,1,forest,null).join();
        assertEquals(ready.gold(),repeat.gold());
        assertEquals(ready.supplies(),repeat.supplies());
        assertNull(repeat.award());
        assertNotNull(visit(commander).award());
        var after=journal.inspect(actor,1,1,forest,null).join();
        assertEquals(2,after.completed());
        assertTrue(after.counts().isEmpty()&&after.supplies().isEmpty());
    }
    @Test void forgeBudgetUsesTheSameGenerationAndNeverDebits()throws Exception{
        var registry=ItemConfigLoader.loadFromPaths(Path.of("src/main/resources/config/items.yml"),Path.of("src/main/resources/config/runes.yml"));
        var config=CraftingConfigLoader.loadEnhancement(Path.of("src/main/resources/config/enhancement.yml"));
        var forest=new Sylvaris();
        prepareDirectory();
        visit(commander);
        meadow();
        assertNull(journal.inspect(actor,1,1,forest,null,config,registry).join().forgeBudget());
        visit(commander);
        var turn=journal.inspect(actor,1,1,forest,null,config,registry).join();
        var quote=turn.forgeBudget();
        assertEquals("stone_t1",quote.stoneId());
        assertEquals(config.findUpgradeRule(Tier.T1).orElseThrow(),quote.rule());
        assertTrue(quote.stones()>=2);
        assertEquals(0,quote.missingStones());
        assertTrue(turn.supplies().isEmpty());
        assertThrows(CompletionException.class,()->journal.inspect(actor,2,1,forest,null,config,registry).join());
        assertTrue(f.db.forGeneration(actor,1,c->f.wallet.debit(c,actor,quote.stoneId(),quote.stones()-1)).join());
        for(int i=0;i<2;i++){
            var v=journal.inspect(actor,1,1,forest,null,config,registry).join();
            assertEquals(1,v.forgeBudget().stones());
            assertEquals(1,v.forgeBudget().missingStones());
            assertEquals(turn.gold(),v.gold());
            assertNull(v.award());
            assertEquals(2,v.completed());
        }
    }
    @Test void firstForgeAdviceNeverRecommendsCraftWhileDeliveryUnclear()throws Exception{
        prepareDirectory();
        visit(commander);meadow();visit(commander);
        var registry=ItemConfigLoader.loadFromPaths(Path.of("src/main/resources/config/items.yml"),Path.of("src/main/resources/config/runes.yml"));
        var config=CraftingConfigLoader.loadEnhancement(Path.of("src/main/resources/config/enhancement.yml"));
        var forest=new Sylvaris();
        java.util.function.Supplier<ValtheraJournal.FirstForge> advice=()->
                journal.inspect(actor,1,1,forest,null,config,registry).join().forgeBudget().first();
        long gold=f.row().getGold();
        assertEquals(ValtheraJournal.FirstForge.NEW,advice.get());
        var item=ItemInstance.createNew(UUID.randomUUID(),actor,registry.requireTemplate("wpn_vanguard_greatsword"),Rarity.COMMON).issuedFor(1);
        var issued=UUID.randomUUID();
        String recipe="recipe_wpn_vanguard_greatsword";
        f.db.forGeneration(actor,1,c->{
            f.items.insert(c,item);
            return null;
        }).join();
        assertEquals(ValtheraJournal.FirstForge.REVIEW,advice.get());
        assertTrue(f.db.forGeneration(actor,1,c->f.ledger.recordPendingDelivery(c,issued,actor,"CRAFT_T1",
                DualMaterialCraftingEngine.craftPayload(recipe,item),recipe)).join());
        assertEquals(ValtheraJournal.FirstForge.REVIEW,advice.get());
        assertTrue(f.db.forGeneration(actor,1,c->f.ledger.attempt(c,f.ledger.findByTxId(c,issued).orElseThrow(),null,"reservation",false)).join());
        assertEquals(ValtheraJournal.FirstForge.REVIEW,advice.get());
        assertTrue(f.db.forGeneration(actor,1,c->f.ledger.attempt(c,f.ledger.findByTxId(c,issued).orElseThrow(),"reservation",null,true)).join());
        assertEquals(ValtheraJournal.FirstForge.RECORDED,advice.get());
        assertEquals(gold,f.row().getGold());
        assertEquals(2,journal.inspect(actor,1,1,forest,null).join().completed());
    }
    @Test void forgeAdviceRequiresDeliveredCraftAndUpgradeAndNeverTurnsIn()throws Exception{
        prepareDirectory();
        visit(commander);
        meadow();
        assertEquals(ValtheraJournal.ForgeCheck.UNCHECKED,visit(commander).forgeCheck());
        var forest=new Sylvaris();
        var start=journal.inspect(actor,1,1,forest,null).join();
        assertEquals(ValtheraJournal.ForgeCheck.NOT_PROVEN,start.forgeCheck());
        var registry=ItemConfigLoader.loadFromPaths(Path.of("src/main/resources/config/items.yml"),Path.of("src/main/resources/config/runes.yml"));
        var config=CraftingConfigLoader.loadEnhancement(Path.of("src/main/resources/config/enhancement.yml"));
        var rule=config.findUpgradeRule(Tier.T1).orElseThrow();
        var item=ItemInstance.createNew(UUID.randomUUID(),actor,registry.requireTemplate("armor_ashen_helmet"),Rarity.COMMON).issuedFor(1);
        var issued=UUID.randomUUID();
        f.db.forGeneration(actor,1,c->{
            f.items.insert(c,item);
            String recipe="recipe_armor_ashen_helmet";
            assertTrue(f.ledger.recordPendingDelivery(c,issued,actor,"CRAFT_T1",DualMaterialCraftingEngine.craftPayload(recipe,item),recipe));
            f.wallet.credit(c,actor,registry.findStone(rule.stoneTier()).orElseThrow().id(),rule.stoneCost());
            return null;
        }).join();
        var tx=new TierUpgradeEngine(f.coordinator(),registry,config,()->0).upgrade(UUID.randomUUID(),actor,item.instanceId(),0).join();
        assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED,tx.status());
        assertEquals(ValtheraJournal.ForgeCheck.NOT_PROVEN,journal.inspect(actor,1,1,forest,null).join().forgeCheck());
        assertNull(visit(smith).award());
        f.db.forGeneration(actor,1,c->{
            assertTrue(f.ledger.attempt(c,f.ledger.findByTxId(c,issued).orElseThrow(),null,"delivery",false));
            assertTrue(f.ledger.attempt(c,f.ledger.findByTxId(c,issued).orElseThrow(),"delivery",null,true));
            return null;
        }).join();
        long gold=f.row().getGold();
        for(int n=0;n<2;n++){
            var ready=journal.inspect(actor,1,1,forest,null).join();
            assertEquals(ValtheraJournal.ForgeCheck.READY,ready.forgeCheck());
            assertEquals(2,ready.completed());
            assertEquals(gold,ready.gold());
            assertNull(ready.award());
            assertTrue(ready.forgeHint(2,"Gareth").contains("Không cần nâng thêm"));
        }
        assertThrows(CompletionException.class,()->journal.inspect(actor,2,1,forest,null).join());
        assertNotNull(visit(smith).award());
        assertNull(visit(smith).award());
        assertEquals(ValtheraJournal.ForgeCheck.UNCHECKED,journal.inspect(actor,1,1,forest,null).join().forgeCheck());
    }
    @Test void journalMilestonesStopAtTierSeven()throws Exception{
        var forest=new Sylvaris();
        assertEquals(2,rules.quests().forgeTier());
        assertEquals(3,forest.quests().forgeTier());
        assertEquals(4,new Khazrund(forest.book).quests().forgeTier());
        for(int n=4;n<=7;n++)assertEquals(Math.min(n+1,7),new Frontier(forest.book,n).quests().forgeTier());
    }
    @Test void directoryChecksTrainingAndGeneration()throws Exception{
        assertThrows(CompletionException.class,()->journal.directory(actor,1,null,null).join());
        prepareDirectory();
        var first=journal.directory(actor,1,null,null).join();
        assertEquals(0,first.exits());
        assertTrue(first.proved(1));
        assertFalse(first.proved(2));
        assertEquals(8,first.requiredLevel());
        assertThrows(CompletionException.class,()->journal.directory(actor,2,null,null).join());
        reachKey();
        var key=journal.directory(actor,1,null,null).join();
        assertEquals(4,key.steps());
        assertFalse(key.guardian());
        assertFalse(key.proved(2));
    }
    @Test void sealedFloorQuotesCurrentWalletAndStopsAtAetherion()throws Exception{
        var registry=ItemConfigLoader.loadFromPaths(Path.of("src/main/resources/config/items.yml"),Path.of("src/main/resources/config/runes.yml"));
        var config=CraftingConfigLoader.loadEnhancement(Path.of("src/main/resources/config/enhancement.yml"));
        var route=earnSeals();
        var before=f.db.forGeneration(actor,1,c->f.wallet.getAllBalances(c,actor)).join();
        for(int n=1;n<=7;n++){
            var visit=journal.inspect(actor,1,n,route.forest(),route,config,registry).join();
            assertTrue(visit.passageOpen());
            assertNull(visit.award());
            assertNull(visit.forgeBudget());
            if(n==7){assertNull(visit.departureBudget());continue;}
            var hint=visit.departureBudget();
            assertNotNull(hint);
            assertEquals("stone_t"+n,hint.stoneId());
            assertEquals(n,hint.rule().fromTier().getValue());
            assertEquals(before.getOrDefault(hint.stoneId(),0L).longValue(),hint.stones());
        }
        assertEquals(before,f.db.forGeneration(actor,1,c->f.wallet.getAllBalances(c,actor)).join());
        assertThrows(CompletionException.class,()->journal.inspect(actor,2,5,route.forest(),route,config,registry).join());
    }
    @Test void directoryRequiresEveryVerifiedExit()throws Exception{
        var route=earnSeals();
        assertTrue(f.db.forGeneration(actor,1,c->com.ashenrealms.rpg.character.CharacterManager.dawnwatchEligible(
                f.players.findByUuid(c,actor).orElseThrow(),1)).join());
        var result=journal.directory(actor,1,route.forest(),route).join();
        assertEquals(7,result.exits());
        for(int n=1;n<=7;n++){
            var view=journal.inspect(actor,1,n,route.forest(),route).join();
            assertEquals(5,view.completed());
            assertTrue(view.guardianDefeated()&&view.passageOpen());
            assertNull(view.award());
        }
        assertTrue(result.proved(8));
        var shortRoute=new FrontierRoute(route.forest(),route.mines(),route.floors().subList(0,1));
        var limited=journal.directory(actor,1,route.forest(),shortRoute).join();
        assertEquals(4,limited.exits());
        assertFalse(limited.proved(6));
        assertFalse(limited.proved(8));
    }
    FrontierRoute earnSeals()throws Exception{
        behemothTrialRequiresT5AndProjectsOnlyAfterLevel30();
        var forest=new Sylvaris();
        var mines=new Khazrund(forest.book);
        var route=new FrontierRoute(forest,mines,List.of(new Frontier(forest.book,4),new Frontier(forest.book,5),
                new Frontier(forest.book,6),new Frontier(forest.book,7)));
        var registry=ItemConfigLoader.loadFromPaths(Path.of("src/main/resources/config/items.yml"),Path.of("src/main/resources/config/runes.yml"));
        var config=CraftingConfigLoader.loadEnhancement(Path.of("src/main/resources/config/enhancement.yml"));
        for(int n=5;n<=7;n++){
            final int floor=n;
            var region=route.floor(n);
            var service=new ValtheraLoot(f.db,rules,f.manager,forest,mines,route);
            var q=region.quests();
            int start=List.of(30,37,45).get(n-5);
            int end=List.of(37,45,50).get(n-5);
            String gate=q.giver(5);
            assertTrue(journal.admitted(actor,1,route,n).join());
            assertFalse(journal.admitted(actor,1,route,n+1).join());
            assertEquals(1,journal.visitFrontier(actor,1,q.giver(1),route,n).join().completed());
            String normal=List.of("noctharis_bell_acolyte","draconis_ash_cobra","aetherion_astral_stag").get(n-5);
            String elite=List.of("noctharis_blood_mirror","draconis_elemental_archon","aetherion_astral_pegasus").get(n-5);
            String mini=region.lairs().getFirst().mob();
            var drop=service.settle(new ValtheraLoot.Kill(UUID.randomUUID(),actor,1,mini,end,start)).join();
            assertEquals(Set.of(n==5?"mat_floor_09":"mat_floor_"+(2*n-1),"mat_floor_"+2*n,"stone_t"+Math.min(6,n)),drop.materials().keySet());
            for(int i=0;i<6+n*2;i++)
                service.settle(new ValtheraLoot.Kill(UUID.randomUUID(),actor,1,normal,start+1,start)).join();
            assertEquals(2,journal.visitFrontier(actor,1,q.giver(2),route,n).join().completed());
            if(n<7){
                assertNull(journal.visitFrontier(actor,1,q.giver(3),route,n).join().award());
                var item=f.db.forGeneration(actor,1,c->{
                    f.wallet.credit(c,actor,"stone_t"+floor,config.findUpgradeRule(floor==5?Tier.T5:Tier.T6).orElseThrow().stoneCost());
                    return f.items.findByOwner(c,actor).getFirst();
                }).join();
                var tx=new TierUpgradeEngine(f.coordinator(),registry,config,()->0)
                        .upgrade(UUID.randomUUID(),actor,item.instanceId(),item.revision()).join();
                assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED,tx.status());
            }
            assertEquals(3,journal.visitFrontier(actor,1,q.giver(3),route,n).join().completed());
            for(int i=0;i<(n==5?4:5);i++)service.settle(new ValtheraLoot.Kill(UUID.randomUUID(),actor,1,elite,start+3,start)).join();
            for(int i=0;i<(n==7?2:1);i++){
                assertFalse(journal.hasFrontierKey(actor,1,route,n).join());
                service.settle(new ValtheraLoot.Kill(UUID.randomUUID(),actor,1,region.lairs().get(i).mob(),end,start)).join();
            }
            assertEquals(Set.of("challenge_key_world_0"+n),journal.visitFrontier(actor,1,gate,route,n).join().award().proofs());
            var member=new Member(new Life(new SessionKey(actor,50+n),1,UUID.randomUUID()),1,start);
            var roster=List.of(new Entry(member,new Valthera.Point(region.arena().x(),region.arena().z())));
            var trial=GuardianTrial.prepare(rules,journal,roster,region,forest,route).join();
            var id=UUID.randomUUID();
            trial.begin(id,List.of(member));
            var kill=new ValtheraLoot.Kill(id,actor,1,region.guardian().id(),end,start);
            assertThrows(CompletionException.class,()->service.settle(kill).join());
            var win=trial.finish(kill,member.life(),List.of(member)).getFirst();
            assertTrue(service.guardian(win).join().creditedNow());
            assertFalse(service.guardian(win).join().creditedNow());
            var result=journal.visitFrontier(actor,1,gate,route,n).join();
            assertEquals(Set.of("floor_0"+n+"_seal",List.of("soul_prism","moon_fragment","celestial_sigil").get(n-5)),result.award().proofs());
            assertFalse(journal.finale(actor,1,route).join());
            assertFalse(journal.admitted(actor,1,route,n+1).join());
            f.restart();bind();
            long epoch=f.manager.sessions().beginSession(actor).sessionEpoch();
            var current=f.manager.loadPlayer(actor,"QA",epoch).join().orElseThrow();
            long needed=-current.getXp();
            for(int level=current.getLevel();level<end;level++)
                needed+=com.ashenrealms.rpg.character.XpProgression.requiredXp(level);
            var gain=f.manager.addXpAsync(actor,needed,epoch).join();
            assertTrue(gain.committed());
            assertEquals(end,gain.afterLevel());
            assertEquals(0,gain.afterXp());
            f.manager.unloadPlayer(actor,epoch).join();
            assertNull(journal.visitFrontier(actor,1,gate,route,n).join().award());
        }
        assertFalse(journal.admitted(actor,1,route,8).join());
        assertTrue(journal.finale(actor,1,route).join());
        assertFalse(journal.finale(actor,1,new FrontierRoute(forest,mines,route.floors().subList(0,3))).join());
        assertThrows(CompletionException.class,()->journal.finale(actor,2,route).join());
        return route;
    }
    void councilAndCap(FrontierRoute route,Sylvaris forest,Khazrund mines)throws Exception{
        var season=new Cycle("test",1);
        var oath=new Altar(Faction.DAWN_COVENANT,null);
        var vote=new Altar(null,Ending.MORTAL_FREEDOM);
        assertNull(journal.council(actor,1,route,season,oath,false).join().faction());
        assertTrue(journal.council(actor,1,route,season,oath,true).join().recorded());
        assertEquals(oath.faction(),journal.council(actor,1,route,season,new Altar(Faction.ASHEN_CHOIR,null),true).join().faction());
        assertThrows(CompletionException.class,()->journal.council(actor,1,null,season,vote,true).join());
        assertThrows(CompletionException.class,()->journal.council(actor,2,route,season,vote,true).join());
        assertNull(journal.council(actor,1,route,season,vote,false).join().vote());
        var first=journal.council(actor,1,route,season,vote,true);
        var again=journal.council(actor,1,route,season,vote,true);
        assertNotEquals(first.join().recorded(),again.join().recorded());
        assertEquals(vote.choice(),first.join().winner());
        f.restart();bind();
        var replay=journal.council(actor,1,route,season,new Altar(null,Ending.DIVINE_ASCENSION),true).join();
        assertFalse(replay.recorded());
        assertEquals(Map.of(Ending.MORTAL_FREEDOM,1),replay.counts());
        assertEquals(vote.choice(),replay.vote());
        assertThrows(CompletionException.class,()->journal.council(actor,1,route,new Cycle("test",2),vote,true).join());
        var fresh=journal.council(actor,1,route,new Cycle("summer",2),vote,false).join();
        assertTrue(fresh.counts().isEmpty());
        assertEquals(oath.faction(),fresh.faction());
        var capLoot=new ValtheraLoot(f.db,rules,f.manager,forest,mines,route);
        var capKill=new ValtheraLoot.Kill(UUID.randomUUID(),actor,1,"aetherion_astral_sphinx",50,50);
        var capReward=capLoot.settle(capKill).join();
        assertTrue(capReward.creditedNow());
        assertEquals(0,capReward.xp());
        assertTrue(capReward.gold()>0);
        assertFalse(capLoot.settle(capKill).join().creditedNow());
        assertEquals(0,f.row().getXp());
        assertEquals("[1,2,3,4,5,6,7]",floorFlags().getFirst());
        for(int n=1;n<=7;n++)assertTrue(floorFlags().getLast().contains("floor_0"+n+"_seal"));
    }

    @Test void behemothTrialRequiresT5AndProjectsOnlyAfterLevel30() throws Exception {
        desertDropsAndQuestRequireThreeVerifiedPassages();
        var forest=new Sylvaris();
        var mines=new Khazrund(forest.book);
        var desert=new Frontier(forest.book,4);
        var route=new FrontierRoute(forest,mines,List.of(desert));
        var service=new ValtheraLoot(f.db,rules,f.manager,forest,mines,route);
        var member=new Member(new Life(new SessionKey(actor,42),1,UUID.randomUUID()),1,23);
        var roster=List.of(new Entry(member,new Valthera.Point(0,860)));
        assertThrows(CompletionException.class,()->GuardianTrial.prepare(rules,journal,roster,desert,forest,route).join());
        var registry=ItemConfigLoader.loadFromPaths(Path.of("src/main/resources/config/items.yml"),
                Path.of("src/main/resources/config/runes.yml"));
        var config=CraftingConfigLoader.loadEnhancement(Path.of("src/main/resources/config/enhancement.yml"));
        var item=f.db.forGeneration(actor,1,c->{
            f.wallet.credit(c,actor,"stone_t4",config.findUpgradeRule(Tier.T4).orElseThrow().stoneCost());
            return f.items.findByOwner(c,actor).getFirst();
        }).join();
        var tx=new TierUpgradeEngine(f.coordinator(),registry,config,()->0)
                .upgrade(UUID.randomUUID(),actor,item.instanceId(),item.revision()).join();
        assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED,tx.status());
        assertEquals(3,journal.visitFrontier(actor,1,desert.quests().giver(3),route,4).join().completed());
        String gate=desert.quests().giver(4);
        for(int i=0;i<4;i++)service.settle(new ValtheraLoot.Kill(UUID.randomUUID(),actor,1,"drakgor_mammoth_brute",26,23)).join();
        assertEquals(3,journal.visitFrontier(actor,1,gate,route,4).join().completed());
        service.settle(new ValtheraLoot.Kill(UUID.randomUUID(),actor,1,"drakgor_sabretooth_alpha",30,23)).join();
        assertEquals(Set.of("challenge_key_world_04"),journal.visitFrontier(actor,1,gate,route,4).join().award().proofs());
        var fight=GuardianTrial.prepare(rules,journal,roster,desert,forest,route).join();
        var id=UUID.randomUUID();
        fight.begin(id,List.of(member));
        var kill=new ValtheraLoot.Kill(id,actor,1,desert.guardian().id(),30,23);
        var victory=fight.finish(kill,member.life(),List.of(member)).getFirst();
        assertTrue(service.guardian(victory).join().creditedNow());
        assertFalse(service.guardian(victory).join().creditedNow());
        var wrong=journal.visitFrontier(actor,1,desert.quests().giver(1),route,4).join();
        assertNull(wrong.award());
        assertTrue(wrong.guardianDefeated());
        assertFalse(wrong.passageOpen());
        assertTrue(desert.guide(wrong).contains("Nhận ấn"));
        var last=journal.visitFrontier(actor,1,gate,route,4).join();
        assertFalse(last.passageOpen());
        assertEquals(Set.of("floor_04_seal","ember_core"),last.award().proofs());
        assertFalse(journal.admitted(actor,1,route,5).join());
        f.restart();bind();
        assertTrue(f.db.forGeneration(actor,1,c->{
            var row=f.players.findByUuid(c,actor).orElseThrow();
            row.setLevel(30);
            return f.players.update(c,row);
        }).join());
        assertFalse(journal.admitted(actor,1,route,5).join());
        assertFalse(journal.inspect(actor,1,4,route.forest(),route).join().passageOpen());
        assertFalse(journal.admitted(actor,1,route,5).join());
        var back=journal.visitFrontier(actor,1,desert.quests().giver(3),route,4).join();
        assertFalse(back.passageOpen());
        assertTrue(desert.guide(back).contains("Xác nhận quyền"));
        assertFalse(journal.admitted(actor,1,route,5).join());
        var approved=journal.visitFrontier(actor,1,gate,route,4).join();
        assertNull(approved.award());
        assertTrue(approved.passageOpen());
        assertTrue(desert.guide(approved).contains("cổng tầng 5"));
        assertTrue(journal.admitted(actor,1,route,5).join());
        assertEquals("[1,2,3,4,5]",floorFlags().getFirst());
    }

    @Test void khazrundSettlementRequiresBothFloorsAndSurvivesReplay() throws Exception {
        var forest=new Sylvaris();
        var mines=new Khazrund(forest.book);
        var k=new ValtheraLoot.Kill(UUID.randomUUID(),actor,1,"khazdrumm_basalt_crab",17,16);
        var blocked=new ValtheraLoot(f.db,rules,f.manager,forest,mines);
        assertThrows(CompletionException.class,()->blocked.settle(k).join());
        forestJournalSeparateProofsAndT3AfterRestart();
        long before=f.row().getGold();
        var service=new ValtheraLoot(f.db,rules,f.manager,forest,mines);
        var receipt=service.settle(k).join();
        assertTrue(receipt.creditedNow());
        assertEquals(before+receipt.gold(),f.row().getGold());
        assertTrue(Set.of("mat_floor_05","mat_floor_06","stone_t3").containsAll(receipt.materials().keySet()));
        f.restart();bind();
        var retry=new ValtheraLoot(f.db,rules,f.manager,forest,mines).settle(k).join();
        assertFalse(retry.creditedNow());
        assertEquals(receipt.receipt(),retry.receipt());
        assertEquals(before+receipt.gold(),f.row().getGold());
    }

    @Test void miningJournalRequiresTierFourAndNativeKills() throws Exception {
        var forest=new Sylvaris();
        var mines=new Khazrund(forest.book);
        String borin=mines.quests().giver(1),dain=mines.quests().giver(3),torin=mines.quests().giver(4);
        assertThrows(CompletionException.class,()->journal.visitMines(actor,1,borin,forest,mines).join());
        forestJournalSeparateProofsAndT3AfterRestart();
        assertFalse(journal.hasMineKey(actor,1,forest,mines).join());
        assertEquals(450,journal.visitMines(actor,1,borin,forest,mines).join().award().gold());
        var service=new ValtheraLoot(f.db,rules,f.manager,forest,mines);
        service.settle(new ValtheraLoot.Kill(UUID.randomUUID(),actor,1,"sylvaris_amber_beetle",9,16)).join();
        assertEquals(0,journal.visitMines(actor,1,borin,forest,mines).join().counts().get("mine"));
        for(int i=0;i<12;i++){
            var kill=new ValtheraLoot.Kill(UUID.randomUUID(),actor,1,"khazdrumm_basalt_crab",17,16);
            assertTrue(service.settle(kill).join().creditedNow());
            assertFalse(service.settle(kill).join().creditedNow());
        }
        var registry=ItemConfigLoader.loadFromPaths(Path.of("src/main/resources/config/items.yml"),
                Path.of("src/main/resources/config/runes.yml"));
        var config=CraftingConfigLoader.loadEnhancement(Path.of("src/main/resources/config/enhancement.yml"));
        var item=f.db.forGeneration(actor,1,c->{
            f.wallet.credit(c,actor,"mat_floor_05",4);
            f.wallet.credit(c,actor,"mat_floor_06",2);
            f.wallet.credit(c,actor,"stone_t3",config.findUpgradeRule(Tier.T3).orElseThrow().stoneCost());
            return f.items.findByOwner(c,actor).getFirst();
        }).join();
        assertEquals(12,journal.visitMines(actor,1,dain,forest,mines).join().counts().get("mine"));
        assertEquals(900,journal.visitMines(actor,1,borin,forest,mines).join().award().gold());
        assertEquals(2,journal.visitMines(actor,1,dain,forest,mines).join().completed());
        var tx=new TierUpgradeEngine(f.coordinator(),registry,config,()->0)
                .upgrade(UUID.randomUUID(),actor,item.instanceId(),item.revision()).join();
        assertEquals(TransactionCoordinator.TxStatus.COMMITTED_DELIVERED,tx.status());
        assertEquals(3,journal.visitMines(actor,1,dain,forest,mines).join().completed());
        var boss=new ValtheraLoot.Kill(UUID.randomUUID(),actor,1,"khazdrumm_crystal_wyrm",23,16);
        var drop=service.settle(boss).join();
        assertEquals(Set.of("mat_floor_05","mat_floor_06","stone_t3"),drop.materials().keySet());
        assertFalse(service.settle(boss).join().creditedNow());
        assertEquals(Map.of("elite",0,"mini",1),journal.visitMines(actor,1,torin,forest,mines).join().counts());
        for(int i=0;i<3;i++)service.settle(new ValtheraLoot.Kill(UUID.randomUUID(),actor,1,
                "khazdrumm_clockwork_valkyrie",19,16)).join();
        var key=journal.visitMines(actor,1,torin,forest,mines).join();
        assertEquals(Set.of("challenge_key_world_03"),key.award().proofs());
        assertFalse(key.floorFourOpen());
        f.restart();bind();
        assertTrue(journal.hasMineKey(actor,1,forest,mines).join());
        assertNull(journal.visitMines(actor,1,torin,forest,mines).join().award());
        assertThrows(CompletionException.class,()->journal.visitMines(actor,2,borin,forest,mines).join());
        assertTrue(journal.hasFloorThreeAccess(actor,1,forest).join());
    }

    @Test void colossusVictoryStaysInKhazrundAndProjectsOnlyAfterLevel23() throws Exception {
        miningJournalRequiresTierFourAndNativeKills();
        var forest=new Sylvaris();
        var mines=new Khazrund(forest.book);
        var entrant=new Member(new Life(new SessionKey(actor,31),1,UUID.randomUUID()),1,16);
        var gate=mines.quests().giver(5);
        var service=new ValtheraLoot(f.db,rules,f.manager,forest,mines);
        assertThrows(IllegalArgumentException.class,()->GuardianTrial.prepare(rules,journal,
                List.of(new Entry(entrant,new Valthera.Point(0,0))),mines,forest));
        var fight=GuardianTrial.prepare(rules,journal,List.of(new Entry(entrant,new Valthera.Point(0,860))),mines,forest).join();
        assertEquals(13262,fight.hp(rules));
        var encounter=UUID.randomUUID();
        fight.begin(encounter,List.of(entrant));
        var kill=new ValtheraLoot.Kill(encounter,actor,1,Khazrund.GUARDIAN,23,16);
        assertThrows(CompletionException.class,()->service.settle(kill).join());
        var win=fight.finish(kill,entrant.life(),List.of(entrant)).getFirst();
        assertTrue(fight.finish(kill,entrant.life(),List.of(entrant)).isEmpty());
        var receipt=service.guardian(win).join();
        assertTrue(receipt.creditedNow());
        assertEquals(2915,mines.guardian().xp());
        // Level 23 against level 16 is in the +5..10 bracket in valthera.yml.
        assertEquals(Math.round(2915*1.1),receipt.xp());
        assertEquals(Set.of("mat_floor_05","mat_floor_06","stone_t3"),receipt.materials().keySet());
        assertFalse(service.guardian(win).join().creditedNow());
        var result=journal.visitMines(actor,1,gate,forest,mines).join();
        assertEquals(Set.of("floor_03_seal","tidal_crown"),result.award().proofs());
        assertEquals(2250,result.award().gold());
        assertFalse(result.floorFourOpen());
        assertFalse(journal.hasFloorFourAccess(actor,1,forest,mines).join());
        f.restart();bind();
        assertTrue(f.db.forGeneration(actor,1,c->{
            var row=f.players.findByUuid(c,actor).orElseThrow();
            row.setLevel(23);
            return f.players.update(c,row);
        }).join());
        assertFalse(journal.visitMines(actor,1,mines.quests().giver(1),forest,mines).join().floorFourOpen());
        var unlocked=journal.visitMines(actor,1,gate,forest,mines).join();
        assertNull(unlocked.award());
        assertTrue(unlocked.floorFourOpen());
        assertFalse(unlocked.floorThreeOpen());
        assertEquals("[1,2,3,4]",floorFlags().getFirst());
        assertTrue(journal.hasFloorFourAccess(actor,1,forest,mines).join());
        assertThrows(CompletionException.class,()->journal.hasFloorFourAccess(actor,2,forest,mines).join());
    }

    @Test void floorFlagsAloneCannotPassTheSylvarisGate(){
        f.db.forGeneration(actor,1,c->{
            try(var stmt=c.prepareStatement("UPDATE player_floors SET unlocked_floors=?, obtained_seals=? WHERE uuid=?")){
                stmt.setString(1,"[1,2]");
                stmt.setString(2,"[\"floor_01_seal\"]");
                stmt.setString(3,actor.toString());
                assertEquals(1,stmt.executeUpdate());
            }
            return true;
        }).join();
        var flags=floorFlags();
        assertFalse(journal.hasFloorTwoAccess(actor,1).join());
        assertEquals(flags,floorFlags());
    }

    @Test void guardianLogoutBeforeCommitThenColdReturn() throws Exception {
        returnAfterVictory(false);
    }

    @Test void guardianRejoinQueuedBeforeCommit() throws Exception {
        returnAfterVictory(true);
    }

    private void returnAfterVictory(boolean quick) throws Exception {
        reachKey();
        assertTrue(f.db.forGeneration(actor,1,c->{
            var row=f.players.findByUuid(c,actor).orElseThrow();
            row.setLevel(8);
            row.setXp(com.ashenrealms.rpg.character.XpProgression.requiredXp(8)-1);
            return f.players.update(c,row);
        }).join());
        long epoch=f.manager.sessions().beginSession(actor).sessionEpoch();
        var before=f.manager.loadPlayer(actor,"QA",epoch).join().orElseThrow();
        // A pre-trial V1 receipt remains visible but is not a quest clearance.
        var legacy=new ValtheraLoot.Kill(UUID.randomUUID(),actor,1,GuardianTrial.ID,8,8);
        f.db.forGeneration(actor,1,c->{
            String action="VALTHERA_MATERIALS_V1";
            var tx=UUID.nameUUIDFromBytes((action+"/"+legacy.encounter()+"/"+actor).getBytes(java.nio.charset.StandardCharsets.UTF_8));
            var json=new com.google.gson.Gson().toJson(Map.of("kill",legacy,"materials",Map.of()));
            assertTrue(f.ledger.recordPendingDelivery(c,tx,actor,action,json,action+"/"+legacy.encounter()+"/"+actor+"/1"));
            assertTrue(f.ledger.markDelivered(c,tx));
            return true;
        }).join();
        assertEquals(4,visit(warden).completed());
        var prior=loot.guardianReceipts(actor,1,null).join();
        assertEquals(1,prior.size());
        assertEquals(legacy.encounter(),prior.getFirst().encounter());
        var wallet=new TreeMap<>(f.db.forGeneration(actor,1,c->f.wallet.getAllBalances(c,actor)).join());
        var m=new Member(member(epoch).life(),before.generation(),before.getLevel());
        var trial=prepare(m);
        var id=UUID.randomUUID();
        trial.begin(id,List.of(m),10);
        var kill=new ValtheraLoot.Kill(id,actor,1,GuardianTrial.ID,8,8);
        var victories=trial.finish(kill,m.life(),List.of(m),10);
        assertEquals(1,victories.size());
        var win=victories.getFirst();

        // Hold the worker one queue entry before settlement, without changing commit or callback code.
        var entered=new java.util.concurrent.CountDownLatch(1);
        var release=new java.util.concurrent.CountDownLatch(1);
        var boundary=f.db.forGeneration(actor,1,c->{
            entered.countDown();
            try {
                if(!release.await(15,java.util.concurrent.TimeUnit.SECONDS))throw new java.sql.SQLException("queue timeout");
            } catch(InterruptedException e){Thread.currentThread().interrupt(); throw new java.sql.SQLException(e);}
            return true;
        });
        java.util.concurrent.CompletableFuture<ValtheraLoot.Result> grant;
        java.util.concurrent.CompletableFuture<Void> retired;
        java.util.concurrent.CompletableFuture<Optional<com.ashenrealms.rpg.character.CharacterData>> returning=null;
        try {
            assertTrue(entered.await(5,java.util.concurrent.TimeUnit.SECONDS));
            grant=loot.guardian(win);
            retired=f.manager.unloadPlayer(actor,epoch);
            if(quick)returning=f.manager.loadPlayer(actor,"QA");
            assertFalse(f.manager.sessions().isCurrent(actor,epoch));
            assertFalse(grant.isDone());
        } finally {release.countDown();}
        boundary.join();
        var receipt=grant.join();
        retired.join();
        assertTrue(receipt.creditedNow());
        assertTrue(receipt.xp()>0);
        if(!quick){
            assertTrue(f.manager.getCached(actor).isEmpty());
            f.restart();
            bind();
            returning=f.manager.loadPlayer(actor,"QA");
        }
        var loaded=returning.join().orElseThrow();
        assertFalse(loot.guardian(win).join().creditedNow());
        for(var row:List.of(loaded,f.manager.getCached(actor).orElseThrow(),f.row())){
            assertEquals(actor,row.getUuid());
            assertEquals(1,row.generation());
            assertEquals(before.getGold()+receipt.gold(),row.getGold());
            assertEquals(9,row.getLevel());
            assertEquals(receipt.xp()-1,row.getXp());
        }
        receipt.materials().forEach((key,n)->wallet.merge(key,n.longValue(),Long::sum));
        assertEquals(wallet,f.db.forGeneration(actor,1,c->f.wallet.getAllBalances(c,actor)).join());
        var expected=new ValtheraLoot.Result(receipt.receipt(),false,receipt.materials(),receipt.xp(),receipt.gold());
        assertEquals(List.of(new ValtheraLoot.GuardianReceipt(1,id,expected),prior.getFirst()),loot.guardianReceipts(actor,1,null).join());
        assertFalse(journal.hasFloorTwoAccess(actor,1).join());
        var sealed=visit(warden);
        assertEquals(Set.of("floor_01_seal","solar_heart"),sealed.award().proofs());
        assertTrue(sealed.floorTwoOpen());
        assertNull(visit(warden).award());
        long total=loaded.getGold()+sealed.award().gold();
        assertEquals(total,f.manager.getCached(actor).orElseThrow().getGold());
        f.manager.unloadPlayer(actor).join();
        f.restart();
        bind();
        assertEquals(total,f.row().getGold());
        assertEquals(List.of("[1,2]","[\"floor_01_seal\"]"),floorFlags());
        assertTrue(journal.hasFloorTwoAccess(actor,1).join());
        assertNull(visit(warden).award());
        assertEquals(expected,loot.guardianReceipts(actor,1,id).join().getFirst().reward());
    }

    @Test void chainThroughRealUpgradeAndKeyRestart() throws Exception {
        reachKey();
        var m=member(3);
        var trial=prepare(m);
        UUID encounter=UUID.randomUUID();
        assertEquals(5320,trial.hp(rules));
        assertEquals(41,trial.damage(rules));
        trial.begin(encounter,List.of(m));
        var kill=new ValtheraLoot.Kill(encounter,f.u,1,GuardianTrial.ID,8,1);
        var victories=trial.finish(kill,m.life(),List.of(m));
        assertEquals(1,victories.size());
        assertTrue(trial.finish(kill,m.life(),List.of(m)).isEmpty());
        var first=loot.guardian(victories.getFirst()).join();
        assertTrue(first.creditedNow());
        assertEquals(3,first.materials().size());
        f.restart();
        bind();
        assertFalse(loot.guardian(victories.getFirst()).join().creditedNow());
        assertEquals(4,visit(smith).completed());
        var award=visit(warden);
        assertEquals(5,award.completed());
        assertEquals(750,award.award().gold());
        assertEquals(Set.of("floor_01_seal","solar_heart"),award.award().proofs());
        assertNull(visit(warden).award());
        assertFalse(journal.canUnlockFloorTwo(f.u,1).join());
        f.db.forGeneration(f.u,1,c->{
            var row=f.players.findByUuid(c,f.u).orElseThrow();
            row.setLevel(8);
            return f.players.update(c,row);
        }).join();
        assertTrue(journal.canUnlockFloorTwo(f.u,1).join());
        assertFalse(journal.hasFloorTwoAccess(actor,1).join());
        assertFalse(visit(smith).floorTwoOpen());
        assertEquals(List.of("[1]","[\"floor_01_seal\"]"),floorFlags());
        long before=f.row().getGold();
        assertTrue(visit(warden).floorTwoOpen());
        f.restart();
        bind();
        assertTrue(journal.hasFloorTwoAccess(actor,1).join());
        assertNull(visit(warden).award());
        assertEquals(before,f.row().getGold());
        assertEquals(1,f.row().getCurrentFloor());
        assertEquals(List.of("[1,2]","[\"floor_01_seal\"]"),floorFlags());
        assertThrows(CompletionException.class,()->journal.hasFloorTwoAccess(actor,2).join());
    }
    List<String> floorFlags(){
        return f.db.forGeneration(actor,1,c->{
            try(var q=c.prepareStatement("SELECT unlocked_floors,obtained_seals FROM player_floors WHERE uuid=?")){
                q.setString(1,actor.toString());
                try(var rs=q.executeQuery()){
                    assertTrue(rs.next());
                    return List.of(rs.getString(1),rs.getString(2));
                }
            }
        }).join();
    }
    void flags(String floors,String seals){
        f.db.forGeneration(actor,1,c->{
            try(var q=c.prepareStatement("UPDATE player_floors SET unlocked_floors=?,obtained_seals=? WHERE uuid=?")){
                q.setString(1,floors);
                q.setString(2,seals);
                q.setString(3,actor.toString());
                assertEquals(1,q.executeUpdate());
                return true;
            }
        }).join();
    }
    @Test void recentGuardianWindowAndExactLookupNeverSettleAgain()throws Exception{
        reachKey();
        var m=member(3);
        var history=new ArrayList<ValtheraLoot.GuardianReceipt>();
        for(int i=0;i<4;i++){
            var trial=prepare(m);
            UUID id=UUID.randomUUID();
            trial.begin(id,List.of(m),10);
            var k=new ValtheraLoot.Kill(id,actor,1,GuardianTrial.ID,8,1);
            var win=trial.finish(k,m.life(),List.of(m),10).getFirst();
            var r=loot.guardian(win).join();
            assertTrue(r.creditedNow());
            history.addFirst(new ValtheraLoot.GuardianReceipt(1,id,
                    new ValtheraLoot.Result(r.receipt(),false,r.materials(),r.xp(),r.gold())));
        }
        var ordinary=kill(wolf);
        f.restart();bind();
        long gold=f.row().getGold();
        assertEquals(history.subList(0,3),loot.guardianReceipts(actor,1,null).join());
        assertTrue(loot.guardianReceipts(actor,1,ordinary.encounter()).join().isEmpty());
        assertTrue(loot.guardianReceipts(actor,1,UUID.randomUUID()).join().isEmpty());
        assertThrows(CompletionException.class,()->loot.guardianReceipts(actor,2,null).join());
        assertThrows(CompletionException.class,()->loot.guardianReceipts(actor,2,history.getFirst().encounter()).join());
        assertEquals(gold,f.row().getGold());
        for(int i=0;i<64;i++)kill(wolf);
        gold=f.row().getGold();
        assertTrue(loot.guardianReceipts(actor,1,null).join().isEmpty());
        for(var row:history)assertEquals(List.of(row),loot.guardianReceipts(actor,1,row.encounter()).join());
        assertEquals(gold,f.row().getGold());
    }
    @Test void firstGuardianReceiptSurvivesAnotherVictoryReplayAndRestart()throws Exception{
        reachKey();
        var m=member(3);
        assertNull(visit(warden).firstGuardian());
        ValtheraLoot.Result first=null;
        for(int i=0;i<2;i++){
            var trial=prepare(m);
            UUID id=UUID.randomUUID();
            trial.begin(id,List.of(m));
            var k=new ValtheraLoot.Kill(id,actor,1,GuardianTrial.ID,8,1);
            var win=trial.finish(k,m.life(),List.of(m)).getFirst();
            var reward=loot.guardian(win).join();
            assertTrue(reward.creditedNow());
            if(i==0)first=reward;
            else assertNotEquals(first.receipt(),reward.receipt());
            assertFalse(loot.guardian(win).join().creditedNow());
        }
        f.restart();bind();
        long epoch=f.manager.sessions().beginSession(actor).sessionEpoch();
        f.manager.loadPlayer(actor,"QA",epoch).join();
        assertTrue(f.manager.completeValtheraTraining(actor,1,epoch).join());
        assertTrue(f.manager.selectClass(actor,com.ashenrealms.rpg.classes.PlayerClass.VANGUARD).join().isSuccess());
        var expected=new ValtheraLoot.Result(first.receipt(),false,first.materials(),first.xp(),first.gold());
        long gold=f.row().getGold();
        assertEquals(expected,journal.inspect(actor,1,1,null,null).join().firstGuardian());
        assertEquals(expected,journal.inspect(actor,1,1,null,null).join().firstGuardian());
        assertEquals(gold,f.row().getGold());
        assertThrows(CompletionException.class,()->journal.inspect(actor,2,1,null,null).join());
        assertEquals(expected,visit(warden).firstGuardian());
    }
    void readyAtEight() throws Exception {
        reachKey();
        var m=member(3);
        var trial=prepare(m);
        UUID id=UUID.randomUUID();
        trial.begin(id,List.of(m));
        var k=new ValtheraLoot.Kill(id,actor,1,GuardianTrial.ID,8,1);
        assertTrue(loot.guardian(trial.finish(k,m.life(),List.of(m)).getFirst()).join().creditedNow());
        assertTrue(f.db.forGeneration(actor,1,c->{
            var row=f.players.findByUuid(c,actor).orElseThrow();
            row.setLevel(8);
            return f.players.update(c,row);
        }).join());
    }
    @Test void floorFlagsCannotReplaceProofs(){
        flags("[1,2]","[\"floor_01_seal\"]");
        assertTrue(f.db.forGeneration(actor,1,c->{
            var row=f.players.findByUuid(c,actor).orElseThrow();
            row.setLevel(8);
            return f.players.update(c,row);
        }).join());
        assertFalse(visit(warden).floorTwoOpen());
        assertFalse(journal.hasFloorTwoAccess(actor,1).join());
    }
    @Test void gateAndRewardAreAtomicEvenWithConcurrentVisits() throws Exception {
        readyAtEight();
        flags("[1, 3]","[\"old_mark\"]");
        var a=journal.visit(actor,1,warden);
        var b=journal.visit(actor,1,warden);
        assertTrue(a.join().floorTwoOpen());
        assertTrue(b.join().floorTwoOpen());
        assertEquals(1,List.of(a.join(),b.join()).stream().filter(v->v.award()!=null).count());
        assertEquals(List.of("[1, 3,2]","[\"old_mark\",\"floor_01_seal\"]"),floorFlags());
        assertTrue(journal.hasFloorTwoAccess(actor,1).join());
    }
    @Test void corruptSealListRollsBackRewardAndQuest() throws Exception {
        readyAtEight();
        long before=f.row().getGold();
        for(String bad:List.of("[1]","[null]","{}","[] []","[\"x\",\"x\"]")){
            flags("[1]",bad);
            assertThrows(CompletionException.class,()->visit(warden));
            assertEquals(before,f.row().getGold());
            assertEquals(4,visit(smith).completed());
            assertEquals(List.of("[1]",bad),floorFlags());
            assertFalse(journal.hasFloorTwoAccess(actor,1).join());
        }
        flags("[1]","[]");
        assertTrue(visit(warden).floorTwoOpen());
        assertEquals(before+750,f.row().getGold());
    }
    @Test void admissionDoesNotSurviveChangedSessionOrWrongEncounter() throws Exception {
        reachKey();
        var a=member(2);
        var b=member(3);
        var trial=prepare(a);
        UUID entity=UUID.randomUUID();
        assertThrows(IllegalStateException.class,()->trial.begin(entity,List.of(b)));
        trial.begin(entity,List.of(a));
        var kill=new ValtheraLoot.Kill(entity,f.u,1,GuardianTrial.ID,8,1);
        assertTrue(trial.finish(kill,b.life(),List.of(a)).isEmpty());
        assertTrue(trial.finish(kill,a.life(),List.of(a)).isEmpty());
        var next=prepare(a);
        next.begin(UUID.randomUUID(),List.of(a));
        assertTrue(next.finish(kill,a.life(),List.of(a)).isEmpty());
        assertEquals(4,visit(warden).completed());
    }

    @Test void optionalMinimumRejectsChipFinisherAndCountsEffectiveAid() throws Exception {
        var roster=new ArrayList<Entry>();
        for(int i=0;i<5;i++){
            if(i>0){
                actor=UUID.randomUUID();
                assertTrue(f.db.forCharacter(actor,c->f.players.insert(c,f.fresh(actor))).join());
            }
            roster.add(new Entry(new Member(new Life(new SessionKey(actor,i+1),1,world),1,1),arena));
            reachKey();
        }
        var team=roster.stream().map(Entry::member).toList();
        var fight=GuardianTrial.prepare(rules,journal,roster).join();
        var host=UUID.randomUUID();
        int minimum=Math.ceilDiv(fight.hp(rules),100);
        assertEquals(192,minimum);
        fight.begin(host,team,minimum);
        var finisher=team.getFirst();
        var tank=team.get(1);
        var healer=team.get(2);
        var other=team.get(3);
        var passive=team.get(4);
        assertTrue(fight.support(healer,tank,minimum-1));
        assertTrue(fight.damage(host,healer,1));
        assertTrue(fight.damage(host,tank,minimum/2));
        assertTrue(fight.damage(host,tank,minimum/2));
        assertTrue(fight.support(passive,healer,minimum));
        assertTrue(fight.support(passive,finisher,minimum));
        assertTrue(fight.damage(host,finisher,minimum-2));
        assertTrue(fight.damage(host,other,minimum));
        var kill=new ValtheraLoot.Kill(host,f.u,1,GuardianTrial.ID,8,1);
        var winners=fight.finish(kill,finisher.life(),team,1);
        assertEquals(Set.of(tank,healer,other),new HashSet<>(winners.stream().map(GuardianTrial.Victory::recipient).toList()));
        assertTrue(fight.finish(kill,finisher.life(),team,minimum).isEmpty());
        var payouts=loot.guardianTeam(winners).join();
        assertEquals(winners.size(),payouts.size());
        for(var victory:winners)assertTrue(payouts.get(victory.recipient().owner()).creditedNow());
        for(var m:team){
            actor=m.owner();
            assertEquals(m.equals(finisher)||m.equals(passive)?4:5,visit(warden).completed());
        }
    }
    @Test void levelGainKeepsDamageAndDirectAidButRewardsCurrentLevel() throws Exception {
        reachKey();
        var a=new Member(new Life(new SessionKey(actor,1),1,world),1,1);
        actor=UUID.randomUUID();
        assertTrue(f.db.forCharacter(actor,c->f.players.insert(c,f.fresh(actor))).join());
        reachKey();
        var b=new Member(new Life(new SessionKey(actor,2),1,world),1,1);
        var t=GuardianTrial.prepare(rules,journal,List.of(new Entry(a,arena),new Entry(b,arena))).join();
        var host=UUID.randomUUID();
        var nextA=new Member(a.life(),1,2);
        var nextB=new Member(b.life(),1,2);
        assertFalse(t.matches(nextA));
        assertThrows(IllegalStateException.class,()->t.begin(host,List.of(nextA,b),100));
        t.begin(host,List.of(a,b),100);
        assertTrue(t.damage(host,a,40));
        assertTrue(t.support(b,a,60));
        assertFalse(t.support(a,nextA,100));
        assertTrue(t.support(nextB,nextA,40));
        assertEquals(100.0,t.contribution(nextB).orElseThrow().pendingAid());
        assertTrue(t.damage(host,nextA,60));
        assertTrue(t.contribution(nextA).orElseThrow().enough());
        assertTrue(t.contribution(nextB).orElseThrow().enough());
        var kill=new ValtheraLoot.Kill(host,a.owner(),1,GuardianTrial.ID,8,1);
        var live=List.of(nextA,nextB);
        var winners=t.finish(kill,a.life(),live,1);
        assertEquals(Set.copyOf(live),new HashSet<>(winners.stream().map(GuardianTrial.Victory::recipient).toList()));
        assertTrue(t.finish(kill,a.life(),live,1).isEmpty());
    }

    @Test void levelGainCannotTransferContributionOrForgeLethalLevel() throws Exception {
        reachKey();
        var a=new Member(new Life(new SessionKey(actor,1),1,world),1,2);
        var next=new Member(a.life(),1,3);
        var host=UUID.randomUUID();
        for(int level:List.of(1,3,4)){
            var t=GuardianTrial.prepare(rules,journal,List.of(new Entry(a,arena))).join();
            t.begin(host,List.of(a),100);
            for(var bad:List.of(new Member(a.life(),2,3),new Member(a.life(),1,1),new Member(a.life(),1,51),
                    new Member(new Life(a.life().session(),2,world),1,3),
                    new Member(new Life(new SessionKey(actor,2),1,world),1,3),
                    new Member(new Life(a.life().session(),1,UUID.randomUUID()),1,3))){
                assertFalse(t.damage(host,bad,100));
                assertTrue(t.contribution(bad).isEmpty());
            }
            var kill=new ValtheraLoot.Kill(host,a.owner(),1,GuardianTrial.ID,8,level);
            assertTrue(t.finish(kill,a.life(),level==3?List.of(a,next):List.of(next),100).isEmpty());
        }
    }

    @Test void contributionSnapshotFollowsDirectCreditAndLife() throws Exception {
        var roster=new ArrayList<Entry>();
        for(int i=0;i<3;i++){
            if(i>0){
                actor=UUID.randomUUID();
                assertTrue(f.db.forCharacter(actor,c->f.players.insert(c,f.fresh(actor))).join());
            }
            roster.add(new Entry(new Member(new Life(new SessionKey(actor,i+1),1,world),1,1),arena));
            reachKey();
        }
        var team=roster.stream().map(Entry::member).toList();
        var host=UUID.randomUUID();
        var a=team.getFirst();
        var b=team.get(1);
        var c=team.get(2);
        var disabled=GuardianTrial.prepare(rules,journal,roster).join();
        disabled.begin(host,team);
        assertTrue(disabled.contribution(a).isEmpty());
        disabled.abandon();
        var t=GuardianTrial.prepare(rules,journal,roster).join();
        assertTrue(t.contribution(a).isEmpty());
        t.begin(host,team,100);
        assertTrue(t.contribution(new Member(new Life(new SessionKey(a.owner(),9),1,world),1,1)).isEmpty());
        assertTrue(t.contribution(new Member(a.life(),2,1)).isEmpty());
        assertTrue(t.support(a,b,100));
        assertTrue(t.support(b,c,100));
        assertTrue(t.damage(host,c,100));
        assertTrue(t.damage(host,b,99.75));
        assertTrue(t.contribution(b).orElseThrow().enough());
        assertEquals(new GuardianTrial.Contribution(0,100,100),t.contribution(a).orElseThrow());
        assertTrue(t.damage(host,b,0.25));
        assertEquals(new GuardianTrial.Contribution(100,0,100),t.contribution(a).orElseThrow());
        t.abandon();
        assertTrue(t.contribution(a).isEmpty());
    }
    @Test void exactLethalThresholdAndMissingProof() throws Exception {
        reachKey();
        var m=new Member(new Life(new SessionKey(actor,1),1,world),1,1);
        var team=List.of(m);
        for(double loss:new double[]{0,-1,Double.NaN,Double.POSITIVE_INFINITY,53.99,54}){
            var trial=prepare(m);
            var host=UUID.randomUUID();
            assertThrows(IllegalArgumentException.class,()->trial.begin(host,team,-1));
            trial.begin(host,team,Math.ceilDiv(trial.hp(rules),100));
            var kill=new ValtheraLoot.Kill(host,actor,1,GuardianTrial.ID,8,1);
            assertEquals(loss==54?1:0,trial.finish(kill,m.life(),team,loss).size());
        }
    }
    @Test void fiveKeysIndividualReceiptsAbsentMemberAndScaling() throws Exception {
        var roster=new ArrayList<Entry>();
        for(int i=0;i<5;i++) {
            if(i>0) {
                actor=UUID.randomUUID();
                assertTrue(f.db.forCharacter(actor,c->f.players.insert(c,f.fresh(actor))).join());
            }
            var member=new Member(new Life(new SessionKey(actor,i+1),1,world),1,1);
            roster.add(new Entry(member,arena));
            assertThrows(CompletionException.class,()->GuardianTrial.prepare(rules,journal,roster).join());
            reachKey();
            var check=GuardianTrial.prepare(rules,journal,roster).join();
            assertEquals(5320+3458*i,check.hp(rules));
            assertEquals(41+6.15*i,check.damage(rules),1e-8);
            assertEquals(i>=2,check.scale().adds());
            assertEquals(i>=2,check.scale().aoe());
        }
        var trial=GuardianTrial.prepare(rules,journal,roster).join();
        var team=roster.stream().map(Entry::member).toList();
        UUID entity=UUID.randomUUID();
        trial.begin(entity,team);
        var kill=new ValtheraLoot.Kill(entity,f.u,1,GuardianTrial.ID,8,1);
        assertTrue(trial.support(team.get(1),team.get(2),10));
        assertTrue(trial.damage(entity,team.get(2),1));
        assertTrue(trial.support(team.get(3),team.getFirst(),5));
        assertTrue(trial.damage(entity,team.get(4),100));
        var winners=trial.finish(kill,team.getFirst().life(),team.subList(0,4));
        assertEquals(4,winners.size());
        assertFalse(trial.damage(entity,team.get(1),1));
        assertFalse(trial.support(team.get(1),team.get(2),10));
        var second=GuardianTrial.prepare(rules,journal,roster).join();
        var secondId=UUID.randomUUID();
        assertFalse(second.support(team.get(1),team.getFirst(),1));
        second.begin(secondId,team);
        var b=team.get(1);
        assertFalse(second.damage(entity,b,1));
        assertFalse(second.damage(secondId,new Member(b.life(),2,1),1));
        assertFalse(second.damage(secondId,new Member(new Life(new SessionKey(b.owner(),99),1,world),1,1),1));
        assertFalse(second.damage(secondId,b,Double.NaN));
        assertFalse(second.support(b,b,1));
        assertFalse(second.support(b,team.getFirst(),0));
        assertTrue(second.support(team.get(2),b,1));
        assertTrue(second.support(team.get(3),team.get(2),1));
        var solo=second.finish(new ValtheraLoot.Kill(secondId,f.u,1,GuardianTrial.ID,8,1),team.getFirst().life(),team);
        assertEquals(List.of(team.getFirst()),solo.stream().map(GuardianTrial.Victory::recipient).toList());
        Set<UUID> receipts=new HashSet<>();
        var payouts=loot.guardianTeam(winners).join();
        var replay=loot.guardianTeam(winners).join();
        assertEquals(winners.size(),payouts.size());
        for(var win:winners) {
            var receipt=payouts.get(win.recipient().owner());
            assertTrue(receipts.add(receipt.receipt()));
            assertTrue(receipt.creditedNow());
            var repeated=replay.get(win.recipient().owner());
            assertFalse(repeated.creditedNow());
            assertEquals(receipt.receipt(),repeated.receipt());
        }
        for (int i=0;i<5;i++) {
            actor=team.get(i).owner();
            assertEquals(i==4?4:5,visit(warden).completed());
        }
    }
}
