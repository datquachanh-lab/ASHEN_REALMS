# Real-client QA

Locomotion runner outcomes for the staged JAR 26EBEB84831FCAD2CEAA8A78E52136D281E541FA2AB8A9981A98B8487EA175B1 — 22 PASS.

| Case | Scenario | Runner result | Evidence or failure |
| --- | --- | --- | --- |
| A06-01 | Idle → W walk → Idle. | PASS | client_qa/run_20261208T120038/A06-01/result.json  |
| A06-02 | A strafe. | PASS | client_qa/run_20261208T120038/A06-02/result.json  |
| A06-03 | D strafe. | PASS | client_qa/run_20261208T120038/A06-03/result.json  |
| A06-04 | S backward walk. | PASS | client_qa/run_20261208T120038/A06-04/result.json  |
| A06-05 | Walk → Sprint → Walk. | PASS | client_qa/run_20261208T120038/A06-05/result.json  |
| A06-06 | Sprint → Idle. | PASS | client_qa/run_20261208T120038/A06-06/result.json  |
| A06-07 | Jump → Fall → Landing → Idle. | PASS | client_qa/run_20261208T120038/A06-07/result.json  |
| A06-08 | Jump while moving → Fall → Landing → Walk. | PASS | client_qa/run_20261208T120038/A06-08/result.json  |
| A06-09 | Stationary Sneak. | PASS | client_qa/run_20261208T120038/A06-09/result.json  |
| A06-10 | Sneak while moving with confirmed displacement. | PASS | client_qa/run_20261208T120038/A06-10/result.json  |
| A06-11 | Sneak → Walk. | PASS | client_qa/run_20261208T120038/A06-11/result.json  |
| A06-12 | Turn in place with verified yaw changes. | PASS | client_qa/run_20261208T120038/A06-12/result.json  |
| A06-13 | RPG Skill while actually walking. | PASS | client_qa/run_20261208T120038/A06-13/result.json  |
| A06-14 | RPG Skill while actually sprinting. | PASS | client_qa/run_20261208T120038/A06-14/result.json  |
| A06-15 | Skill completion while movement continues. | PASS | client_qa/run_20261208T120038/A06-15/result.json  |
| A06-16 | Dash animation while moving. | PASS | client_qa/run_20261208T120038/A06-16/result.json  |
| A06-17 | Equipment interaction while moving. | PASS | client_qa/run_20261208T120038/A06-17/result.json  |
| A06-18 | Defeat while locomotion input continues. | PASS | client_qa/run_20261208T120038/A06-18/result.json  |
| A06-19 | Explicitly stop Defeat and restore appropriate locomotion. | PASS | client_qa/run_20261208T120038/A06-19/result.json  |
| A06-20 | Tracker replacement while moving. | PASS | client_qa/run_20261208T120038/A06-20/result.json  |
| A06-21 | Teleport does not cause false sustained Walk or Run. | PASS | client_qa/run_20261208T120038/A06-21/result.json  |
| A06-22 | World transition does not preserve stale motion state. | PASS | client_qa/run_20261208T120038/A06-22/result.json  |
| RES01-T03 | Equip Interaction while idle. | PASS | client_qa/run_20261208T120038/RES01-T03/result.json  |
| RES01-T08 | Invalid animation request does not corrupt current playback. | PASS | client_qa/run_20261208T120038/RES01-T08/result.json  |
| RES02-T01 | Duplicate active RPG Skill. | PASS | client_qa/run_20261208T120038/RES02-T01/result.json  |

The original per-case result includes preconditions, actions, expected transitions, phase assertions and all attempts. Adjacent JSONL includes player coordinates, yaw, grounded state, vertical velocity, sprint, sneak, controller generations, per-bone transforms, clips and iterators. Frame paths and observation timestamps share each phase index.

| Additional runtime fixture | Recorded verdict | Evidence |
| --- | --- | --- |
| CAMERA_COMPOSITION | PASS | client_qa/fixtures_20261208T120017/CAMERA_COMPOSITION.json |
| RES04-T02_T03_T10_T11 | PASS | client_qa/fixtures_20261208T120017/RES04-T02_T03_T10_T11.json |
| RES05-AUTOMATIC_STRESS | PASS | client_qa/fixtures_20261208T120017/RES05-AUTOMATIC_STRESS.json |
| RES06-ENTITY_CLEANUP | PASS | client_qa/fixtures_20261208T120017/RES06-ENTITY_CLEANUP.json |
| RES06-SHARED_REGISTRY | PASS | client_qa/shared_20261208T120024/results.json |
| VIS_BACK_HAIR | PASS | client_qa/fixtures_20261208T120017/VIS_BACK_HAIR.json |
| VIS_FRONT_FACE | PASS | client_qa/fixtures_20261208T120017/VIS_FRONT_FACE.json |
| VIS_FULLBODY_FRONT | PASS | client_qa/fixtures_20261208T120017/VIS_FULLBODY_FRONT.json |
| VIS_HELMET_REMOVED | PASS | client_qa/fixtures_20261208T120017/VIS_HELMET_REMOVED.json |
| VIS_HELMET_T1_FRONT | PASS | client_qa/fixtures_20261208T120017/VIS_HELMET_T1_FRONT.json |
| VIS_HELMET_T7_FRONT | PASS | client_qa/fixtures_20261208T120017/VIS_HELMET_T7_FRONT.json |
| VIS_RIGHT_SIDE | PASS | client_qa/fixtures_20261208T120017/VIS_RIGHT_SIDE.json |
| VIS_THREE_QUARTER_FACE | PASS | client_qa/fixtures_20261208T120017/VIS_THREE_QUARTER_FACE.json |
| RES07-T08 | PASS | client_qa/lifecycle_20261208T120007/results.json |
| RES06-T07_RES07-T09 | PASS | client_qa/lifecycle_20261208T120007/results.json |
| RES05-T08 | PASS | client_qa/lifecycle_20261208T120007/results.json |
| RES05-T10 | PASS | client_qa/lifecycle_20261208T120007/results.json |
| RES05-T04_T05 | PASS | client_qa/lifecycle_20261208T120007/results.json |
| RES05-T12 | PASS | client_qa/lifecycle_20261208T120007/results.json |
| RES05-T11 | PASS | client_qa/rejoin_20261208T120028/result.json |

Independent frame and assertion review appears in reports/R5_4_3_1_INDEPENDENT_ADVERSARIAL_QA_REPORT.md. A single-client run establishes no second-viewer synchronization result.
