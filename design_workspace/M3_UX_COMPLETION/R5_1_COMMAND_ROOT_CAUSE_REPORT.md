# R5.1 BetterModel 2.2.0 Command Root-Cause Report

**Milestone:** M3-UX-S0 (Revision R5.1)  
**Author:** `r51-cmd-engineer`  
**Inspection Target:** `.runtime_sandbox/m3_ux_r5_bettermodel/plugins/BetterModel-2.2.0-paper.jar` (`kr.toxicity.model.bukkit.command.CommandsKt`)  
**Client Guide Audited:** `R5_BETTERMODEL_CLIENT_TEST_COMMANDS.txt`  
**Epistemic Classification:** `Measured` (direct `javap -c -p` bytecode disassembly, JAR inspection, and `.bbmodel`/pack ZIP inspection; no live server execution performed by this agent).

---

## 1. Executive Summary

Owner testing of `R5_BETTERMODEL_CLIENT_TEST_COMMANDS.txt` failed on `/bm test <player> human_male walk` with `No player found for input 'walk'`, and weapon `/give` commands failed to resolve custom models. Bytecode disassembly of `kr.toxicity.model.bukkit.command.CommandsKt` and inspection of the R5 resource pack ZIP (`ASHEN_REALMS_M3_UX_S0_R5_BETTERMODEL_PROTOTYPE_PACK.zip`) and `.bbmodel` files identified **four concrete root causes**:

1. **Swapped Argument Order in `/bm test`:** `CommandsKt.test` registers `<model> <animation> [player] [location]`, **not** `<player> <model> <animation>`. Passing `<player> human_male walk` caused Cloud's `StringParser` to consume `<player>` as `model` and `human_male` as `animation`, leaving `'walk'` to be parsed by `PlayerParser` — producing `No player found for input 'walk'`.
2. **No `/bm stop` Command Exists:** `CommandsKt` registers exactly 9 subcommands (`reload`, `spawn`, `test`, `disguise`, `undisguise`, `play`, `hide`, `show`, `version`). While `Tracker.stopAnimation(String)` exists in the Java API, it is not exposed as a command. Stop/reset is handled via `PLAY_ONCE` auto-close (`DummyTracker.close()` / `EntityTracker.close()`), `/bm undisguise [model]` for player disguises/limb animations, and `/kill` for spawned entities.
3. **Invalid Limb Animation in `/bm play steve idle`:** `plugins/BetterModel/players/steve.bbmodel` only defines `roll` (`once`, `0.66667s`); `idle` does not exist on `steve`.
4. **Singular vs. Plural Path & Non-Existent Weapon IDs in `/give`:** `R5_BETTERMODEL_CLIENT_TEST_COMMANDS.txt` lines 55–56 used `ashen:weapons/human_vanguard_broadsword_t1` and `ashen:weapons/human_vanguard_broadsword_t7`. The R5 pack uses singular `ashen:weapon/...`, and the actual Human Vanguard sword IDs are `ashen:weapon/human_vanguard_t1` and `ashen:weapon/human_vanguard_t7` (while `broadsword` belongs to `ashen:weapon/seraphim_vanguard_broadsword_t1` / `_t7`).

---

## 2. Bytecode Evidence (`CommandsKt`)

### 2.1 Root Command & Sender Mapping
From `CommandsKt.startBukkitCommand()`:
- **Root literal:** `"bettermodel"`, aliases `["bm", "model"]`, description `"All-related command."`
- **Command manager:** `LegacyPaperCommandManager` with Brigadier (`registerBrigadier()`, `setNativeNumberSuggestions(true)`) or async completions.
- **SenderMapper (`startBukkitCommand$lambda$0`):**
  - If `CommandSender instanceof org.bukkit.entity.Player` → wraps as `kr.toxicity.model.bukkit.audience.AudiencePlayer`.
  - Otherwise (Console, RCON, CommandBlock) → wraps as `kr.toxicity.model.bukkit.audience.AudienceSender`.

### 2.2 Complete Subcommand Matrix (All 9 Subcommands)

| Subcommand | Aliases | Sender Type Restriction | Console Usable? | Exact Argument Order & Parsers |
| :--- | :--- | :--- | :--- | :--- |
| `reload` | `re`, `rl` | `Audience` (none) | **Yes** | *(none)* |
| `spawn` | `s` | `AudiencePlayer` | **No** (Player-only) | `<model: String>` `[type: EntityType=HUSK]` `[scale: Double(0.0625..16.0)=1.0]` `[location: Location=playerLoc]` |
| `test` | `t` | `Audience` (none) | **Yes** (if `[player]` given) | `<model: String>` `<animation: String>` `[player: Player=sender]` `[location: Location=10_blocks_in_front]` |
| `disguise` | `d` | `AudiencePlayer` | **No** (Player-only) | `<model: String>` `[scaling: Boolean=true]` |
| `undisguise` | `ud` | `AudiencePlayer` | **No** (Player-only) | `[model: String]` |
| `play` | `p` | `AudiencePlayer` | **No** (Player-only) | `<limb: String>` `<animation: String>` `[loop_type: AnimationIterator$Type=PLAY_ONCE]` `[hide: Boolean=true]` |
| `hide` | *(none)* | `Audience` (none) | **Yes** | `<model: String>` `<player: Player>` `<entities: MultipleEntitySelector>` |
| `show` | *(none)* | `Audience` (none) | **Yes** | `<model: String>` `<player: Player>` `<entities: MultipleEntitySelector>` |
| `version` | `v` | `Audience` (none) | **Yes** | *(none)* |

### 2.3 Why `/bm test <player> human_male walk` Failed
In `startBukkitCommand$lambda$4$2` (builder for `test`):
```text
8:  ldc "model"       -> StringParser.stringParser(), MODEL_SUGGESTION -> .required(...)
19: ldc "animation"   -> StringParser.stringParser(), blockingStrings(...) -> .required(...)
36: ldc "player"      -> PlayerParser.playerParser() -> .optional(...)
44: ldc "location"    -> LocationParser.locationParser() -> .optional(...)
```
When the player ran `/bm test <player> human_male walk`:
1. `model` (`StringParser`, required) consumed `<player>`.
2. `animation` (`StringParser`, required) consumed `human_male`.
3. `player` (`PlayerParser`, optional) attempted to parse `walk` as an online player name → **Cloud threw `No player found for input 'walk'`**.

### 2.4 Console vs. In-Game Differences
- **Player-only (`senderType(AudiencePlayer.class)`):** `spawn`, `disguise`, `undisguise`, `play`. Running these from the server console fails Cloud's sender-type check because Console maps to `AudienceSender`, not `AudiencePlayer`.
- **Console + In-Game (`Audience`):** `reload`, `version`, `hide`, `show`, `test`.
  - For `test` from **Console**: `[player]` is effectively **required**; if omitted, `CommandsKt.test` checks `sender instanceof AudiencePlayer` (false for Console) and warns `"Unable to find target player."`.
  - For `test` **In-Game**: `[player]` is optional and defaults to the executing player; `[location]` defaults to 10 blocks in front of the player, rotated `+180°` yaw to face the player.

### 2.5 Exact Animation Stop / Reset Mechanism
- **`/bm test`:** Creates a `DummyTracker` at `[location]` (`ModelRenderer.create(PlatformLocation)`), spawns it for `[player]`, and calls `DummyTracker.animate(animation, AnimationModifier(0, 0, PLAY_ONCE), () -> dummyTracker.close())`. It **always** uses `PLAY_ONCE` and auto-closes/despawns the `DummyTracker` when the animation finishes.
- **`/bm play`:** Calls `ModelRenderer.getOrCreate(player, TrackerModifier.DEFAULT, ...)` and `EntityTracker.animate(animation, AnimationModifier(0, 0, loopType), () -> entityTracker.close())`.
  - Valid `loop_type` enum constants (`kr.toxicity.model.api.animation.AnimationIterator$Type`): `PLAY_ONCE` (default), `LOOP`, `HOLD_ON_LAST`.
  - If `PLAY_ONCE` is used, `EntityTracker.close()` runs automatically on completion.
  - If `LOOP` or `HOLD_ON_LAST` is used, there is **no `/bm stop` command** — stop/reset by running **`/bm undisguise`** (closes the entire `EntityTrackerRegistry` on the player) or **`/bm undisguise <limb>`** (closes the named `EntityTracker`).
- **`/bm disguise`:** Stop/reset via **`/bm undisguise`** (or `/bm undisguise <model>`).
- **`/bm spawn`:** Spawns a persistent Bukkit entity (default `EntityType.HUSK`). Remove/reset via **`/kill @e[type=!player,distance=..64]`**.

---

## 3. Verified Models, Animations & Item IDs

### 3.1 BetterModel `.bbmodel` Assets in `.runtime_sandbox/m3_ux_r5_bettermodel/plugins/BetterModel/`
- **Models (`models/*.bbmodel`):** `human_male`, `umbrakin_female`, `seraphim_male`, `human_vanguard_t1_armor`, `human_vanguard_t7_armor`, `human_male_vanguard_t1`, `human_male_vanguard_t7`, `umbrakin_female_vanguard_t1` (plus BetterModel sample models `blue_wizard`, `demon_knight`).
  - All 8 ASHEN REALMS models share the exact 12 animations: `idle` (`loop`), `walk` (`loop`), `run` (`loop`), `jump` (`hold`), `fall` (`loop`), `landing` (`once`), `sneak` (`loop`), `turn` (`once`), `equip_interact` (`once`), `rpg_skill` (`once`), `dash` (`once`), `defeat` (`hold`).
- **Player Limbs (`players/*.bbmodel`):** `steve` (only defines `roll` [`once`, `0.66667s`]).

### 3.2 Weapon & Armor `minecraft:item_model` IDs in `ASHEN_REALMS_M3_UX_S0_R5_BETTERMODEL_PROTOTYPE_PACK.zip`
- **Weapons (`assets/ashen/items/weapon/*.json`):**
  - `ashen:weapon/human_vanguard_t1`
  - `ashen:weapon/human_vanguard_t7`
  - `ashen:weapon/human_vanguard_warhammer_t1`
  - `ashen:weapon/seraphim_vanguard_broadsword_t1`
  - `ashen:weapon/seraphim_vanguard_broadsword_t7`
  - `ashen:weapon/drakari_arcanist_t1`
  - `ashen:weapon/dwarf_vanguard_t1`
  - `ashen:weapon/high_elf_ranger_t1`
  - `ashen:weapon/umbrakin_warden_t1`
- **Armor Items (`assets/ashen/items/armor/*.json`):**
  - `ashen:armor/human_vanguard_t1_helmet`, `_chestplate`, `_leggings`, `_boots`
  - `ashen:armor/human_vanguard_t7_helmet`, `_chestplate`, `_leggings`, `_boots`

---

## 4. Exact Verified Command Syntax Reference (In-Game)

- **Plugin & Reload:** `/bm version`, `/bm reload`
- **Animations (`idle`, `walk`, `run`, `jump`, `rpg_skill`, `dash`, `equip_interact`):**
  - `/bm test human_male idle`
  - `/bm test human_male walk`
  - `/bm test human_male run`
  - `/bm test human_male jump`
  - `/bm test human_male rpg_skill`
  - `/bm test human_male dash`
  - `/bm test human_male equip_interact`
  - `/bm test human_male_vanguard_t7 rpg_skill`
  - `/bm test umbrakin_female_vanguard_t1 walk`
- **Stop / Reset:**
  - `/bm test`: auto-closes after 1 cycle (`PLAY_ONCE`).
  - `/bm undisguise` (or `/bm undisguise <model>`): stops disguise or looping `/bm play` animation.
  - `/kill @e[type=!player,distance=..64]`: removes spawned model entities.
- **Disguise / Undisguise:**
  - `/bm disguise human_male_vanguard_t7`
  - `/bm disguise umbrakin_female_vanguard_t1`
  - `/bm undisguise`
- **Spawn:**
  - `/bm spawn human_male`
  - `/bm spawn human_male armor_stand 1.0` (custom `EntityType` + scale)
- **Armor & Weapons (`/give`):**
  - `/give @s minecraft:iron_sword[minecraft:item_model="ashen:weapon/human_vanguard_t1"]`
  - `/give @s minecraft:iron_sword[minecraft:item_model="ashen:weapon/human_vanguard_t7"]`
  - `/give @s minecraft:leather_helmet[minecraft:item_model="ashen:armor/human_vanguard_t1_helmet"]`
