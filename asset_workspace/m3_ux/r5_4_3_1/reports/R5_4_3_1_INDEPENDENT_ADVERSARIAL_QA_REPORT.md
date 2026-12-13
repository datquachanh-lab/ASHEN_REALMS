# Independent adversarial QA

## Review scope

I inspected both revisions of the controller and ownership paths, the installed BetterModel bytecode, the executable fixtures, the raw console observations and original frame sequences. I built Java classes in a disposable directory, ran JUnit with assertions enabled and constructed an independent JAR. The sandbox operator controlled Paper and the client. I used read-only access to their evidence.

## Independent reproductions and corrections

| Challenge | Observation |
| --- | --- |
| Backend refusal, missing animation, exception after partial start | An inert historical driver could return a successful controller result with a ghost override. The corrected controller propagates BetterModel admission, distinguishes pending verification and preserves the previous valid override on refusal. Injected post-start and stop failures exercise the retryable safe state. |
| Duplicate burst, bogus clip and priority ties | Both skill and dash ignored 128 duplicates each without a deadline or generation change. The test oracle gives each of the 144 ordered pairs an explicit expected outcome based on independently declared tiers. |
| Same-name callbacks, synchronous stop, concurrent and late callbacks | The eight-worker barrier generated 128 arrivals, 127 duplicate rejections and one owner-thread completion. Synchronous play and stop tests exercise stale retirement. Disabling drops pending tickets and rejects later arrivals before updating counters. The callback path schedules no Bukkit task. |
| Duplicate NPC and disposal failure | A failed disposal keeps both indexes and permits another attempt. The live duplicate operation retained the original UUID and exact entity count. The actual creation transaction registers the new NPC before tracker initialization. |
| First tracker registration and external close | Disguise, animation, tick and stress paths call the common registration method after ownership checks. The 100-cycle installed BetterModel test invokes only backend close, checks immediate controller removal, and counts actual callbacks. Unit tests using explicit removal are a separate result. |
| Borrowed tracker and diagnostic leakage | Review identified an initial build that reported entity-requested armor on borrowed trackers. The correction publishes the entity request separately, records a successful per-tracker plan and reports unavailable borrowed state as UNKNOWN. A dedicated test builds mixed records. Each bone sample has a fresh local map. |
| Failure during tracker initialization or plugin disable | Initial code could discard ownership after a visibility or listener exception, or skip NPC persistence after a close exception. The corrected path closes the precise tracker on null/exception, retains failed disposal for scoped review, and attempts each teardown action independently. |
| Incomplete movement or missing command response | The runner originally accepted an unchanged generation without checking the rejection response. A negative control now requires REQUEST_REJECTED. The first full 5BBB run includes actual INPUT_FAILURE rows. Its world transition left a borrowed tracker and invalidated later test prerequisites. These raw attempts must remain distinguishable from subsequent corrections. |

## Artifact integrity

Independent rehashing matched all 435 monitored files and all three approved reference comparisons. The tracked historical asset tree has an empty diff against the reviewed commit. The R5.4.2 pack SHA-256 is 3C49E7768B70FD5683F360275C39CFD5DFDC2260F0FDAA2D4FFE02CB39B3153E. Eight matched views in `client_qa/fixtures_20261208T115506/R5431_VISUAL_NON_REGRESSION.jpg` preserve the character silhouette, face, hair and both helmet states. A client chat notification overlaps part of the upper-right screen, including the head area in a few views. Owner artistic acceptance remains pending.

See `per-gate-independent.json` for all 34 original requirements, their evidence and independent judgments. See `independent-execution/` for independent compilation commands, raw JUnit logs and the protection check.
