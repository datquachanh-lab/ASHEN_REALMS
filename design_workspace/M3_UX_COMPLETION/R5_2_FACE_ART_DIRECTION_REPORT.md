# R5.2 Face Art Direction Report (Minecraft Skin First)

**Research Provenance:** Public Minecraft skinning & Blockbench voxel character guides (Blockbench official workflow, Minecraft 8×8 head UV layout, hue-shifted pixel-cluster shading — no third-party textures copied).

---

## 1. Core Principles

1. **Minecraft-Native Pixel Readability:**
   - Standard Minecraft head is `8×8×8` units; faces read best when built with intentional pixel clusters (either authentic `8×8` or coherent `16×16` clusters with zero noisy dithering or semi-realistic noses/lips).
   - **Hue-Shifting:** Shadows shift slightly warmer/redder (skin) or deeper plum/umber (hair/brows) rather than muddy gray/black.
   - **Top-Down Light & Hair Contact Shadow:** 1-unit ambient-occlusion shadow directly beneath bangs/fringe.
2. **Dedicated Side & Back Head Painting (`east`, `west`, `south`, `up`):**
   - Never leave head sides bare `UV_SKIN`. Paint sideburn contours, ear/temple skin cutouts, and full hair coverage wrapping seamlessly into the 3D hair geometry.
3. **Individual Identity Preservation (3 Pilots):**
   - **`human_male`:** Warm tanned skin (`#C88A60`), determined chestnut-brown eyes, clean dark-brown brows, subtle nose/jaw shading, composed expression.
   - **`human_female`:** Fairer warm-peach skin (`#E2AE88`), expressive dark-plum/chestnut eyes framed by soft bangs & side locks, delicate lash/cheek tint, gentle confident expression.
   - **`dwarf_female`:** Warm fair-rosy skin (`#DFAC8A`) with signature **rosy cheek blush**, bright friendly **amber-hazel/blue-warm eyes** matching `Dwarf-Female.webp` (let's match her warm brown/amber eyes + rosy cheeks + cheerful smile directly from `Dwarf-Female.webp`!), and ginger hairline framing.

---

## 2. Three Legitimate Execution Candidates per Pilot

- **Candidate A (`classic_8x8`):** Authentic `8×8` Minecraft skin density (bold 2×2 eyes, crisp 1px brows/blush/mouth) + clean integer-grid 3D hair.
- **Candidate B (`coherent_16x16`):** Hand-authored `16×16` pixel art using coherent 2×2/3×3 clusters and deliberate 1px eye-shine/lash/blush accents + stepped 0.5px 3D hair.
- **Candidate C (`8x8_plus_overlay`):** Authentic `8×8` base head + transparent outer `±4.35px` Minecraft overlay shell (bangs/sideburns/framing) + sculpted 3D hair.
