# R5.2 Custom 3D Hair Geometry Reconstruction Report

**Target:** Replace flat wood-plank/checkerboard slabs with reference-specific, Minecraft-compatible 3D voxel hair sculpted individually per pilot in Blender.

---

## 1. Anti-Patterns Eliminated
- Zero flat top slabs (`hair_top`) or flat back sheets (`hair_back`).
- Zero `(cx*7 + cy*13)%5` procedural checkerboard or horizontal barcode stripes.
- Zero identical rectangular hanging strips.
- Zero bare flesh-colored head sides (`east`/`west` now painted + covered by sculpted temple/side hair).

---

## 2. Individual Pilot Hair Sculpting & Bone Hierarchy (Helmet-Ready)

Every pilot places 3D hair into three clean child bones under `head` so BetterModel `TogglePart` can tuck upper crown hair under helmets while preserving lower hair/braids/ponytail:
- `hair_crown`: Upper cap & top volume (tucked OFF when helmet equipped).
- `hair_fringe`: Forehead bangs & temple framing (tucked/adjusted for helmets).
- `hair_lower`: Nape hair, ponytail, or front braids (remains cleanly visible beneath T1 & T7 helmets!).

### A. `human_male` (`Human-Male.webp`)
- **Crown:** Multi-stepped swept dark-brown crown (`3` layered volume tiers with asymmetric part).
- **Fringe & Temples:** Stepped forehead bangs + tapered sideburns framing ears.
- **Back:** Tapered layered nape hair stepping cleanly above the collar.

### B. `human_female` (`Human-Female.webp`)
- **Crown:** Rounded layered chestnut crown with soft side volume.
- **Fringe & Framing:** Stepped parted bangs + two sculpted cheek-to-shoulder side locks.
- **Iconic Ponytail (`hair_lower`):** High-mounted **3D ponytail** with dark-blue/gold hairband and 3-tier cascading tail.

### C. `dwarf_female` (`Dwarf-Female.webp`)
- **Crown:** Center-parted voluminous ginger/copper wavy crown.
- **Iconic Front Braids (`hair_lower`):** **Two thick stepped 3D copper braids** draping forward over both shoulders/chest with gold-iron braid clasps (angled/offset cleanly to avoid shoulder pauldron clipping).
- **Back:** Full wavy copper back locks stepping down to upper back.
