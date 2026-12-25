package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.crafting.TransactionCoordinator.TxOutcome;
import com.ashenrealms.rpg.items.ItemInstance;
import com.ashenrealms.rpg.items.SocketState;

import java.math.BigDecimal;
import java.util.UUID;

/** Display only. A committed payment is not evidence of a successful roll. */
public record SmithFeedback(boolean success, String message) {
    private static final SmithFeedback UNCERTAIN = warn("Chưa rõ kết quả. Đừng bấm lại, hãy yêu cầu đối soát.");

    static String percent(double rate) {
        return BigDecimal.valueOf(rate).movePointRight(2).stripTrailingZeros().toPlainString() + "%";
    }

    private static SmithFeedback warn(String text) { return new SmithFeedback(false, text); }
    private static SmithFeedback ok(String text) { return new SmithFeedback(true, text); }

    public static SmithFeedback describe(UUID request, String action, String target, ItemInstance before, TxOutcome result) {
        if (result == null || !request.equals(result.txId())) return UNCERTAIN;
        return switch (result.status()) {
            case DATABASE_ERROR -> UNCERTAIN;
            case ROLLED_BACK -> warn("Giao dịch đã hoàn tác.");
            case REJECTED_IN_FLIGHT -> warn("Đang có giao dịch. Hãy chờ kết quả.");
            case REJECTED_VALIDATION -> warn("Không đủ điều kiện. Kiểm tra lại lựa chọn.");
            case REJECTED_REVISION_CONFLICT -> warn("Trang bị đã thay đổi. Hãy chọn lại.");
            case REJECTED_INSUFFICIENT_RESOURCES -> warn("Không đủ vàng hoặc nguyên liệu.");
            case IDEMPOTENT_REPLAY -> warn("Giao dịch đã ghi nhận. Kiểm tra kết quả trước đó.");
            case COMMITTED_PENDING_DELIVERY -> warn("Đã ghi giao dịch. Đang chờ giao hoặc đối soát.");
            case COMMITTED_DELIVERED -> delivered(action, target, before, result.updatedItem());
        };
    }

    private static SmithFeedback delivered(String action, String target, ItemInstance before, ItemInstance after) {
        if ("CRAFT_T1".equals(action)) return ok("Đã rèn và giao trang bị T1.");
        if ("STONE_FUSION".equals(action)) return ok("Đã dung hợp đá.");
        if (before == null || after == null || before.revision() == Integer.MAX_VALUE) return UNCERTAIN;
        ItemInstance advanced = before.withNextRevision();
        var sockets = before.sockets();
        return switch (action) {
            case "TIER_UPGRADE" -> {
                if (after.equals(advanced))
                    yield warn("Nâng cấp thất bại. Vẫn ở " + before.tier() + ", đã tiêu hao phí và đá.");
                if (before.tier().next().map(advanced::withTier).filter(after::equals).isPresent())
                    yield ok("Đã nâng cấp " + before.tier() + " → " + after.tier() + ".");
                yield UNCERTAIN;
            }
            case "INFUSE_RUNE" -> {
                if (sockets.freeSockets() <= 0 || target == null || target.isBlank()) yield UNCERTAIN;
                if (after.equals(advanced.withSockets(sockets.withSocketedRune(target))))
                    yield ok("Đã khảm Rune.");
                if (after.equals(advanced)) yield warn("Khảm thất bại. Đã tính phí, ô Rune còn nguyên.");
                SocketState broken = new SocketState(sockets.unlockedSockets() - 1,
                        sockets.brokenSockets() + 1, sockets.socketedRunes());
                yield after.equals(advanced.withSockets(broken))
                        ? warn("Khảm thất bại. Đã tính phí, hỏng một ô Rune.") : UNCERTAIN;
            }
            case "REPAIR" -> !before.durability().isFull() &&
                    after.equals(advanced.withDurability(before.durability().repairedFull()))
                    ? ok("Đã sửa đầy độ bền.") : UNCERTAIN;
            case "UNLOCK_SOCKET" -> after.equals(advanced.withSockets(sockets.withUnlockedSocket()))
                    ? ok("Đã mở một ô Rune.") : UNCERTAIN;
            case "REPAIR_BROKEN_SOCKET" -> sockets.brokenSockets() > 0 &&
                    after.equals(advanced.withSockets(sockets.withRepairedBrokenSocket()))
                    ? ok("Đã sửa một ô Rune.") : UNCERTAIN;
            default -> UNCERTAIN;
        };
    }
}
