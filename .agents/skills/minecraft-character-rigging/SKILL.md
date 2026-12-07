---
name: minecraft-character-rigging
description: Rig blocky Minecraft characters (male/female) and fantasy attachments (ears, horns, tails, wings) in Blender 5.3+ with clean pivot points, bone collections, and zero mesh tearing.
license: MIT
compatibility: Blender 5.2 LTS / 5.3+, optional blender-mcp server.
metadata:
  author: ashen-realms
  version: "1.0.0"
---

# Minecraft Character Rigging (ASHEN REALMS)

Use this skill to rig humanoid and creature block models in Blender 5.3+.

## Armature Hierarchy & Pivots
- **Root Bone**: `root` at `(0, 0, 0)` on the ground plane (`Z = 0`).
- **Core Hierarchy**:
  - `root` → `pelvis` / `torso_lower` → `torso_upper` → `neck` → `head`
  - `torso_upper` → `arm_upper.L/.R` → `arm_lower.L/.R` (pivot at shoulder top `Z ≈ 22–24 px` and elbow `Z ≈ 18 px` if bent limbs are enabled)
  - `pelvis` → `leg_upper.L/.R` → `leg_lower.L/.R` (pivot at hip `Z = 12 px`)
- **Attachment Bones**:
  - `head` → `ear.L`, `ear.R`, `horn.L`, `horn.R`
  - `pelvis` → `tail_01` → `tail_02` → `tail_03`
  - `torso_upper` → `wing_root.L/.R` → `wing_mid.L/.R` → `wing_tip.L/.R`
- **Weapon / Shield Sockets**: `hand_socket.L`, `hand_socket.R`, `back_socket` as child bones/empties.

## Blender 5.3 API Rules
- **Bone Collections**: Use `armature.collections` (Blender 4.0+/5.x). Never use removed `bone.layers`.
- **Rigid Block Skinning**: Assign `1.0` weight per rigid block part to its owning vertex group (`ob.vertex_groups`) so blocky limbs rotate cleanly without rubber-hose stretching, unless a deliberate 2-segment bend is modeled.
- **Symmetry & Constraints**: Keep bone roll consistent (`X` or `Z` forward), enforce `Limit Rotation` on tails/wings/ears to prevent self-intersection.

## Verification
- Test extreme poses (walk stride, sword swing, wing flap, head turn) and inspect **Front**, **Side**, and **Back** views for clipping or floating parts.
