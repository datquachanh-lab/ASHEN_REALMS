# Scoped cleanup

BetterModel 2.2.0 supports multiple trackers keyed by name on one entity. Its registry-wide close method explicitly iterates and closes every member. Its tracker close method targets an individual tracker. Both implementations are captured in `source_audit/tracker-bytecode.txt`.

| Category | Authority |
| --- | --- |
| OWNED_ENTITY | The harness registered a newly spawned NPC by normalized tag and UUID. Its complete registry and entity can be removed together. |
| OWNED_TRACKER | The harness created this exact tracker object on a player or an owned NPC. Player undisguise and shutdown close only authorized tracker identities. |
| BORROWED_OR_OBSERVED_TRACKER | A tracker attached to the QA target with no matching identity grant can be inspected through diagnostics. Equipment, hidehead, selfhide, animation and locomotion loops skip it. |
| ADVERSARIAL_TEST_FIXTURE | The fixture map permits read-only diagnostics and explicit removal by its own tag. Normal cleanup leaves it in place. |
| UNRELATED_EXTERNAL_RESOURCE | No targeting or cleanup grant exists. A registry or entity UUID by itself confers no authority. |

The isolated tester's known name resolves to its online UUID. Other mutation targets must be registered owned NPCs. Console commands may infer the sandbox player only when exactly one player is online. The `r5exec` wrapper is limited to the two sandbox models and scoped disguise operations. It reproduces the installed BetterModel disguise method's default modifier and entity scaler. An existing unrelated tracker with the requested name causes refusal.

Failed removals preserve ownership for a later retry. If Bukkit cannot resolve an entity, cleanup retains its record. The wrapper bypasses BetterModel's whole-registry default for undisguise and closes only its own player tracker instances. Shared-registry live behavior requires a fixture with two separately identified trackers. See the final real-client report and ownership stress manifest for executed cases and limits.
