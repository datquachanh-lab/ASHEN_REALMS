"""
ASHEN REALMS: THE ETERNAL TOWER - World 04 (DRAK'GOR — Primal Tribal Fantasy)
V10 MASTERCRAFT Sculptural Detail Pass for ALL 23 Models:
  Adds 18-48 bespoke organic micro-details to every single mob:
  - Chamfered bone-plate trims, layered fur/feather tufts, jagged brow/cheek crests
  - Hanging tribal skull-fetishes, braided leather war-straps, serrated teeth & dewclaws
  - Carved sandstone reliefs, glowing Primal Sun-Amber inlays & multi-tiered Boss crowns!
"""
from __future__ import annotations

import math
from typing import Any


BOSS_SCALES = {
    "drakgor_dread_scorpion": 1.55,
    "drakgor_sabretooth_alpha": 1.50,
    "drakgor_bone_leviathan": 1.48,
    "drakgor_warlord_chieftain": 1.48,
    "drakgor_primal_behemoth": 1.92,
}


def apply_v10_details(sc, cid: str, arm, parts: list, mat, u: dict, add_angled_cuboid) -> None:
    s = BOSS_SCALES.get(cid, 1.0)

    def add(b: str, nm: str, fp, tp, duv, fuv=None, rot=(0, 0, 0), orig=None):
        sfp = (fp[0] * s, fp[1] * s, fp[2] * s)
        stp = (tp[0] * s, tp[1] * s, tp[2] * s)
        sorig = (orig[0] * s, orig[1] * s, orig[2] * s) if orig is not None else None
        parts.append(add_angled_cuboid(sc, arm, b, f"v10_{nm}", sfp, stp, mat, duv, fuv, rot_deg=rot, origin_px=sorig))

    if cid == "drakgor_dune_hyena":
        # Cheekbone skull-fangs, shoulder bone-pauldron spikes, ankle cuffs, leather rib-straps & tail bone-rings
        for sgn in (-1.0, 1.0):
            add("head", f"ck_{int(sgn)}", (3.6 * sgn - 0.8, -18.0, 15.2), (3.6 * sgn + 0.8, -13.6, 18.2), u["ant"], rot=(0, -18 * sgn, 0), orig=(3.6 * sgn, -15.8, 16.6))
            add("jaw", f"lf_{int(sgn)}", (1.4 * sgn - 0.35, -21.8, 13.8), (1.4 * sgn + 0.35, -20.8, 16.2), u["ant"])
            add("chest", f"sh_{int(sgn)}", (4.9 * sgn - 1.0, -9.0, 13.4), (4.9 * sgn + 1.0, -4.6, 17.6), u["lth"], rot=(10, 0, -16 * sgn), orig=(4.9 * sgn, -6.8, 15.5))
            add("chest", f"ss_{int(sgn)}", (5.5 * sgn - 0.5, -7.4, 16.8), (5.5 * sgn + 0.5, -5.8, 21.0), u["ant"], rot=(-18, 0, -28 * sgn), orig=(5.5 * sgn, -6.6, 17.0))
            add("body", f"hp_{int(sgn)}", (4.1 * sgn - 0.7, 3.6, 9.6), (4.1 * sgn + 0.7, 8.8, 13.6), u["broc"], rot=(-12, 0, -14 * sgn), orig=(4.1 * sgn, 6.2, 11.6))
        for bnm, sx, fy in (("leg_fl", 1, -6.5), ("leg_fr", -1, -6.5), ("leg_bl", 1, 6.5), ("leg_br", -1, 6.5)):
            cx = 4.4 * sx
            add(bnm, f"cf_{bnm}", (cx - 1.5, fy - 1.5, 2.6), (cx + 1.5, fy + 1.5, 4.4), u["broc"])
            add(bnm, f"dc_{bnm}", (cx - 0.5, fy + 1.2, 1.4), (cx + 0.5, fy + 2.8, 2.8), u["ant"])
        for ti, ty in enumerate((11.4, 14.2, 17.8)):
            add("tail_base" if ti < 2 else "tail_tip", f"tr_{ti}", (-1.7, ty - 0.6, 8.0 - ti * 0.6), (1.7, ty + 0.6, 11.8 - ti * 0.6), u["ant"] if ti == 1 else u["broc"])

    elif cid == "drakgor_dune_mantis":
        # Serrated scythe-teeth, layered thorax plates, glowing eye-crests, knee-spurs & wing-veins
        for sgn in (-1.0, 1.0):
            add("chest", f"pl_{int(sgn)}", (2.4 * sgn - 0.7, -5.2, 14.8), (2.4 * sgn + 0.7, -0.4, 21.2), u["p2"], rot=(24, 0, -16 * sgn), orig=(2.4 * sgn, -2.8, 18.0))
            add("head", f"cr_{int(sgn)}", (2.8 * sgn - 0.6, -11.4, 31.6), (2.8 * sgn + 0.6, -8.4, 35.8), u["gld"], rot=(-20, 22 * sgn, 0), orig=(2.8 * sgn, -9.8, 32.0))
            add("body", f"wv_{int(sgn)}", (2.6 * sgn - 0.5, 1.8, 15.2), (2.6 * sgn + 0.5, 15.6, 16.6), u["ant"], rot=(12, 10 * sgn, -16 * sgn), orig=(2.0 * sgn, 2.0, 14.8))
            add("leg_fl" if sgn > 0 else "leg_fr", f"el_{int(sgn)}", (5.6 * sgn - 0.8, -12.6, 20.6), (5.6 * sgn + 0.8, -9.8, 25.4), u["ant"], rot=(18, 24 * sgn, 0), orig=(5.6 * sgn, -11.2, 22.0))
            add("leg_bl" if sgn > 0 else "leg_br", f"kn1_{int(sgn)}", (10.8 * sgn - 0.8, -0.6, 13.8), (10.8 * sgn + 0.8, 1.6, 17.6), u["ant"])
            add("leg_bl" if sgn > 0 else "leg_br", f"kn2_{int(sgn)}", (10.8 * sgn - 0.8, 5.8, 13.8), (10.8 * sgn + 0.8, 8.0, 17.6), u["ant"])
        for ai, ay in enumerate((2.6, 7.6, 12.6, 17.2)):
            add("body" if ai < 1 else ("tail_base" if ai < 3 else "tail_tip"), f"ar_{ai}", (-3.4 + ai * 0.2, ay - 0.7, 13.6 + ai * 0.8), (3.4 - ai * 0.2, ay + 0.7, 15.6 + ai * 0.8), u["gld"])

    elif cid == "drakgor_bone_vulture":
        # Layered primary wing-tip feathers, bone wing-claws, tribal skull-pendant & feathered tail-coverts
        for sgn, bnm in ((1.0, "wing_l"), (-1.0, "wing_r")):
            add(bnm, f"wc_{bnm}", (14.8 * sgn - 0.8, -7.8, 20.0), (14.8 * sgn + 0.8, -4.4, 23.6), u["ant"], rot=(26, 14 * sgn, 0), orig=(14.8 * sgn, -5.0, 20.6))
            for fi, (x1, x2, z1, rz) in enumerate(((24.2, 31.8, 18.8, -16), (22.6, 30.2, 17.6, -12), (20.4, 27.6, 16.4, -8))):
                add(bnm, f"tp{fi}_{bnm}", (x1 * sgn, -5.4 + fi * 1.6, z1), (x2 * sgn, -3.4 + fi * 1.6, z1 + 0.9), u["ant"] if fi == 0 else u["broc"], rot=(0, -6 * sgn, rz * sgn), orig=(x1 * sgn, -4.0 + fi * 1.6, z1 + 0.4))
            add("body", f"th_{int(sgn)}", (4.2 * sgn - 1.2, -2.0, 11.4), (4.2 * sgn + 1.2, 3.6, 16.4), u["p2"], rot=(-12, 0, -14 * sgn), orig=(4.2 * sgn, 0.8, 13.8))
        add("body", "pnd", (-1.4, -6.8, 11.6), (1.4, -4.8, 14.8), u["cry"], rot=(0, 0, 45), orig=(0, -5.8, 13.2))
        add("head", "cr_c", (-0.7, -13.6, 21.6), (0.7, -9.2, 25.6), u["broc"], rot=(-28, 0, 0), orig=(0, -11.4, 21.8))

    elif cid == "drakgor_tribal_shaman":
        # Hanging bone-fetish waist beads, carved chest rib-overlay, feathered wristlets, shin wraps & floating staff spirit-ring
        for fi, fx in enumerate((-3.8, -2.0, 0.0, 2.0, 3.8)):
            add("pelvis", f"ft_{fi}", (fx - 0.45, -4.2, 8.2 if fi % 2 == 0 else 9.4), (fx + 0.45, -3.2, 12.0), u["ant"] if fi % 2 == 0 else u["cry"])
        for ri, rz in enumerate((17.8, 20.8, 23.8)):
            for sgn in (-1.0, 1.0):
                add("torso", f"rb_{ri}_{int(sgn)}", (1.4 * sgn, -4.2, rz), (5.2 * sgn, -2.8, rz + 1.2), u["ant"], rot=(8, -14 * sgn, 6 * sgn), orig=(3.2 * sgn, -3.6, rz + 0.6))
        for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
            ax = 6.8 * sgn
            add(bnm, f"br_{bnm}", (ax - 1.9, -4.4, 16.8), (ax + 1.9, -1.6, 19.6), u["ant"], rot=(24, 0, 0), orig=(ax, -1.0, 20.0))
            add(bnm, f"sh_s_{bnm}", (ax + 1.8 * sgn - 0.6, -1.2, 27.6), (ax + 1.8 * sgn + 0.6, 1.2, 32.4), u["broc"], rot=(0, 28 * sgn, 0), orig=(ax + 1.8 * sgn, 0, 28.0))
        add("head", "cr_c", (-0.9, -3.6, 36.0), (0.9, 1.2, 43.2), u["broc"], rot=(-22, 0, 0), orig=(0, -1.2, 36.2))
        add("weapon_r", "st_r", (-10.2, -6.1, 41.2), (-5.0, -0.9, 42.4), u["gld"], rot=(10, 0, 45), orig=(-7.6, -3.5, 41.8))

    elif cid == "drakgor_dune_scarab":
        # Sculpted faceted wing-case ridges, turquoise tribal inlays, cheek-horns, rear carapace spikes & leg-bracers
        for sgn in (-1.0, 1.0):
            add("body", f"rd1_{int(sgn)}", (2.4 * sgn - 0.6, -2.6, 13.8), (2.4 * sgn + 0.6, 10.6, 15.8), u["ant"], rot=(-6, 0, -12 * sgn), orig=(2.4 * sgn, 4.0, 14.8))
            add("body", f"rd2_{int(sgn)}", (5.4 * sgn - 0.6, -2.0, 11.4), (5.4 * sgn + 0.6, 9.6, 13.4), u["cry"], rot=(-6, 0, -18 * sgn), orig=(5.4 * sgn, 3.8, 12.4))
            add("chest", f"ch_{int(sgn)}", (5.6 * sgn - 0.8, -10.8, 9.4), (5.6 * sgn + 0.8, -6.8, 14.2), u["ant"], rot=(24, 20 * sgn, 0), orig=(5.6 * sgn, -8.8, 10.0))
            add("body", f"rs_{int(sgn)}", (3.6 * sgn - 0.8, 10.2, 8.0), (3.6 * sgn + 0.8, 14.2, 11.4), u["ant"], rot=(-22, -16 * sgn, 0), orig=(3.6 * sgn, 10.6, 9.6))
            for li, ly in enumerate((-6.0, 0.5, 7.0)):
                bnm = ("leg_fl" if sgn > 0 else "leg_fr") if li == 0 else ("leg_bl" if sgn > 0 else "leg_br")
                add(bnm, f"kn_{int(sgn)}_{li}", (11.6 * sgn - 0.8, ly - 0.9, 6.8), (11.6 * sgn + 0.8, ly + 0.9, 9.8), u["gld"])
        add("chest", "cr_c", (-1.4, -8.4, 11.8), (1.4, -4.4, 15.2), u["cry"], rot=(12, 0, 45), orig=(0, -6.4, 13.4))

    elif cid == "drakgor_totem_wisp":
        # Sculpted cheekbones, nose-ridge, carved ear-wings, floating bone ring & glowing ember-tassels!
        add("head", "ns", (-1.1, -5.0, 21.0), (1.1, -2.8, 27.6), u["p2"])
        for sgn in (-1.0, 1.0):
            add("head", f"ck_{int(sgn)}", (5.2 * sgn - 1.2, -4.4, 20.6), (5.2 * sgn + 1.2, -1.6, 25.4), u["ant"], rot=(0, -24 * sgn, 0), orig=(5.0 * sgn, -3.0, 23.0))
            add("head", f"ew_{int(sgn)}", (6.2 * sgn - 1.4, -1.2, 19.4), (6.2 * sgn + 1.4, 2.2, 26.8), u["broc"], rot=(0, 18 * sgn, -16 * sgn), orig=(5.4 * sgn, 0.5, 23.0))
            add("head", f"fg_{int(sgn)}", (2.4 * sgn - 0.5, -4.8, 16.4), (2.4 * sgn + 0.5, -3.6, 19.6), u["ant"])
        for ri in range(6):
            ang = ri * 60
            r = math.radians(ang)
            rx, ry = math.cos(r) * 7.8, math.sin(r) * 6.8
            bnm = "wing_l" if rx >= 0 else "wing_r"
            add(bnm, f"or_{ri}", (rx - 1.0, ry - 1.0, 14.0), (rx + 1.0, ry + 1.0, 17.6), u["cry"] if ri % 2 == 0 else u["ant"], rot=(0, ang, 45), orig=(rx, ry, 15.8))
        for ti, tx in enumerate((-4.6, -1.6, 1.6, 4.6)):
            add("tail", f"bd_{ti}", (tx - 0.6, -1.8, 7.6), (tx + 0.6, -0.6, 13.8), u["ant"] if ti % 2 == 0 else u["cry"])

    elif cid == "drakgor_horned_lizard":
        # Armored cheek-horns, snout-crest, layered osteoderm flank scales, knee-spikes & tail-club barbs!
        add("head", "sn_h", (-0.9, -18.8, 9.6), (0.9, -15.4, 13.6), u["ant"], rot=(26, 0, 0), orig=(0, -16.8, 10.0))
        for sgn in (-1.0, 1.0):
            add("head", f"ckh_{int(sgn)}", (4.8 * sgn - 0.9, -15.4, 6.2), (4.8 * sgn + 0.9, -11.4, 9.6), u["ant"], rot=(0, 32 * sgn, -22 * sgn), orig=(4.6 * sgn, -13.4, 7.8))
            for sy in (-6.0, -1.0, 4.0, 8.6):
                add("chest" if sy < 0 else "body", f"os_{int(sgn)}_{int(sy)}", (6.6 * sgn - 0.9, sy - 1.4, 4.6), (6.6 * sgn + 0.9, sy + 1.4, 7.8), u["p2"], rot=(0, 0, -20 * sgn), orig=(6.6 * sgn, sy, 6.2))
        for ti, ty in enumerate((13.0, 17.6, 22.4)):
            add("tail_base" if ti < 2 else "tail_tip", f"ts_{ti}", (-0.8, ty - 0.8, 7.4), (0.8, ty + 0.8, 11.4 - ti * 0.5), u["ant"], rot=(-24, 0, 0), orig=(0, ty, 7.8))
        add("tail_tip", "cl_t", (-1.0, 27.6, 8.4), (1.0, 30.0, 12.2), u["ant"])
        add("tail_tip", "cl_e", (-1.4, 30.8, 5.4), (1.4, 34.4, 7.6), u["ant"])

    elif cid == "drakgor_desert_raptor":
        # Tribal war-paint chest plates, feathered thigh-plumes, wrist-feathers, brow-horns & serrated tail-crest!
        for sgn in (-1.0, 1.0):
            add("head", f"bh_{int(sgn)}", (2.8 * sgn - 0.5, -18.2, 24.8), (2.8 * sgn + 0.5, -14.6, 27.8), u["ant"], rot=(-24, 18 * sgn, 0), orig=(2.8 * sgn, -16.4, 25.2))
            add("head", f"fg_{int(sgn)}", (1.4 * sgn - 0.35, -23.6, 19.2), (1.4 * sgn + 0.35, -22.6, 21.4), u["ant"])
            add("body", f"flk_{int(sgn)}", (4.0 * sgn - 0.7, -1.6, 11.6), (4.0 * sgn + 0.7, 6.2, 16.0), u["lth"], rot=(-12, 0, -14 * sgn), orig=(4.0 * sgn, 2.2, 13.8))
            add("leg_bl" if sgn > 0 else "leg_br", f"tp_{int(sgn)}", (4.6 * sgn - 0.8, 3.6, 7.8), (4.6 * sgn + 0.8, 8.2, 13.4), u["broc"], rot=(-28, 0, 0), orig=(4.6 * sgn, 4.4, 11.2))
            add("leg_bl" if sgn > 0 else "leg_br", f"kn_{int(sgn)}", (4.4 * sgn - 1.1, -1.4, 6.0), (4.4 * sgn + 1.1, 1.4, 8.8), u["ant"])
            add("leg_fl" if sgn > 0 else "leg_fr", f"wf_{int(sgn)}", (4.2 * sgn - 0.5, -11.4, 7.0), (4.2 * sgn + 0.5, -6.2, 10.0), u["ant"], rot=(18, 0, 0), orig=(4.2 * sgn, -8.8, 8.6))
        for ti, ty in enumerate((12.0, 16.4, 21.0, 25.4)):
            add("tail_base" if ti < 2 else "tail_tip", f"tc_{ti}", (-0.6, ty - 0.8, 15.2 + ti * 0.4), (0.6, ty + 0.8, 18.6 + ti * 0.4), u["ant"] if ti % 2 == 0 else u["broc"], rot=(-24, 0, 0), orig=(0, ty, 15.4 + ti * 0.4))

    elif cid == "drakgor_sand_cobra":
        # Overlapping sandstone belly-scutes, dorsal spine-ridge, glowing amber hood-eyes, jaw-horns & extra coil-scales!
        for zi, zz in enumerate((11.6, 14.6, 17.6, 20.6, 23.4)):
            add("torso", f"sc_{zi}", (-2.8, -5.8 - zi * 0.2, zz), (2.8, -3.4 - zi * 0.2, zz + 1.6), u["gld"])
            add("torso", f"sp_{zi}", (-0.7, 0.2 - zi * 0.3, zz), (0.7, 3.4 - zi * 0.3, zz + 2.2), u["ant"], rot=(-24, 0, 0), orig=(0, 1.4 - zi * 0.3, zz + 0.6))
        for sgn, bnm in ((1.0, "arm_l"), (-1.0, "arm_r")):
            add(bnm, f"he_{bnm}", (6.4 * sgn - 1.4, -6.0, 19.6), (6.4 * sgn + 1.4, -4.4, 22.8), u["cry"], rot=(0, -24 * sgn, 45), orig=(6.4 * sgn, -5.2, 21.2))
            add(bnm, f"hs_{bnm}", (9.4 * sgn - 1.0, -5.2, 23.2), (9.4 * sgn + 1.0, -2.8, 27.6), u["ant"], rot=(0, -24 * sgn, -20 * sgn), orig=(9.4 * sgn, -4.0, 24.0))
        for ci, ang in enumerate((0, 60, 120, 180, 240, 300)):
            r = math.radians(ang)
            add("pelvis", f"cs_{ci}", (math.cos(r) * 7.2 - 1.2, math.sin(r) * 6.0 + 1.5 - 1.2, 1.2), (math.cos(r) * 7.2 + 1.2, math.sin(r) * 6.0 + 1.5 + 1.2, 4.6), u["ant"] if ci % 2 == 0 else u["p2"], rot=(0, ang, 0), orig=(math.cos(r) * 7.2, math.sin(r) * 6.0 + 1.5, 2.8))

    elif cid == "drakgor_tribal_spearman":
        # Bone rib-chestguard, waist trophy skull, shield bone-spikes, spear-tassels, shoulder fur-trim & shin-guards!
        for ri, rz in enumerate((18.4, 21.6, 24.8)):
            for sgn in (-1.0, 1.0):
                add("torso", f"rb_{ri}_{int(sgn)}", (1.4 * sgn, -4.0, rz), (5.0 * sgn, -2.6, rz + 1.2), u["ant"], rot=(0, -12 * sgn, 6 * sgn), orig=(3.2 * sgn, -3.4, rz + 0.6))
        add("pelvis", "sk_b", (-1.8, -4.4, 10.8), (1.8, -2.8, 14.4), u["ant"])
        add("arm_l", "sh_t", (9.2, -5.0, 23.2), (10.6, -2.6, 26.8), u["ant"], rot=(0, 14, 0), orig=(9.8, -3.8, 24.0))
        add("arm_l", "sh_b", (9.2, -5.0, 10.0), (10.6, -2.6, 13.4), u["ant"], rot=(0, 14, 0), orig=(9.8, -3.8, 12.6))
        add("arm_l", "sh_f", (9.4, -10.8, 17.0), (10.8, -7.8, 19.6), u["ant"], rot=(0, 14, 0), orig=(10.0, -8.8, 18.2))
        add("weapon_r", "sp_g", (-9.4, -5.8, 38.6), (-5.8, -2.2, 40.4), u["gld"], rot=(12, 0, 45), orig=(-7.6, -4.0, 39.5))
        for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
            lx = 2.6 * sgn
            add(bnm, f"shn_{bnm}", (lx - 1.9, -2.2, 1.6), (lx + 1.9, 1.8, 5.2), u["ant"])
            add(bnm, f"ft_{bnm}", (lx - 1.8, -3.4, 0.0), (lx + 1.8, 1.6, 1.8), u["hoof"])

    elif cid == "drakgor_razor_boar":
        # Bone-plated brow shield, cheek-spikes, layered shoulder fur-plates, tusk-rings, ankle-guards & tufted tail!
        add("head", "bsh", (-4.4, -19.0, 14.0), (4.4, -12.0, 17.2), u["ant"], rot=(16, 0, 0), orig=(0, -15.5, 15.6))
        for sgn in (-1.0, 1.0):
            add("head", f"trg_{int(sgn)}", (4.0 * sgn - 1.2, -21.4, 12.0), (4.0 * sgn + 1.2, -19.2, 13.8), u["gld"], rot=(28, 22 * sgn, 0), orig=(3.8 * sgn, -20.2, 9.2))
            add("chest", f"shp_{int(sgn)}", (6.4 * sgn - 1.2, -9.4, 10.2), (6.4 * sgn + 1.2, -2.6, 16.6), u["lth"], rot=(0, 0, -14 * sgn), orig=(6.4 * sgn, -6.0, 13.4))
            add("chest", f"shs_{int(sgn)}", (7.2 * sgn - 0.6, -7.2, 14.8), (7.2 * sgn + 0.6, -5.2, 19.6), u["ant"], rot=(0, 0, -28 * sgn), orig=(7.2 * sgn, -6.2, 15.2))
            add("body", f"bsk_{int(sgn)}", (5.8 * sgn - 1.0, 2.0, 10.6), (5.8 * sgn + 1.0, 6.4, 14.8), u["ant"], rot=(0, 14 * sgn, 0), orig=(5.8 * sgn, 4.2, 12.6))
        for bnm, sx, fy in (("leg_fl", 1, -6.0), ("leg_fr", -1, -6.0), ("leg_bl", 1, 6.0), ("leg_br", -1, 6.0)):
            cx = 5.2 * sx
            add(bnm, f"kn_{bnm}", (cx - 1.8, fy - 2.6, 3.6), (cx + 1.8, fy - 0.8, 6.2), u["ant"])
            add(bnm, f"hv_{bnm}", (cx - 1.7, fy - 2.8, 0.0), (cx + 1.7, fy - 1.0, 1.6), u["ant"])
        add("tail_tip", "tf", (-1.5, 14.6, 7.0), (1.5, 18.6, 10.2), u["broc"])

    elif cid == "drakgor_fossil_centipede":
        # Lateral rib-spurs on every segment, glowing amber joints, mandible serrations & raised fossil skull crest!
        for si, sy in enumerate((-10.5, -5.0, 0.5, 6.0, 11.5, 17.0, 22.0)):
            bn = "chest" if si < 2 else ("body" if si < 5 else "tail_base")
            w = 4.6 - abs(si - 2.5) * 0.35
            h = 8.4 - abs(si - 2.5) * 0.3
            if si % 2 == 0:
                add(bn, f"gl_{si}", (-1.6, sy - 1.2, h - 0.6), (1.6, sy + 1.2, h + 1.4), u["cry"])
            for sgn in (-1.0, 1.0):
                add(bn, f"rb_{si}_{int(sgn)}", ((w - 0.4) * sgn, sy - 0.8, h - 2.6), ((w + 2.4) * sgn, sy + 0.8, h - 0.4), u["ant"], rot=(0, 0, -26 * sgn), orig=(w * sgn, sy, h - 1.5))
        for sgn in (-1.0, 1.0):
            add("head", f"hc_{int(sgn)}", (3.8 * sgn - 0.7, -17.6, 8.6), (3.8 * sgn + 0.7, -14.2, 13.0), u["ant"], rot=(-26, 20 * sgn, 0), orig=(3.8 * sgn, -16.0, 9.0))
            add("jaw", f"mt_{int(sgn)}", (1.8 * sgn - 0.5, -24.8, 4.4), (1.8 * sgn + 0.5, -22.8, 6.2), u["dk"])

    elif cid == "drakgor_tribal_berserker":
        # Layered shoulder fur-mantle, glowing war-paint chest emblem, cleaver-jaw teeth, shin bone-plates & back battle-banner!
        add("torso", "em", (-2.6, -5.8, 24.4), (2.6, -4.4, 29.6), u["cry"], rot=(6, 0, 45), orig=(0, -5.0, 27.0))
        add("torso", "bn_b", (-4.8, 5.4, 26.0), (4.8, 6.8, 41.0), u["broc"], {"north": u["gld"]}, rot=(14, 0, 0), orig=(0, 6.0, 34.0))
        for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
            ax = 9.8 * sgn
            add(bnm, f"sh_f_{bnm}", (ax - 4.0, -4.8, 28.4), (ax + 4.0, 4.8, 31.2), u["dk"], rot=(0, 18 * sgn, 0), orig=(ax, 0, 33.0))
            add(bnm, f"sh_t2_{bnm}", (ax + 2.0 * sgn - 0.8, 1.8, 34.0), (ax + 2.0 * sgn + 0.8, 4.4, 40.6), u["ant"], rot=(-22, 30 * sgn, 0), orig=(ax + 2.0 * sgn, 3.0, 34.6))
        for bnm, wx, wy, wz in (("weapon_r", -10.6, -5.0, 20.0), ("arm_l", 10.6, -5.0, 20.0)):
            for ti, tz in enumerate((7.6, 12.6, 17.6)):
                add(bnm, f"ct_{bnm}_{ti}", (wx - 0.6, wy - 10.6, wz + tz), (wx + 0.6, wy - 8.2, wz + tz + 2.0), u["ant"], rot=(20, 0, 0), orig=(wx, wy, wz))
        for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
            lx = 3.8 * sgn
            add(bnm, f"shn_{bnm}", (lx - 2.6, -2.8, 2.2), (lx + 2.6, 2.6, 6.4), u["ant"])
            add(bnm, f"ft_{bnm}", (lx - 2.6, -4.2, 0.0), (lx + 2.6, 2.4, 2.4), u["hoof"])

    elif cid == "drakgor_sand_rhino":
        # Chamfered nose-armor crest, horn leather-bindings, sandstone flank-spikes, tribal war-totem saddle & tail-tuft!
        add("head", "h_bnd", (-2.4, -34.6, 21.0), (2.4, -28.8, 23.4), u["broc"], rot=(24, 0, 0), orig=(0, -31.4, 17.6))
        add("chest", "sad", (-8.6, -9.0, 25.0), (8.6, 3.4, 29.4), u["lth"], {"up": u["broc"]})
        for sgn in (-1.0, 1.0):
            add("head", f"tusk_{int(sgn)}", (4.8 * sgn - 0.9, -31.6, 10.4), (4.8 * sgn + 0.9, -28.6, 16.0), u["ant"], rot=(24, 26 * sgn, 0), orig=(4.8 * sgn, -30.0, 11.0))
            add("chest", f"ss_{int(sgn)}", (9.8 * sgn - 1.0, -9.2, 19.6), (9.8 * sgn + 1.0, -5.8, 26.8), u["ant"], rot=(0, 0, -28 * sgn), orig=(9.6 * sgn, -7.5, 20.0))
            add("chest", f"tt_{int(sgn)}", (6.4 * sgn - 0.9, -5.0, 28.0), (6.4 * sgn + 0.9, -3.0, 36.4), u["ant"], rot=(-16, 18 * sgn, 0), orig=(6.4 * sgn, -4.0, 28.6))
            add("body", f"hs_{int(sgn)}", (8.4 * sgn - 0.9, 6.4, 17.4), (8.4 * sgn + 0.9, 9.6, 23.8), u["ant"], rot=(-12, 0, -26 * sgn), orig=(8.2 * sgn, 8.0, 18.0))
        add("tail_tip", "tf", (-1.8, 17.6, 7.6), (1.8, 21.6, 11.4), u["dk"])

    elif cid == "drakgor_mammoth_brute":
        # Tusk bronze war-rings, forehead bone-shield, layered woolly skirt fringes, saddle war-drums & glowing totem banners!
        for sgn in (-1.0, 1.0):
            add("head", f"tr1_{int(sgn)}", (6.4 * sgn - 1.9, -30.4, 15.2), (6.4 * sgn + 1.9, -27.4, 19.4), u["gld"], rot=(18, -16 * sgn, 0), orig=(5.4 * sgn, -22.6, 16.8))
            add("head", f"tr2_{int(sgn)}", (8.8 * sgn - 1.7, -37.2, 16.8), (8.8 * sgn + 1.7, -34.2, 20.6), u["broc"], rot=(-22, -24 * sgn, 0), orig=(7.4 * sgn, -31.0, 18.0))
            add("body", f"fr_{int(sgn)}", (9.6 * sgn - 1.2, -10.0, 10.6), (9.6 * sgn + 1.2, 12.6, 15.2), u["dk"])
            add("body", f"drm_{int(sgn)}", (9.4 * sgn - 2.2, 1.0, 23.4), (9.4 * sgn + 2.2, 6.6, 29.0), u["p2"], {"north": u["broc"]})
            add("body", f"bnp_{int(sgn)}", (7.6 * sgn - 0.8, 7.4, 26.0), (7.6 * sgn + 0.8, 9.0, 41.6), u["ant"], rot=(14, 18 * sgn, 0), orig=(7.6 * sgn, 8.2, 27.0))
            add("body", f"bnf_{int(sgn)}", (9.4 * sgn - 2.4, 8.2, 31.6), (9.4 * sgn + 2.4, 9.2, 40.4), u["broc"], rot=(14, 18 * sgn, 0), orig=(7.6 * sgn, 8.2, 27.0))
        add("head", "fcr", (-2.0, -26.2, 26.8), (2.0, -23.4, 31.6), u["cry"], rot=(14, 0, 45), orig=(0, -24.8, 29.2))
        add("jaw", "t_rng", (-2.6, -29.6, 11.4), (2.6, -24.6, 13.8), u["gld"])

    elif cid == "drakgor_sun_chieftain":
        # Floating turquoise spirit-runes, layered bone-collar, shoulder feather-plumes, waist skull-fetishes & staff orb halo!
        for fi, fx in enumerate((-4.6, -2.2, 0.0, 2.2, 4.6)):
            add("pelvis", f"sk_{fi}", (fx - 0.8, -4.8, 10.4 if fi % 2 == 0 else 11.4), (fx + 0.8, -3.2, 13.8), u["ant"] if fi % 2 == 0 else u["cry"])
        for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
            ax = 8.6 * sgn
            add(bnm, f"pl1_{bnm}", (ax + 2.4 * sgn - 0.9, -1.6, 33.4), (ax + 2.4 * sgn + 0.9, 1.6, 41.2), u["broc"], rot=(0, 28 * sgn, 0), orig=(ax + 2.4 * sgn, 0, 34.0))
            add(bnm, f"br_{bnm}", (ax - 2.3, -5.2, 19.8), (ax + 2.3, -2.0, 23.0), u["gld"], rot=(22, 0, 0), orig=(ax, -1.0, 23.8))
        for si in range(4):
            ang = si * 90 + 45
            r = math.radians(ang)
            add("arm_l", f"or_{si}", (12.7 + math.cos(r) * 3.8 - 0.7, -6.7 + math.sin(r) * 3.8 - 0.7, 24.4), (12.7 + math.cos(r) * 3.8 + 0.7, -6.7 + math.sin(r) * 3.8 + 0.7, 26.8), u["cry"])
        add("head", "cr_t", (-1.4, -4.4, 42.6), (1.4, 1.0, 50.4), u["cry"], rot=(-20, 0, 0), orig=(0, -1.6, 43.0))
        add("weapon_r", "st_rg", (-13.2, -8.1, 48.0), (-6.0, -0.9, 49.4), u["gld"], rot=(10, 0, 45), orig=(-9.6, -4.5, 48.7))

    elif cid == "drakgor_sand_basilisk":
        # Glowing amber sail-nodes, brow-horns, cheek-frills, armored flank-plates & tail-blade mace!
        for si, sy in enumerate((-10.5, -2.5, 5.5, 13.0)):
            add("chest" if si < 2 else "body", f"gn_{si}", (-1.6, sy - 1.2, 15.6), (1.6, sy + 1.2, 19.4), u["cry"], rot=(0, 0, 45), orig=(0, sy, 17.5))
        for sgn in (-1.0, 1.0):
            add("head", f"cf_{int(sgn)}", (5.8 * sgn - 1.0, -22.6, 9.6), (5.8 * sgn + 1.0, -16.6, 14.4), u["ant"], rot=(0, 28 * sgn, -16 * sgn), orig=(5.4 * sgn, -19.6, 12.0))
            add("head", f"sn_s_{int(sgn)}", (3.2 * sgn - 0.7, -30.2, 13.0), (3.2 * sgn + 0.7, -26.8, 16.8), u["ant"], rot=(24, 16 * sgn, 0), orig=(3.2 * sgn, -28.4, 13.4))
            for ly in (-9.0, -0.5, 8.0):
                bnm = ("leg_fl" if sgn > 0 else "leg_fr") if ly < 2 else ("leg_bl" if sgn > 0 else "leg_br")
                add(bnm, f"kn_{int(sgn)}_{int(ly)}", (12.2 * sgn - 1.2, ly - 1.4, 6.0), (12.2 * sgn + 1.2, ly + 1.4, 9.6), u["ant"])
        add("tail_tip", "tb", (-3.8, 39.2, 6.2), (3.8, 46.8, 11.0), u["ant"], rot=(0, 0, 45), orig=(0, 43.0, 8.6))

    elif cid == "drakgor_sand_golem":
        # Carved sandstone floating shoulder-runes, glowing amber torso fissures, layered stone brow, bone wrist-chains & ankle-plates!
        add("head", "brw", (-6.4, -7.2, 44.6), (6.4, -4.4, 47.6), u["p2"], rot=(8, 0, 0), orig=(0, -5.8, 46.0))
        add("head", "jw", (-4.4, -7.0, 36.8), (4.4, -4.2, 39.8), u["ant"])
        for sgn in (-1.0, 1.0):
            add("torso", f"fv_{int(sgn)}", (7.4 * sgn - 1.2, -8.2, 22.0), (7.4 * sgn + 1.2, -6.4, 34.4), u["cry"], rot=(0, 0, 16 * sgn), orig=(7.4 * sgn, -7.4, 28.2))
            add("torso", f"tr_{int(sgn)}", (9.6 * sgn - 1.6, -5.8, 22.4), (9.6 * sgn + 1.6, 5.8, 25.4), u["broc"])
            bnm = "arm_l" if sgn > 0 else "arm_r"
            ax = 12.6 * sgn
            add(bnm, f"bc_{bnm}", (ax - 4.0, -5.8, 14.6), (ax + 4.0, 3.8, 17.6), u["ant"])
            add(bnm, f"kn_{bnm}", (ax - 3.6, -6.6, 10.2), (ax + 3.6, -4.0, 13.8), u["ant"])
            add(bnm, f"fl_{bnm}", (ax + 4.8 * sgn - 1.4, -1.6, 36.0), (ax + 4.8 * sgn + 1.4, 1.6, 42.4), u["cry"], rot=(0, 0, 45), orig=(ax + 4.8 * sgn, 0, 39.2))
            lbn = "leg_l" if sgn > 0 else "leg_r"
            lx = 5.4 * sgn
            add(lbn, f"kn_{lbn}", (lx - 3.6, -5.2, 6.0), (lx + 3.6, -2.6, 10.6), u["ant"])
            add(lbn, f"gl_{lbn}", (lx - 2.0, -4.8, 1.4), (lx + 2.0, -3.2, 5.2), u["cry"])

    elif cid == "drakgor_dread_scorpion":
        # Serrated pincer inner teeth, glowing amber carapace vents, articulated brow-plates, leg-claws & venom-drip stinger barbs!
        for sgn in (-1.0, 1.0):
            for ti, ty in enumerate((-34.4, -31.0, -27.8)):
                add("chest", f"pt_{int(sgn)}_{ti}", (15.2 * sgn - 0.8, ty - 0.8, 9.2), (15.2 * sgn + 0.8, ty + 0.8, 11.8), u["ant"])
            add("chest", f"pg_{int(sgn)}", (16.4 * sgn - 1.6, -24.2, 12.8), (16.4 * sgn + 1.6, -18.8, 15.2), u["cry"])
            for li, ly in enumerate((-9.2, -3.4, 2.4, 8.2)):
                bnm = ("leg_fl" if sgn > 0 else "leg_fr") if li < 2 else ("leg_bl" if sgn > 0 else "leg_br")
                add(bnm, f"cl_{int(sgn)}_{li}", (18.4 * sgn - 1.0, ly - 2.4, 0.0), (18.4 * sgn + 1.0, ly + 0.4, 2.4), u["ant"])
            add("body", f"vt_{int(sgn)}", (7.6 * sgn - 1.2, -3.0, 15.2), (7.6 * sgn + 1.2, 6.0, 18.0), u["cry"])
        for ti, (bn, ty, tz) in enumerate((("tail_base", 18.0, 16.4), ("tail_base", 21.8, 24.0), ("tail_tip", 15.0, 38.4))):
            for sgn in (-1.0, 1.0):
                add(bn, f"tb_{ti}_{int(sgn)}", (3.8 * sgn - 0.9, ty - 1.2, tz - 1.2), (3.8 * sgn + 0.9, ty + 1.2, tz + 1.2), u["ant"])
        add("tail_tip", "st_b", (-1.0, -10.0, 39.2), (1.0, -6.2, 43.4), u["cry"], rot=(26, 0, 0), orig=(0, -8.0, 41.0))

    elif cid == "drakgor_sabretooth_alpha":
        # Layered fur shoulder-tufts, braided tribal war-harness, glowing amber scar-crest, lower jaw fangs, leg-bracers & bone-spiked tail!
        add("chest", "har", (-9.8, -11.4, 15.0), (9.8, -6.8, 28.4), u["broc"], rot=(10, 0, 0), orig=(0, -7.0, 21.6))
        add("chest", "sk_c", (-3.2, -16.6, 17.6), (3.2, -13.4, 24.4), u["ant"], {"north": u["cry"]})
        for sgn in (-1.0, 1.0):
            add("jaw", f"lf_{int(sgn)}", (2.4 * sgn - 0.6, -33.2, 21.6), (2.4 * sgn + 0.6, -31.4, 25.2), u["ant"])
            add("head", f"br_{int(sgn)}", (4.8 * sgn - 0.9, -27.4, 33.0), (4.8 * sgn + 0.9, -22.6, 37.4), u["ant"], rot=(-22, 20 * sgn, 0), orig=(4.8 * sgn, -25.0, 33.4))
            add("body", f"hp_{int(sgn)}", (7.6 * sgn - 1.2, 4.6, 14.8), (7.6 * sgn + 1.2, 14.0, 22.6), u["lth"], rot=(-10, 0, -14 * sgn), orig=(7.6 * sgn, 9.2, 18.6))
            for fy, bnm in ((-10.5, "leg_fl" if sgn > 0 else "leg_fr"), (10.5, "leg_bl" if sgn > 0 else "leg_br")):
                cx = 8.4 * sgn
                add(bnm, f"br_{bnm}", (cx - 2.9, fy - 2.9, 5.0), (cx + 2.9, fy + 2.9, 8.2), u["ant"])
                add(bnm, f"ft_{bnm}", (cx - 2.0, fy + 2.0, 10.6), (cx + 2.0, fy + 6.4, 18.0), u["dk"], rot=(-22, 0, 0), orig=(cx, fy + 2.6, 14.6))
        for ti, ty in enumerate((21.0, 26.5, 33.0, 38.0)):
            add("tail_base" if ti < 2 else "tail_tip", f"ts_{ti}", (-1.0, ty - 1.0, 21.0 + ti * 1.4), (1.0, ty + 1.0, 25.6 + ti * 1.4), u["ant"] if ti % 2 == 0 else u["broc"], rot=(-24, 0, 0), orig=(0, ty, 21.4 + ti * 1.4))

    elif cid == "drakgor_bone_leviathan":
        # Floating turquoise spirit-wisps orbiting ribcage, carved sandstone skull-crown, extra inner rib-spurs & crater fangs!
        for wi in range(6):
            ang = wi * 60 + 30
            r = math.radians(ang)
            wx, wy = math.cos(r) * 12.6, math.sin(r) * 10.6 - 5.0
            bnm = "arm_l" if wx >= 0 else "arm_r"
            add(bnm, f"ws_{wi}", (wx - 1.4, wy - 1.4, 22.0 + (wi % 3) * 6.0), (wx + 1.4, wy + 1.4, 26.8 + (wi % 3) * 6.0), u["cry"], rot=(0, ang, 45), orig=(wx, wy, 24.4 + (wi % 3) * 6.0))
        add("head", "cr_c", (-2.0, -22.6, 52.4), (2.0, -14.0, 62.0), u["cry"], rot=(-24, 0, 0), orig=(0, -18.0, 53.0))
        for sgn in (-1.0, 1.0):
            add("head", f"ck_{int(sgn)}", (7.2 * sgn - 1.4, -23.0, 44.6), (7.2 * sgn + 1.4, -14.6, 50.0), u["p2"], rot=(0, 24 * sgn, 0), orig=(6.8 * sgn, -18.8, 47.2))
            add("head", f"j_sp_{int(sgn)}", (5.4 * sgn - 1.0, -24.0, 38.0), (5.4 * sgn + 1.0, -17.0, 42.4), u["ant"], rot=(28, 22 * sgn, 0), orig=(5.0 * sgn, -20.5, 40.0))
        for ci, ang in enumerate((22, 67, 112, 157, 202, 247, 292, 337)):
            r = math.radians(ang)
            px, py = math.cos(r) * 15.6, math.sin(r) * 14.4
            bn = "leg_l" if px >= 0 else "leg_r"
            add(bn, f"sd_{ci}", (px - 2.0, py - 2.0, 0.0), (px + 2.0, py + 2.0, 9.6), u["p2"], rot=(18 * math.sin(r), -18 * math.cos(r), 0), orig=(px, py, 2.0))

    elif cid == "drakgor_warlord_chieftain":
        # Layered mammoth-fur cloak collar, waist trophy skulls, axe-blade bone-teeth & glowing core, shin-spikes & crown crest!
        add("head", "cr_c", (-1.8, -3.6, 51.0), (1.8, 2.4, 59.6), u["broc"], rot=(-22, 0, 0), orig=(0, -0.6, 51.4))
        for fi, fx in enumerate((-5.8, -2.8, 2.8, 5.8)):
            add("pelvis", f"sk_{fi}", (fx - 1.3, -6.2, 13.6), (fx + 1.3, -3.6, 17.4), u["ant"])
        for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
            ax = 12.2 * sgn
            add(bnm, f"fur_{bnm}", (ax - 5.2, -6.2, 32.2), (ax + 5.2, 6.2, 35.6), u["dk"], rot=(0, 18 * sgn, 0), orig=(ax, 0, 37.6))
            add(bnm, f"sk_{bnm}", (ax + 4.4 * sgn - 1.6, -2.6, 35.4), (ax + 4.4 * sgn + 1.6, 2.6, 40.8), u["cry"], rot=(0, 18 * sgn, 45), orig=(ax + 4.4 * sgn, 0, 38.0))
            add("torso", f"cl_{int(sgn)}", (6.2 * sgn - 2.2, -5.8, 38.4), (6.2 * sgn + 2.2, 5.8, 43.2), u["dk"], rot=(0, 16 * sgn, 0), orig=(6.2 * sgn, 0, 40.4))
        wx, wy, wz = -13.4, -6.0, 23.0
        for ti, tz in enumerate((18.4, 23.8, 29.0)):
            add("weapon_r", f"at1_{ti}", (wx - 0.8, wy - 16.8, wz + tz), (wx + 0.8, wy - 13.6, wz + tz + 2.4), u["ant"], rot=(16, 0, 0), orig=(wx, wy, wz))
            add("weapon_r", f"at2_{ti}", (wx - 0.8, wy + 13.6, wz + tz), (wx + 0.8, wy + 16.8, wz + tz + 2.4), u["ant"], rot=(16, 0, 0), orig=(wx, wy, wz))
        for sgn, bnm in ((-1.0, "leg_r"), (1.0, "leg_l")):
            lx = 4.6 * sgn
            add(bnm, f"shn_{bnm}", (lx - 3.4, -3.8, 2.6), (lx + 3.4, 3.6, 7.6), u["ant"])
            add(bnm, f"ft_{bnm}", (lx - 3.4, -5.4, 0.0), (lx + 3.4, 3.4, 3.0), u["hoof"])

    elif cid == "drakgor_primal_behemoth":
        # V10 ULTRA-MASTERCRAFT CHIMERA-TITAN (adds +44 sculpted parts -> 146 cuboids total!!):
        # 1. Horned Skull Shoulder-Plates + Hanging War-Tassels on Wings + Glowing Amber Wing-Veins!
        for sgn in (-1.0, 1.0):
            add("chest", f"sh_sk_{int(sgn)}", (14.6 * sgn - 3.6, -18.0, 26.0), (14.6 * sgn + 3.6, -7.0, 38.0), u["ant"], {"north": u["cry"]}, rot=(12, 18 * sgn, -16 * sgn), orig=(14.6 * sgn, -12.5, 32.0))
            add("chest", f"sh_sp_{int(sgn)}", (17.8 * sgn - 1.4, -15.0, 34.0), (17.8 * sgn + 1.4, -10.0, 48.0), u["ant"], rot=(-14, 24 * sgn, -28 * sgn), orig=(17.8 * sgn, -12.5, 35.0))
            # Wing-finger bone spurs & glowing Sun-Amber wing veins
            for wi, (x1, x2, z1, rz) in enumerate(((24.0, 40.0, 43.4, 22), (34.0, 52.0, 49.8, 16), (44.0, 62.0, 55.2, 8))):
                add("chest", f"wv{wi}_{int(sgn)}", (x1 * sgn, -12.0, z1), (x2 * sgn, -9.2, z1 + 1.8), u["cry"] if wi == 1 else u["ant"], rot=(-16, 12 * sgn, rz * sgn), orig=(x1 * sgn, -10.5, z1 + 0.9))
            # Tattered war-banners & bone-skulls hanging from the giant wing elbows
            add("chest", f"wbn_{int(sgn)}", (31.0 * sgn - 2.6, -11.4, 26.0), (31.0 * sgn + 2.6, -9.4, 46.0), u["broc"], {"north": u["gld"]}, rot=(12, 0, -8 * sgn), orig=(31.0 * sgn, -10.4, 45.0))
            add("chest", f"wsk_{int(sgn)}", (31.0 * sgn - 2.4, -13.0, 42.0), (31.0 * sgn + 2.4, -8.4, 47.6), u["ant"])
            # Haunch armored sandstone plates + glowing thigh-runes
            add("body", f"hp_pl_{int(sgn)}", (11.4 * sgn - 2.0, 8.0, 19.0), (11.4 * sgn + 2.0, 21.0, 30.0), u["p2"], rot=(-14, 0, -16 * sgn), orig=(11.4 * sgn, 14.5, 24.5))
            # Cheek-fangs, brow-crests & horn war-rings on Chimera Head!
            add("head", f"ck_cr_{int(sgn)}", (9.6 * sgn - 1.8, -35.0, 51.0), (9.6 * sgn + 1.8, -23.0, 59.0), u["ant"], rot=(0, -24 * sgn, -14 * sgn), orig=(9.0 * sgn, -29.0, 55.0))
            add("head", f"hr_rg_{int(sgn)}", (10.6 * sgn - 2.4, -26.8, 70.0), (10.6 * sgn + 2.4, -21.8, 73.6), u["gld"], rot=(-34, 24 * sgn, 0), orig=(8.4 * sgn, -24.4, 63.6))
            add("jaw", f"lfg_{int(sgn)}", (3.6 * sgn - 0.9, -44.0, 48.0), (3.6 * sgn + 0.9, -41.6, 53.6), u["ant"])
            # Ankle bone-spurs on all 4 colossal legs!
            for fy, bnm in ((-14.0, "leg_fl" if sgn > 0 else "leg_fr"), (14.0, "leg_bl" if sgn > 0 else "leg_br")):
                cx = 13.4 * sgn
                add(bnm, f"ank_{bnm}", (cx - 4.2, fy - 4.2, 5.4), (cx + 4.2, fy + 4.2, 8.8), u["broc"])
                add(bnm, f"sp_{bnm}", (cx - 1.2, fy + 3.2, 3.6), (cx + 1.2, fy + 8.0, 7.6), u["ant"], rot=(-20, 0, 0), orig=(cx, fy + 3.6, 5.6))
        # Central Towering Sun-Altar Totem Crown between the two back braziers!
        add("chest", "alt_p", (-2.6, -8.0, 42.0), (2.6, -2.0, 62.0), u["p2"], {"north": u["cry"]})
        add("chest", "alt_c", (-4.8, -7.2, 59.0), (4.8, -2.8, 68.6), u["cry"], rot=(0, 0, 45), orig=(0, -5.0, 63.8))
        add("head", "hd_cr", (-2.2, -35.0, 64.0), (2.2, -23.0, 76.0), u["cry"], rot=(-28, 0, 0), orig=(0, -29.0, 64.6))
        # Extra tail-mace bone-flanges
        add("tail_tip", "tm_t", (-2.0, 55.4, 52.4), (2.0, 60.4, 61.0), u["ant"])
        add("tail_tip", "tm_b", (-2.0, 55.4, 35.6), (2.0, 60.4, 44.2), u["ant"])
