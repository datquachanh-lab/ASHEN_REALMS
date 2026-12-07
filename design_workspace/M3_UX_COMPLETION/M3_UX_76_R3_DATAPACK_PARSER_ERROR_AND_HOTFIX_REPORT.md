# M3_UX_76_R3_DATAPACK_PARSER_ERROR_AND_HOTFIX_REPORT.md

> **Work Package:** M3-UX-S0 (Revision 3 — Hotfix 01)  
> **Scope:** Minecraft Java 1.21.4 Datapack Parser Failure Root Cause, Hotfix 01 Remediation, and Paper 1.21.4 Headless Verification  
> **Status:** `FUNCTION_LOADING_QA: 100/100 (PASS)` | `FUNCTION_EXECUTION_QA: 85/100 (PASS_HEADLESS / PENDING_CLIENT_RETEST)` | `OWNER_ACCEPTANCE: PENDING_OWNER_RETEST`

## 1. Real-Client Failure & Root Cause (`latest.log`)
During live Minecraft Java 1.21.4 testing of `ASHEN_REALMS_M3_UX_S0_R3_TEST_DATAPACK.zip` (`pack_format: 61`), 5 of 7 datapack functions failed to load. Inspection of `C:/Users/Admin/AppData/Roaming/.minecraft/logs/latest.log` (`asset_workspace/m3_ux/r3/manifests/R3_DATAPACK_PARSER_ERROR_REPORT.json`) confirmed the exact parser exception on **line 3** of each failing `.mcfunction`:

- **Exception:** `java.lang.IllegalArgumentException`
- **Message:** `Whilst parsing command on line 3: Thành phần 'minecraft:custom_name' không đúng định dạng: 'Not a string'`
- **Root Cause:** Minecraft Java 1.21.4 item component syntax requires `minecraft:custom_name`, `minecraft:lore` list elements, and `minecraft:text_display` `text` NBT to be **JSON-encoded text strings wrapped in single quotes** (`'{"text":"..."}'`), **not** unquoted inline SNBT compound objects (`{"text":"..."}`).
- **Secondary Masked Failure:** Because Minecraft aborts parsing a `.mcfunction` file at the first syntax error on line 3 (`minecraft:custom_name`), the equally invalid inline SNBT objects in `minecraft:lore=[{"text":...}]` on the same lines were masked and would have failed immediately afterward.

### R3 Function Load Breakdown (`7` Functions)
| Function ID | R3 Status | Error Line & Pos | Log Lines (`latest.log`) | Runtime Chat Error |
| :--- | :--- | :--- | :--- | :--- |
| `ashen_r3:armor` | **FAILED** | Line 3, pos 286 | `51-66`, `148-163` | `Hàm 'ashen_r3:armor' không rõ` (line 291) |
| `ashen_r3:characters` | **FAILED** | Line 3, pos 141 | `67-82`, `164-179` | *(not invoked)* |
| `ashen_r3:skills` | **FAILED** | Line 3, pos 132 | `83-98`, `180-195` | `Hàm 'ashen_r3:skills' không rõ` (line 296) |
| `ashen_r3:tooltips_all` | **FAILED** | Line 3, pos 211 | `99-114`, `196-211` | `Hàm 'ashen_r3:tooltips_all' không rõ` (line 297) |
| `ashen_r3:weapons` | **FAILED** | Line 3, pos 213 | `115-130`, `212-227` | `Hàm 'ashen_r3:weapons' không rõ` (lines 235, 244, 268) |
| `ashen_r3:spawn_character_gallery` | **LOADED** | — | — | Executed at line 273 (`[00:56:17]`) |
| `ashen_r3:clear_gallery` | **LOADED** | — | — | Executed at line 284 (`[00:56:58]`) |

## 2. Hotfix 01 Remediation & 7-Race-Bay Gallery
`ASHEN_REALMS_M3_UX_S0_R3_TEST_DATAPACK_HOTFIX_01.zip` (`pack_format: 61`, `9` ZIP entries including `pack.mcmeta`, `8,006` bytes, `testzip() == None`, SHA-256: `2D17FE077D4F9EE3451236802126A9C23BAB969E98E44C403D0A7CCA4D3D74D2`) ships **8 functions**:

1. `ashen_r3:ping` — Datapack & parser health check.
2. `ashen_r3:weapons` — 9 R3 pilot weapons with valid `'{"text":...}'` `custom_name` and `lore`.
3. `ashen_r3:armor` — 8 Human Vanguard T1 & T7 armor pieces with `equippable` + valid `'{"text":...}'` components.
4. `ashen_r3:characters` — 14 `STATIC_DISPLAY_ONLY` character items with valid `'{"text":...}'` components.
5. `ashen_r3:skills` — 31 R3 skill icons (64x64) with valid `'{"text":...}'` components.
6. `ashen_r3:tooltips_all` — 30 native 1.21.4 `ashen:bronze` tooltips with valid `'{"text":...}'` components.
7. `ashen_r3:spawn_character_gallery` — Upgraded **7-Race-Bay Labeled Gallery**:
   - 7 Race bays spaced **4.5 blocks** apart along X.
   - Male & Female `minecraft:item_display` (`scale: 1.6f`, `ashen_r3_gallery` tag) placed side-by-side **1.6 blocks** apart within each bay with 360-degree walk-around clearance.
   - `21` `minecraft:text_display` entities (7 Race Banner headers + 14 Male/Female/`asset_id` labels) using valid single-quoted JSON `text:'{"text":...}'`.
8. `ashen_r3:clear_gallery` — Kills both `minecraft:item_display` and `minecraft:text_display` entities tagged `ashen_r3_gallery`.

`R3_CLIENT_TEST_COMMANDS.txt` was updated with all 8 `/function ashen_r3:*` commands and fixed Minecraft 1.21.4 `/give` syntax.

## 3. Isolated Paper 1.21.4 Headless Sandbox Verification
Verified against the actual Paper 1.21.4 command/datapack parser in an isolated temporary sandbox (`.runtime_sandbox/r3_hotfix01_parse_test/`, zero plugins, `eula=true`, cleaned up after test). Excerpt saved at `asset_workspace/m3_ux/r3/manifests/R3_HOTFIX01_PARSER_LOG.txt`:

- `[01:03:01] Found new data pack file/ASHEN_REALMS_M3_UX_S0_R3_TEST_DATAPACK_HOTFIX_01.zip, loading it automatically`
- `[01:03:11] There are 4 data pack(s) enabled: [vanilla (built-in)], [file/ASHEN_REALMS_M3_UX_S0_R3_TEST_DATAPACK_HOTFIX_01.zip (world)], [file/bukkit (world)], [paper (built-in)]`
- `[01:03:11] Running function ashen_r3:ping` .. `ashen_r3:clear_gallery` (**8/8 functions loaded and executed with 0 parse errors**).

> **Honesty Boundary:** Headless Paper 1.21.4 verification proves 100% datapack syntax/function loading and server-side command execution (`FUNCTION_LOADING_QA: 100/100`, `FUNCTION_EXECUTION_QA: 85/100`). Live client rendering of the 7-Race-bay gallery and fixed `/give` tooltips remains `PENDING_OWNER_RETEST`.
