package com.ashenrealms.rpg.database;

import com.ashenrealms.rpg.listeners.CouncilGuide;
import com.ashenrealms.rpg.world.valthera.CouncilSeason;
import com.ashenrealms.rpg.world.valthera.EternalCouncil.*;
import java.nio.file.Path;
import java.util.Set;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.io.TempDir;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.EnumSource;
import static org.junit.jupiter.api.Assertions.*;

class CouncilOutcomeGuideTest {
    final ValtheraJournalTest x=new ValtheraJournalTest();
    @AfterEach void close(){x.close();}

    @ParameterizedTest @EnumSource(Ending.class)
    void previewThenCommittedThenVerified(Ending e,@TempDir Path dir)throws Exception{
        x.open(dir);
        var route=x.earnSeals();
        var cycle=new Cycle("guide",1);
        var season=new CouncilSeason(x.f.db,cycle,Set.of(e));
        var preview=x.journal.councilGuide(x.actor,1,route,cycle).join();
        var lines=CouncilGuide.lines(cycle,preview,season);
        assertEquals(3,lines.stream().filter(s->s.contains("hiệu ứng tắt")).count());
        String hint=switch(e){
            case ETERNAL_SEAL -> "+10% lượng HP";
            case MORTAL_FREEDOM -> "Tháp Vô Tận";
            case SHATTERED_REBIRTH -> "không ra đá";
            case DIVINE_ASCENSION -> "+5 điểm phần trăm";
        };
        assertTrue(lines.stream().anyMatch(s->s.contains(e.title)&&s.contains("Nếu thắng")&&s.contains(hint)));
        assertTrue(preview.canVote());
        var result=x.journal.council(x.actor,1,route,cycle,new Altar(null,e),true).join();
        var pending=String.join(" ",CouncilGuide.lines(cycle,result,season));
        assertTrue(pending.contains("Chưa xác minh"));
        assertFalse(pending.contains(hint)||pending.contains("Danh hiệu mùa"));
        assertEquals(e,season.refresh().join());
        var active=String.join(" ",CouncilGuide.lines(cycle,result,season));
        assertTrue(active.contains("Đang áp dụng")&&active.contains(hint));
        assertFalse(active.contains("Shift")||active.contains("Nếu thắng"));
        assertEquals(e==Ending.DIVINE_ASCENSION,active.contains("Danh hiệu mùa"));
        var prior=new Result(null,null,result.counts(),e,false,true);
        assertFalse(String.join(" ",CouncilGuide.lines(cycle,prior,season)).contains("Danh hiệu mùa"));
        var off=String.join(" ",CouncilGuide.lines(cycle,result,null));
        assertTrue(off.contains("đã tắt"));
        assertFalse(off.contains(hint)||off.contains("Danh hiệu mùa"));
    }
}
