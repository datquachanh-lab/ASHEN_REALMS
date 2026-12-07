# ASHEN REALMS — R5.4 Custom 3D Hair Geometry Report (Phase 3 & Phase 6)

- **Authority:** `OWNER_APPROVED_HUMAN_MALE_HEAD_REFERENCE.png` (`REF_FRONT`, `REF_THREE_QUARTER`, `REF_SIDE`, `REF_BACK_HAIR`).
- **Total Hair Clusters:** `43` meaningful Minecraft-compatible cuboids grouped into `5` BetterModel child bones under `head`:
  - `hair_crown` (`8` clusters): High stepped & tilted crown ridges rising to `z = 35.65` (`+3.65 MC-px` above skull), matching `REF_FRONT` and `REF_THREE_QUARTER`.
  - `hair_fringe` (`8` clusters): Signature center-right swept lock (`fringe_hero_sweep` + `fringe_hero_tip`), 3-tier asymmetric viewer-left cascade (`fringe_r_{inner,mid,outer}`), and viewer-right open forehead notch + temple arch (`fringe_l_{notch_arch,temple_step,outer_drop}`). Adjusted during pre-export QA so `z0 >= 29.05` clears both determined eyebrows cleanly.
  - `hair_side_r` & `hair_side_l` (`7` clusters each = `14`): 2-tier stepped sideburn framing the 3D ear, split forward/aft upper sweep ridges, mid sweep, behind-ear wrap, and rear flare tuft.
  - `hair_back` (`13` clusters): Base occiput cover + 3 upper crown-to-back sweeps + 5 staggered mid-depth cascading lock columns + 4 tapered asymmetric nape locks (`z = 23.65..27.45`), `0%` exposed scalp.
- **Anti-Failure Check:** Zero flat rectangular hair caps, zero wooden-plank stripes, zero barcode noise.
