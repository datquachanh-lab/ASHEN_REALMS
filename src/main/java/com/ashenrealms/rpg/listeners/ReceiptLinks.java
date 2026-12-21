package com.ashenrealms.rpg.listeners;

import java.util.Objects;
import java.util.UUID;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.event.ClickEvent;
import net.kyori.adventure.text.format.NamedTextColor;

/** Only read commands. An anchor identifies a receipt, never an offer or confirmation. */
public enum ReceiptLinks {
    TRADE("/trade history"), AUCTION("/ah history"), VAULT("/ashen guild vault history");

    private final String command;
    private final String[] prefix;

    ReceiptLinks(String command) {
        this.command = command;
        this.prefix = command.substring(command.indexOf(' ') + 1).split(" ");
    }

    public record Query(UUID exact, UUID before) {}

    public Query parse(String[] args) {
        int n = prefix.length;
        if (args.length < n || args.length > n + 2) throw new IllegalArgumentException();
        for (int i = 0; i < n; i++) {
            if (!prefix[i].equalsIgnoreCase(args[i])) throw new IllegalArgumentException();
        }
        if (args.length == n) return new Query(null, null);
        boolean older = args.length == n + 2;
        if (older && !"before".equalsIgnoreCase(args[n])) throw new IllegalArgumentException();
        String raw = args[args.length - 1];
        UUID id = UUID.fromString(raw);
        if (!id.toString().equalsIgnoreCase(raw)) throw new IllegalArgumentException();
        return older ? new Query(null, id) : new Query(id, null);
    }

    public Component controls(Query query, UUID next) {
        var bar = Component.text();
        if (query.before() != null) {
            bar.append(Component.text("[Mới nhất]", NamedTextColor.GOLD)
                    .clickEvent(ClickEvent.runCommand(command)));
            if (next != null) bar.append(Component.space());
        }
        if (next != null) {
            if (query.exact() != null || Objects.equals(query.before(), next))
                throw new IllegalArgumentException("Invalid page boundary");
            bar.append(Component.text(this == VAULT ? "[Xem phiếu cũ hơn]" : "[Xem giao dịch cũ hơn]", NamedTextColor.AQUA)
                    .clickEvent(ClickEvent.runCommand(command + " before " + next)));
        }
        return bar.build();
    }
}
