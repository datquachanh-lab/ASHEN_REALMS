package com.ashenrealms.rpg.hud;

public record ActionBarDecision(boolean shouldSend, String text, Reason reason) {
    public enum Reason { CHANGED, TTL_REFRESH, ALERT, SKIPPED_UNCHANGED, SKIPPED_THROTTLED, SKIPPED_UNAVAILABLE }
}
