package com.ashenrealms.rpg.listeners;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/** Command syntax only. Never suggest a confirmation token, amount or price. */
final class MarketSuggestions {
    private MarketSuggestions() {}
    private static final List<String> ASSETS = assets();

    private static List<String> assets() {
        List<String> codes = new ArrayList<>();
        codes.add("gold");
        for (int i = 1; i <= 7; i++) codes.add("stone_t" + i);
        for (int i = 1; i <= 14; i++) codes.add(String.format(Locale.ROOT, "mat_floor_%02d", i));
        for(int floor=1;floor<=7;floor++){
            codes.add("chest_"+floor);
            for(int slot=1;slot<=4;slot++){
                codes.add("summon_"+floor+"_"+slot);
                codes.add("key_"+floor+"_"+slot);
            }
        }
        return List.copyOf(codes);
    }

    private static List<String> filter(List<String> choices, String prefix) {
        return choices.stream().filter(s->!prefix.isEmpty() || !com.ashenrealms.rpg.world.valthera.BossFragments.tradable(s)).filter(s -> s.regionMatches(true, 0, prefix, 0, prefix.length())).toList();
    }

    static List<String> auction(String[] args) {
        if (args.length == 1)
            return filter(List.of("wallet", "find", "sell", "mine", "page", "history"), args[0]);
        if (args.length != 2) return List.of();
        return switch (args[0].toLowerCase(Locale.ROOT)) {
            case "wallet" -> filter(java.util.stream.IntStream.rangeClosed(1,14).mapToObj(Integer::toString).toList(), args[1]);
            case "find" -> {
                var choices=new ArrayList<>(List.of("t1","t2","t3","t4","t5","t6","t7"));
                choices.addAll(ASSETS.subList(1,ASSETS.size()));
                yield filter(choices,args[1]);
            }
            case "sell" -> filter(ASSETS.subList(1, ASSETS.size()), args[1]);
            default -> List.of();
        };
    }

    static List<String> trade(String[] args, List<String> nearby) {
        if (args.length == 1) {
            var choices = new ArrayList<>(List.of("history", "cancel"));
            nearby.stream().filter(n -> !n.equalsIgnoreCase("history") && !n.equalsIgnoreCase("cancel") && !n.equalsIgnoreCase("confirm"))
                    .sorted(String.CASE_INSENSITIVE_ORDER).forEach(choices::add);
            return filter(choices, args[0]);
        }
        if (args.length != 2 && args.length != 4) return List.of();
        if (args[0].equalsIgnoreCase("history") || args[0].equalsIgnoreCase("cancel")
                || args[0].equalsIgnoreCase("confirm")) return List.of();
        if (args.length == 2) return filter(ASSETS, args[1]);
        if (!ASSETS.contains(args[1]) || !args[2].matches("[1-9][0-9]{0,5}")) return List.of();
        return filter(ASSETS, args[3]).stream().filter(code -> !code.equals(args[1])).toList();
    }
}
