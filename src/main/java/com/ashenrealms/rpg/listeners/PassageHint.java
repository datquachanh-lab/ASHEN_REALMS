package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.combat.CombatLife;
import com.ashenrealms.rpg.world.TowerPortal;

/** A local denial never grants access. The saved unlock and landing checks still run separately. */
final class PassageHint {
    private PassageHint() {}
    static final String SESSION="Phiên nhân vật chưa sẵn sàng.";
    static final String RETRY=" Bước ra khỏi cổng rồi vào lại.";
    static final String EXPIRED="Cổng đã hết thời gian chờ xác minh.";
    static final String EQUIPMENT="Đang kiểm tra trang bị hoặc giao dịch. Hãy chờ hoàn tất.";
    static final String CONTROL="Hãy chờ hết hiệu ứng khống chế.";
    static final String DEAD="Hãy chờ hồi sinh trước khi qua cổng.";

    static String arch(TowerPortal.Arch a) {
        return "Hãy đứng trên nền vàng tại cổng ("+a.x()+", "+a.y()+", "+a.z()+").";
    }

    static String profile(CharacterData data,long generation) {
        if(data==null || generation<=0 || data.generation()!=generation) return SESSION;
        if(!data.hasRace())return "Chọn chủng tộc bằng /ashen race trước khi qua cổng.";
        if(data.getCurrentFloor()!=1)return "Chưa xác minh được hồ sơ tầng. Hãy báo quản trị viên.";
        if(!data.isTutorialCompleted())return "Hãy hoàn tất hướng dẫn Tầng 1. Xem bước tiếp theo bằng /ashen profile.";
        if(!data.hasPlayerClass())return "Hãy chọn lớp bằng /ashen class trước khi qua cổng.";
        return SESSION;
    }

    static String combat(CombatLife.Status state) {
        if(!state.alive() || state.deathPending())return DEAD;
        long ns=state.combatTagRemainingNanos();
        if(ns!=0)return ns<0?SESSION:"Đang giao tranh. Hãy chờ "+(1+(ns-1)/1_000_000_000L)+" giây nếu không giao tranh thêm.";
        if(state.rootRemainingNanos()!=0 || state.stunRemainingNanos()!=0)return CONTROL;
        return null;
    }
}
