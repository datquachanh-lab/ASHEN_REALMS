---
name: minecraft-animation
description: Author clean blocky character and creature animations (idle, walk, run, attack, cast, dodge, wing/tail secondary motion) in Blender 5.3+ using layered Actions/channelbags.
license: MIT
compatibility: Blender 5.2 LTS / 5.3+, optional blender-mcp server.
metadata:
  author: ashen-realms
  version: "1.0.0"
---

# Minecraft Animation (ASHEN REALMS)

Use this skill when animating rigged Minecraft-style characters, bosses, or weapons in Blender 5.3+.

## Core Animation Principles (Blocky Soulslike RPG)
- **Readable Silhouettes**: Emphasize clear anticipation, crisp strike frames, and recovery frames suitable for ASHEN REALMS Soulslike combat readability.
- **Secondary Motion**: Animate `tail_*`, `wing_*`, `ear_*`, and cloak/tunic bones with 2–4 frame overlap/follow-through behind torso/head motion.
- **Loop Hygiene**: For `idle`, `walk`, `run`, and `wing_hover`, ensure first and last keyframes match exactly (`frame_start` == `frame_end`) with smooth cyclic tangents.
- **FPS & Timing**: Standard `24 fps` or `30 fps` (document chosen FPS explicitly).

## Blender 5.3 API Rules
- **Layered Actions**: In Blender 5.x, `action.fcurves` is removed. Always insert keyframes via `bone.keyframe_insert(data_path=..., frame=...)` or traverse `action.layers[*].strips[*].channelbags[*].fcurves`.
- **NLA & Naming**: Name actions cleanly (`anim_idle`, `anim_walk`, `anim_attack_light_01`, `anim_dodge_roll`) and stash/push to NLA only when preparing multi-clip export.

## Verification
- Inspect key poses at **Front**, **Side**, and **Back** angles to confirm zero limb-torso clipping and clean weapon-hand alignment.
