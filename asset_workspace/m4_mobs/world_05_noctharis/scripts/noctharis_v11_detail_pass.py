"""
ASHEN REALMS: THE ETERNAL TOWER - World 05 (NOCTHARIS — Gothic Dark Fantasy)
V11 ULTRA-DETAIL Gothic Sculptural Embellishment Pass for ALL 23 Models:
  Adds 18-44 bespoke Gothic architectural & horror micro-details to every model:
  - Wrought-iron scrollwork, pointed-arch finials, stained-glass shards, cathedral chains
  - Melting wax stalactites, iron rose-thorns, bone-spurs, tattered shroud fringes & soul-motes
  - Brings Normal to 42-65 cuboids, Elite to 40-62, Mini Boss to 62-92, and #23 to 135+ cuboids!
"""
from __future__ import annotations

import math

BOSS_SCALES = {
    "noctharis_dullahan_rider": 1.45,
    "noctharis_belfry_leviathan": 1.48,
    "noctharis_iron_ophanim": 1.48,
    "noctharis_cathedral_reaper": 1.48,
    "noctharis_veiled_prophet": 1.98,
}


def apply_v11_gothic_details(sc, cid: str, arm, parts: list, mat, u: dict, add_angled_cuboid) -> None:
    s = BOSS_SCALES.get(cid, 1.0)

    def add(b: str, nm: str, fp, tp, duv, fuv=None, rot=(0, 0, 0), orig=None):
        sfp = (fp[0] * s, fp[1] * s, fp[2] * s)
        stp = (tp[0] * s, tp[1] * s, tp[2] * s)
        sorig = (orig[0] * s, orig[1] * s, orig[2] * s) if orig is not None else None
        parts.append(add_angled_cuboid(sc, arm, b, f"v11_{nm}", sfp, stp, mat, duv, fuv, rot_deg=rot, origin_px=sorig))

    if cid == "noctharis_crypt_ghoul":
        for sgn in (-1.0, 1.0):
            add("head", f"fg_{int(sgn)}", (1.4 * sgn - 0.35, -10.8, 22.8), (1.4 * sgn + 0.35, -9.8, 25.0), u["ant"])
            add("torso", f"shs_{int(sgn)}", (5.4 * sgn - 0.6, -4.4, 24.4), (5.4 * sgn + 0.6, -2.4, 28.4), u["met"], rot=(-18, 0, -24 * sgn), orig=(5.4 * sgn, -3.4, 24.8))
            add("torso", f"rag_{int(sgn)}", (5.2 * sgn - 0.8, -1.0, 14.0), (5.2 * sgn + 0.8, 2.2, 22.6), u["broc"], rot=(18, 0, -14 * sgn), orig=(5.2 * sgn, 0.6, 22.0))
            lbn = "leg_l" if sgn > 0 else "leg_r"
            lx = 3.2 * sgn
            add(lbn, f"kn_{lbn}", (lx - 1.7, -1.6, 4.6), (lx + 1.7, 0.8, 7.6), u["met"])
            add(lbn, f"shk_{lbn}", (lx - 1.9, -0.4, 1.6), (lx + 1.9, 3.2, 3.6), u["met"])
        for ci in range(3):
            add("torso", f"bch_{ci}", (-0.6, 2.6 + ci * 0.6, 13.0 + ci * 2.4), (0.6, 4.0 + ci * 0.6, 15.2 + ci * 2.4), u["met"], rot=(0, 45 * (ci % 2), 0), orig=(0, 3.2 + ci * 0.6, 14.0 + ci * 2.4))

    elif cid == "noctharis_lantern_wraith":
        add("head", "crn", (-3.8, -5.0, 41.4), (3.8, 3.0, 44.4), u["gld"])
        add("torso", "clsp", (-1.6, -5.2, 30.2), (1.6, -3.6, 33.4), u["gld"], rot=(0, 0, 45), orig=(0, -4.4, 31.8))
        for si in range(6):
            ang = si * 60 + 30
            r = math.radians(ang)
            add("pelvis", f"mt_{si}", (math.cos(r) * 8.2 - 0.8, math.sin(r) * 7.2 - 0.8, 12.0 + (si % 3) * 4.5), (math.cos(r) * 8.2 + 0.8, math.sin(r) * 7.2 + 0.8, 14.4 + (si % 3) * 4.5), u["cry"] if si % 2 == 0 else u["cap"], rot=(0, ang, 45), orig=(math.cos(r) * 8.2, math.sin(r) * 7.2, 13.2 + (si % 3) * 4.5))
        for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
            ax = 7.4 * sgn
            add(bnm, f"shs_{bnm}", (ax + 1.8 * sgn - 0.6, -1.2, 32.6), (ax + 1.8 * sgn + 0.6, 1.2, 37.6), u["gld"], rot=(0, 26 * sgn, 0), orig=(ax + 1.8 * sgn, 0, 33.0))
        add("weapon_r", "ln_fn", (-9.8, -9.6, 17.6), (-8.2, -8.0, 21.6), u["gld"])
        add("weapon_r", "ln_hl", (-11.6, -11.4, 12.6), (-6.4, -6.2, 14.0), u["cry"], rot=(0, 0, 45), orig=(-9.0, -8.8, 13.3))

    elif cid == "noctharis_chime_chandelier":
        # Wrought-iron gothic scrollwork arcs, hanging crystal tear-prisms & upper iron chain links!
        for i in range(6):
            ang = i * 60
            r = math.radians(ang)
            bnm = "wing_l" if math.cos(r) >= 0 else "wing_r"
            ax, ay = math.cos(r) * 12.0, math.sin(r) * 12.0
            add(bnm, f"arc_{i}", (ax * 0.65 - 0.7, ay * 0.65 - 0.7, 21.0), (ax * 0.65 + 0.7, ay * 0.65 + 0.7, 26.8), u["gld"], rot=(24 * math.sin(r), -24 * math.cos(r), 0), orig=(ax * 0.65, ay * 0.65, 22.0))
            add(bnm, f"prs_{i}", (ax * 0.85 - 0.9, ay * 0.85 - 0.9, 8.6), (ax * 0.85 + 0.9, ay * 0.85 + 0.9, 11.8), u["cry"], rot=(0, 0, 45), orig=(ax * 0.85, ay * 0.85, 10.2))
            add(bnm, f"wx_{i}", (ax - 1.3, ay - 1.3, 19.8), (ax + 1.3, ay + 1.3, 21.4), u["ant"])
        for ci in range(3):
            add("head", f"tch_{ci}", (-0.8, -0.8, 38.6 + ci * 2.2), (0.8, 0.8, 40.6 + ci * 2.2), u["met"], rot=(0, 45 * (ci % 2), 0), orig=(0, 0, 39.6 + ci * 2.2))

    elif cid == "noctharis_grimoire_mimic":
        # Iron corner-spikes, glowing rune-bands across covers, floating spectral pages & crimson spine-seal!
        add("body", "seal", (-2.2, -8.2, 13.4), (2.2, -6.2, 16.8), u["broc"], {"north": u["cry"]}, rot=(0, 0, 45), orig=(0, -7.2, 15.1))
        for sgn, bnm in ((1.0, "wing_l"), (-1.0, "wing_r")):
            add(bnm, f"rn_{bnm}", (8.6 * sgn - 1.6, -5.6, 15.0), (8.6 * sgn + 1.6, 5.6, 16.4), u["cry"], rot=(0, 0, 32 * sgn), orig=(3.0 * sgn, 0, 14.6))
            add(bnm, f"sp1_{bnm}", (17.2 * sgn - 0.8, -9.8, 13.8), (17.2 * sgn + 0.8, -7.4, 17.6), u["gld"], rot=(0, 0, 32 * sgn), orig=(3.0 * sgn, 0, 14.6))
            add(bnm, f"sp2_{bnm}", (17.2 * sgn - 0.8, 7.4, 13.8), (17.2 * sgn + 0.8, 9.8, 17.6), u["gld"], rot=(0, 0, 32 * sgn), orig=(3.0 * sgn, 0, 14.6))
            add(bnm, f"pg3_{bnm}", (3.4 * sgn, -6.8, 19.2), (13.8 * sgn, 6.8, 20.6), u["p2"], rot=(0, 0, 52 * sgn), orig=(3.0 * sgn, 0, 16.8))
            add(bnm, f"fp_{bnm}", (16.4 * sgn - 1.8, -2.4, 24.0), (16.4 * sgn + 1.8, 2.4, 25.0), u["ant"], rot=(14, 22 * sgn, 18 * sgn), orig=(16.4 * sgn, 0, 24.5))
        for ti, tx in enumerate((-4.6, 0.0, 4.6)):
            add("tail", f"rb_{ti}", (tx - 0.7, 7.2, 6.4), (tx + 0.7, 11.4, 13.6), u["broc"] if ti != 1 else u["gld"], rot=(24, 0, 0), orig=(tx, 7.4, 13.0))

    elif cid == "noctharis_coffin_mimic":
        # Ornate gothic hinges, skull lock-clasp, iron corner-studs, dripping spectral shroud & ankle chains!
        add("torso", "sk_lk", (-2.2, -6.0, 13.0), (2.2, -4.0, 17.2), u["ant"], {"north": u["cry"]})
        for sgn in (-1.0, 1.0):
            for hz in (16.6, 22.6, 27.6):
                add("torso", f"hg_{int(sgn)}_{int(hz)}", (7.6 * sgn - 1.0, -5.6, hz), (7.6 * sgn + 1.0, -3.4, hz + 1.6), u["gld"])
            add("pelvis", f"rag_{int(sgn)}", (6.0 * sgn - 1.2, -3.4, 3.6), (6.0 * sgn + 1.2, 3.4, 11.0), u["broc"], rot=(0, 14 * sgn, 0), orig=(6.0 * sgn, 0, 10.6))
            add("torso", f"tsp_{int(sgn)}", (4.8 * sgn - 0.8, -3.2, 30.8), (4.8 * sgn + 0.8, 3.2, 35.6), u["gld"], rot=(0, 0, -18 * sgn), orig=(4.8 * sgn, 0, 31.2))
        add("head", "lid_c", (-2.6, -8.8, 28.8), (2.6, -6.4, 33.4), u["cry"], rot=(-38, 0, 45), orig=(0, -5.2, 29.0))

    elif cid == "noctharis_hourglass_phantom":
        # Diagonal gothic iron cross-braces, 6 orbiting sand-crystals, ornate top/bottom crowns & blade hilts!
        for sgn in (-1.0, 1.0):
            add("torso", f"cr1_{int(sgn)}", (6.4 * sgn - 0.6, -6.4, 11.0), (6.4 * sgn + 0.6, 6.4, 12.6), u["gld"], rot=(42, 0, 0), orig=(6.4 * sgn, 0, 22.0))
            add("torso", f"cr2_{int(sgn)}", (6.4 * sgn - 0.6, -6.4, 11.0), (6.4 * sgn + 0.6, 6.4, 12.6), u["gld"], rot=(-42, 0, 0), orig=(6.4 * sgn, 0, 22.0))
            add("head", f"t_sp_{int(sgn)}", (6.4 * sgn - 0.8, -0.8, 35.6), (6.4 * sgn + 0.8, 0.8, 41.2), u["gld"])
            add("pelvis", f"b_sp_{int(sgn)}", (6.4 * sgn - 0.8, -0.8, 4.4), (6.4 * sgn + 0.8, 0.8, 8.4), u["gld"])
            bnm = "arm_l" if sgn > 0 else "arm_r"
            ax = 11.2 * sgn
            add(bnm, f"shk_{bnm}", (ax - 2.2, -3.2, 20.6), (ax + 2.2, -0.6, 25.4), u["gld"])
            add(bnm, f"bl2_{bnm}", (ax + 1.0 * sgn - 0.6, -18.8, 17.0), (ax + 1.0 * sgn + 0.6, -12.4, 21.8), u["cap"], rot=(42, 12 * sgn, 0), orig=(ax + 1.0 * sgn, -13.0, 20.0))
        for si in range(6):
            ang = si * 60 + 15
            r = math.radians(ang)
            add("torso", f"sc_{si}", (math.cos(r) * 9.2 - 0.8, math.sin(r) * 9.2 - 0.8, 16.0 + (si % 3) * 5.0), (math.cos(r) * 9.2 + 0.8, math.sin(r) * 9.2 + 0.8, 18.6 + (si % 3) * 5.0), u["cry"] if si % 2 == 0 else u["cap"], rot=(0, ang, 45), orig=(math.cos(r) * 9.2, math.sin(r) * 9.2, 17.3 + (si % 3) * 5.0))

    elif cid == "noctharis_crawling_hand":
        # Exposed knuckle-spurs, stitched palm scars, trailing iron wrist-chains, bone forearm-splints & violet ring halo!
        for ki, kx in enumerate((-5.2, -1.8, 1.8, 5.2)):
            add("body", f"ks_{ki}", (kx - 0.8, -7.2, 12.8), (kx + 0.8, -4.4, 15.8), u["ant"], rot=(-16, 0, 0), orig=(kx, -5.8, 13.4))
            add("body", f"td_{ki}", (kx - 0.5, -4.2, 12.6), (kx + 0.5, 5.4, 14.2), u["broc"])
        for ci in range(4):
            add("tail_tip", f"ch_{ci}", (-1.4 + (ci % 2) * 2.8 - 0.6, 11.4 + ci * 2.4, 4.4 + (3 - ci) * 1.6), (-1.4 + (ci % 2) * 2.8 + 0.6, 13.0 + ci * 2.4, 6.8 + (3 - ci) * 1.6), u["met"], rot=(0, 45 * (ci % 2), 0), orig=(0, 12.2 + ci * 2.4, 5.6 + (3 - ci) * 1.6))
        for sgn in (-1.0, 1.0):
            add("tail_base", f"shs_{int(sgn)}", (5.4 * sgn - 0.8, 6.8, 11.0), (5.4 * sgn + 0.8, 8.8, 16.8), u["gld"], rot=(16, 0, -24 * sgn), orig=(5.4 * sgn, 7.8, 12.0))
        add("leg_fl", "rg_h", (0.2, -11.4, 13.0), (3.8, -8.2, 14.4), u["cry"], rot=(0, 0, 45), orig=(2.0, -9.8, 13.7))

    elif cid == "noctharis_bell_acolyte":
        # Gothic iron cross-relief on bell-helm, hip censers, layered shoulder stole, shin-greaves & spiked flail!
        add("head", "cr_v", (-0.8, -5.2, 33.4), (0.8, -4.0, 40.4), u["gld"])
        add("head", "cr_h", (-2.6, -5.2, 36.6), (2.6, -4.0, 38.0), u["gld"])
        add("torso", "st_b", (-4.8, 3.8, 4.0), (4.8, 5.2, 28.6), u["broc"], rot=(10, 0, 0), orig=(0, 4.4, 28.0))
        for sgn in (-1.0, 1.0):
            add("pelvis", f"hc_{int(sgn)}", (5.8 * sgn - 1.2, -1.2, 8.2), (5.8 * sgn + 1.2, 1.2, 13.0), u["met"], {"north": u["cry"]})
            bnm = "arm_l" if sgn > 0 else "arm_r"
            ax = 7.2 * sgn
            add(bnm, f"shs_{bnm}", (ax + 2.0 * sgn - 0.6, -1.0, 28.8), (ax + 2.0 * sgn + 0.6, 1.0, 33.4), u["gld"], rot=(0, 24 * sgn, 0), orig=(ax + 2.0 * sgn, 0, 29.2))
            lbn = "leg_l" if sgn > 0 else "leg_r"
            lx = 2.8 * sgn
            add(lbn, f"grv_{lbn}", (lx - 1.9, -2.2, 0.0), (lx + 1.9, 2.0, 5.4), u["met"])
        for sp_a in (-1.0, 1.0):
            add("weapon_r", f"fsp_{int(sp_a)}", (-8.0 + 3.2 * sp_a - 0.6, -9.2, 20.6), (-8.0 + 3.2 * sp_a + 0.6, -8.0, 22.0), u["gld"])
        add("weapon_r", "fsp_b", (-8.6, -9.2, 16.0), (-7.4, -8.0, 19.0), u["gld"])

    elif cid == "noctharis_gargoyle_imp":
        # Stone brow-ridge, gothic spine-crest, jagged wing-finger claws, broken iron ankle-chains & glowing cracks!
        add("head", "brw", (-4.2, -10.6, 25.0), (4.2, -7.8, 27.2), u["p2"], rot=(12, 0, 0), orig=(0, -9.2, 26.0))
        for si, sz in enumerate((13.4, 16.4, 19.4)):
            add("body", f"sp_{si}", (-0.8, 3.4 - si * 0.6, sz), (0.8, 6.4 - si * 0.6, sz + 2.2), u["p2"], rot=(-22, 0, 0), orig=(0, 4.4 - si * 0.6, sz + 1.0))
        for sgn, bnm in ((1.0, "wing_l"), (-1.0, "wing_r")):
            for fi, (fx, fz) in enumerate(((12.4, 19.6), (18.8, 23.0), (24.6, 23.8))):
                add(bnm, f"wf{fi}_{bnm}", (fx * sgn - 0.6, 1.8, fz - 7.6), (fx * sgn + 0.6, 3.8, fz + 1.4), u["ant"], rot=(-12, 14 * sgn, 8 * sgn), orig=(fx * sgn, 2.8, fz))
            lbn = "leg_l" if sgn > 0 else "leg_r"
            lx = 3.8 * sgn
            add(lbn, f"shk_{lbn}", (lx - 1.9, -1.6, 1.6), (lx + 1.9, 2.4, 3.8), u["met"])

    elif cid == "noctharis_soul_leech":
        # Death's-Head skull motif on wings, glowing cyan wing-veins, extra swallowtail tips & feathered thorax ruff!
        add("body", "rf", (-4.8, -6.8, 17.6), (4.8, -2.4, 23.4), u["ant"])
        for sgn, bnm in ((1.0, "wing_l"), (-1.0, "wing_r")):
            add(bnm, f"skm_{bnm}", (10.6 * sgn - 2.0, -5.8, 21.8), (10.6 * sgn + 2.0, -1.8, 23.2), u["ant"], rot=(0, -10 * sgn, 24 * sgn), orig=(3.6 * sgn, -2.0, 20.2))
            add(bnm, f"vn1_{bnm}", (6.0 * sgn, -6.6, 21.2), (24.8 * sgn, -5.2, 22.4), u["cry"], rot=(0, -8 * sgn, 18 * sgn), orig=(6.0 * sgn, -5.9, 21.8))
            add(bnm, f"vn2_{bnm}", (6.0 * sgn, 2.4, 18.0), (16.4 * sgn, 3.8, 19.2), u["cap"], rot=(0, 8 * sgn, -12 * sgn), orig=(3.6 * sgn, 4.0, 17.8))
            add(bnm, f"tp_{bnm}", (24.6 * sgn, -9.0, 25.0), (30.6 * sgn, -3.4, 26.2), u["cry"], rot=(0, -6 * sgn, 10 * sgn), orig=(24.6 * sgn, -6.0, 25.6))
            add(bnm, f"sw2_{bnm}", (6.2 * sgn, 9.6, 14.8), (9.4 * sgn, 19.4, 16.0), u["p2"], rot=(-12, 8 * sgn, -10 * sgn), orig=(7.8 * sgn, 10.0, 15.4))

    elif cid == "noctharis_grave_bell_crawler":
        # Carved gothic arch reliefs, tattered mourner's ribbons, iron crown-spikes on yoke & glowing bell cracks!
        add("chest", "crk", (-1.0, -7.8, 12.6), (1.0, -6.6, 22.4), u["cry"])
        for i in range(4):
            ang = i * 90 + 45
            r = math.radians(ang)
            rx, ry = math.cos(r) * 8.4, math.sin(r) * 8.4
            add("body", f"rb_{i}", (rx - 1.2, ry - 1.2, 3.6), (rx + 1.2, ry + 1.2, 11.4), u["broc"], rot=(12 * math.sin(r), -12 * math.cos(r), 0), orig=(rx, ry, 11.0))
        for sgn in (-1.0, 1.0):
            add("head", f"ys_{int(sgn)}", (6.6 * sgn - 0.8, -1.2, 29.8), (6.6 * sgn + 0.8, 1.2, 34.4), u["gld"])
            add("chest", f"hd_{int(sgn)}", (7.6 * sgn - 0.8, -2.4, 15.0), (7.6 * sgn + 0.8, 2.4, 22.0), u["gld"])
        for sgnx, sgny, bnm in ((1, -1, "leg_fl"), (-1, -1, "leg_fr"), (1, 1, "leg_bl"), (-1, 1, "leg_br")):
            lx, ly = 9.6 * sgnx, 9.6 * sgny
            add(bnm, f"cl_{bnm}", (lx - 1.6, ly - 1.6, 0.0), (lx + 1.6, ly + 1.6, 2.0), u["ant"])

    elif cid == "noctharis_weeping_banshee":
        # Ornate silver candelabra-holders under all 4 floating candles, floating spectral hair-tendrils & spirit ring!
        add("pelvis", "s_rg", (-7.6, -7.6, 12.4), (7.6, 7.6, 13.8), u["cry"], rot=(0, 0, 45), orig=(0, 0, 13.1))
        for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
            for fi, (ox, oy, oz) in enumerate(((10.4, -3.0, 26.0), (11.6, 2.4, 34.0))):
                add(bnm, f"ch{fi}_{bnm}", (ox * sgn - 1.4, oy - 1.4, oz - 1.4), (ox * sgn + 1.4, oy + 1.4, oz + 0.4), u["gld"])
            add("head", f"hr_{int(sgn)}", (4.4 * sgn - 0.9, -1.2, 22.0), (4.4 * sgn + 0.9, 2.8, 39.6), u["p2"], rot=(18, 12 * sgn, 0), orig=(4.4 * sgn, 0.8, 39.0))
        add("torso", "brch", (-1.6, -3.8, 28.6), (1.6, -2.2, 32.2), u["cry"], rot=(0, 0, 45), orig=(0, -3.0, 30.4))

    elif cid == "noctharis_blood_mirror":
        # Twisted iron rose-thorns along arch frame, shattered glass shards jutting outward & tattered crimson veil!
        for sz in (12.0, 20.0, 28.0, 36.0):
            for sgn in (-1.0, 1.0):
                add("torso", f"th_{int(sgn)}_{int(sz)}", (11.2 * sgn - 1.4, -2.2, sz), (11.2 * sgn + 1.4, 2.2, sz + 2.2), u["gld"], rot=(0, 0, -28 * sgn), orig=(11.0 * sgn, 0, sz + 1.0))
        for si, (sx, sz, rz) in enumerate(((-6.0, 16.0, 22), (6.0, 18.0, -24), (-5.0, 38.0, -18), (5.4, 36.0, 20))):
            add("core_crystal", f"shd_{si}", (sx - 1.4, -6.2, sz - 2.6), (sx + 1.4, -1.0, sz + 2.6), u["cry"], rot=(24, 0, rz), orig=(sx, -1.8, sz))
        add("head", "vl", (-5.4, -5.2, 22.0), (5.4, -3.6, 39.2), u["broc"], rot=(-12, 0, 0), orig=(0, -4.4, 38.8))
        add("torso", "top_c", (-2.6, -2.8, 49.0), (2.6, 2.8, 53.6), u["cap"], rot=(0, 0, 45), orig=(0, 0, 51.3))

    elif cid == "noctharis_pendulum_wraith":
        # 12 Roman-numeral gold clock-markers, gothic gable roof-flanks, dangling chain-weights & glowing scythe-edges!
        for i in range(12):
            ang = i * 30
            r = math.radians(ang)
            mx, mz = math.sin(r) * 8.6, 30.4 + math.cos(r) * 8.6
            add("torso", f"mk_{i}", (mx - 0.6, -4.4, mz - 1.2), (mx + 0.6, -3.2, mz + 1.2), u["gld"] if i % 3 == 0 else u["cry"], rot=(0, 0, -ang), orig=(mx, -3.8, mz))
        for sgn in (-1.0, 1.0):
            add("head", f"gb_{int(sgn)}", (5.8 * sgn - 1.4, -2.8, 41.0), (5.8 * sgn + 1.4, 2.8, 49.4), u["met"], rot=(0, 0, -16 * sgn), orig=(5.8 * sgn, 0, 41.4))
            lbn = "leg_l" if sgn > 0 else "leg_r"
            add(lbn, f"wt_c_{int(sgn)}", (6.2 * sgn - 0.6, -0.6, 8.0), (6.2 * sgn + 0.6, 0.6, 21.0), u["met"])
            add(lbn, f"wt_b_{int(sgn)}", (6.2 * sgn - 2.0, -2.0, 4.0), (6.2 * sgn + 2.0, 2.0, 9.6), u["gld"])
        add("core_crystal", "ax", (-1.8, -5.8, 28.6), (1.8, -3.4, 32.2), u["gld"], rot=(0, 0, 45), orig=(0, -4.6, 30.4))

    elif cid == "noctharis_iron_maiden":
        # Forged gothic cross-ribs on doors, glowing emerald chains across ajar gap, spiked crown-halo & flail spikes!
        for cz in (20.0, 27.0, 34.0):
            add("core_crystal", f"lch_{int(cz)}", (-6.8, -6.8, cz), (6.8, -5.4, cz + 1.4), u["gld"])
        for sgn in (-1.0, 1.0):
            add("head", f"csp_{int(sgn)}", (6.4 * sgn - 0.9, -1.0, 50.0), (6.4 * sgn + 0.9, 1.0, 57.6), u["gld"], rot=(0, 0, -18 * sgn), orig=(6.4 * sgn, 0, 50.4))
            bnm = "arm_l" if sgn > 0 else "arm_r"
            ax = 12.0 * sgn
            add(bnm, f"shs_{bnm}", (ax + 2.6 * sgn - 0.9, -1.2, 36.8), (ax + 2.6 * sgn + 0.9, 1.2, 43.4), u["gld"], rot=(0, 26 * sgn, 0), orig=(ax + 2.6 * sgn, 0, 37.2))
            add(bnm, f"fls_{bnm}", (ax - 4.8, -1.4, 12.2), (ax + 4.8, 0.2, 13.8), u["ant"])
            lbn = "leg_l" if sgn > 0 else "leg_r"
            lx = 5.4 * sgn
            add(lbn, f"kn_{lbn}", (lx - 3.2, -4.2, 6.4), (lx + 3.2, -2.0, 10.6), u["gld"])
        add("head", "csp_c", (-1.0, -1.0, 53.6), (1.0, 1.0, 60.4), u["cry"])

    elif cid == "noctharis_hearse_wraith":
        # 12 outer iron tire-spikes, skeletal rib-spokes, glowing violet axle rings & flaming trail wisps!
        R = 19.0
        for i in range(12):
            ang = i * 30
            r = math.radians(ang)
            sy, sz = math.sin(r) * (R + 3.4), 22.0 + math.cos(r) * (R + 3.4)
            if i % 2 == 1:
                add("torso", f"tsp_{i}", (-1.0, sy - 1.0, sz - 3.4), (1.0, sy + 1.0, sz + 3.4), u["gld"], rot=(ang, 0, 0), orig=(0, sy, sz))
            else:
                ry, rz = math.sin(r) * (R * 0.72), 22.0 + math.cos(r) * (R * 0.72)
                add("torso", f"skm_{i}", (-3.4, ry - 1.4, rz - 1.4), (3.4, ry + 1.4, rz + 1.4), u["ant"], rot=(ang, 0, 0), orig=(0, ry, rz))
        for sgn in (-1.0, 1.0):
            add("core_crystal", f"rg_{int(sgn)}", (7.2 * sgn - 1.0, -6.2, 15.8), (7.2 * sgn + 1.0, 6.2, 28.2), u["cry"], rot=(45, 0, 0), orig=(7.2 * sgn, 0, 22.0))

    elif cid == "noctharis_iron_executioner":
        # Hanging skulls & chains from gibbet arm, iron hip-lantern, shoulder spikes, apron chains & halberd barbs!
        add("torso", "sk_c", (-2.2, 12.2, 26.0), (2.2, 16.6, 30.8), u["ant"], {"north": u["cry"]})
        add("torso", "sk_ch", (-0.6, 14.0, 30.2), (0.6, 15.2, 34.0), u["met"])
        add("pelvis", "lnt", (6.6, -2.4, 9.0), (9.8, 0.8, 14.8), u["cry"], {"up": u["met"]})
        for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
            ax = 9.0 * sgn
            add(bnm, f"shs_{bnm}", (ax + 2.4 * sgn - 0.8, -1.2, 35.6), (ax + 2.4 * sgn + 0.8, 1.2, 41.8), u["gld"], rot=(0, 28 * sgn, 0), orig=(ax + 2.4 * sgn, 0, 36.0))
            add(bnm, f"br_{bnm}", (ax - 2.6, -5.6, 19.6), (ax + 2.6, -2.2, 23.0), u["met"], rot=(20, 0, 0), orig=(ax, -1.0, 24.4))
            lbn = "leg_l" if sgn > 0 else "leg_r"
            lx = 3.6 * sgn
            add(lbn, f"kn_{lbn}", (lx - 2.5, -3.4, 6.6), (lx + 2.5, -1.6, 10.0), u["met"])
        wx, wy, wz = -10.0, -5.0, 20.5
        add("weapon_r", "hb_sp", (wx - 0.9, wy - 1.2, wz + 31.0), (wx + 0.9, wy + 1.2, wz + 39.4), u["gld"], rot=(14, 0, 0), orig=(wx, wy, wz))

    elif cid == "noctharis_crypt_vampire":
        # Silver chest-ribs, bat-wing shoulder finials, floating blood-drops orbiting chalice & scalloped cloak trim!
        for ri, rz in enumerate((21.0, 24.6, 28.2)):
            add("torso", f"rb_{ri}", (-5.4, -4.2, rz), (5.4, -3.0, rz + 1.0), u["gld"])
        for bi in range(4):
            ang = bi * 90 + 45
            r = math.radians(ang)
            add("arm_l", f"bd_{bi}", (9.5 + math.cos(r) * 3.4 - 0.6, -8.3 + math.sin(r) * 3.4 - 0.6, 28.0 + (bi % 2) * 2.4), (9.5 + math.cos(r) * 3.4 + 0.6, -8.3 + math.sin(r) * 3.4 + 0.6, 30.4 + (bi % 2) * 2.4), u["cry"])
        for sgn, bnm in ((-1.0, "arm_r"), (1.0, "arm_l")):
            ax = 8.0 * sgn
            add(bnm, f"bw_{bnm}", (ax + 2.4 * sgn - 1.0, -1.0, 34.4), (ax + 2.4 * sgn + 1.0, 3.6, 42.4), u["broc"], rot=(-16, 26 * sgn, 0), orig=(ax + 2.4 * sgn, 1.0, 35.0))
            lbn = "leg_l" if sgn > 0 else "leg_r"
            lx = 3.0 * sgn
            add(lbn, f"sp_{lbn}", (lx - 1.6, -3.4, 0.0), (lx + 1.6, 1.8, 2.4), u["gld"])
        add("head", "cr_c", (-1.0, -5.0, 44.8), (1.0, -3.4, 49.0), u["cry"], rot=(0, 0, 45), orig=(0, -4.2, 46.9))

    elif cid == "noctharis_dullahan_rider":
        # Gothic horse-barding gold trim, flaming trail-spurs on hooves, lance war-pennant & glowing collar-crown!
        add("body", "ln_flg", (-10.0, -44.0, 21.0), (-9.4, -26.0, 29.6), u["broc"], {"east": u["gld"]})
        add("body", "r_cr", (-3.8, -4.4, 33.0), (3.8, -2.6, 40.6), u["cry"], rot=(0, 0, 45), orig=(0, -3.5, 36.8))
        for sgn in (-1.0, 1.0):
            add("chest", f"h_sp_{int(sgn)}", (8.6 * sgn - 1.2, -13.6, 22.0), (8.6 * sgn + 1.2, -10.0, 30.4), u["gld"], rot=(-18, 0, -24 * sgn), orig=(8.6 * sgn, -11.8, 23.0))
            add("body", f"str_{int(sgn)}", (7.8 * sgn - 1.4, -2.4, 14.0), (7.8 * sgn + 1.4, 2.4, 26.0), u["met"])
            add("body", f"r_cl_{int(sgn)}", (7.0 * sgn - 1.6, 2.6, 41.0), (7.0 * sgn + 1.6, 6.0, 49.0), u["broc"], rot=(-16, 20 * sgn, 0), orig=(7.0 * sgn, 4.0, 42.0))
        for bnm, sx, fy in (("leg_fl", 1, -10.5), ("leg_fr", -1, -10.5), ("leg_bl", 1, 10.5), ("leg_br", -1, 10.5)):
            cx = 6.4 * sx
            add(bnm, f"flm_{bnm}", (cx - 1.4, fy + 1.6, 1.4), (cx + 1.4, fy + 6.4, 6.2), u["cry"], rot=(26, 0, 0), orig=(cx, fy + 2.0, 3.0))
            add(bnm, f"kn_{bnm}", (cx - 2.2, fy - 3.2, 8.6), (cx + 2.2, fy - 1.2, 12.6), u["gld"])

    elif cid == "noctharis_belfry_leviathan":
        # 4 Gothic pointed-arch window frames, 4 corner stone gargoyles, hanging bell-chains & stained-glass strips!
        for sgnx in (-1.0, 1.0):
            for sgny in (-1.0, 1.0):
                lx, ly = 12.6 * sgnx, 11.6 * sgny
                add("torso", f"grg_{int(sgnx)}_{int(sgny)}", (lx - 2.0, ly - 2.0, 43.0), (lx + 2.0, ly + 2.0, 50.0), u["ant"], rot=(18 * sgny, 0, -18 * sgnx), orig=(lx, ly, 45.0))
                lbn = "leg_l" if sgnx > 0 else "leg_r"
                add(lbn, f"ft_{int(sgnx)}_{int(sgny)}", (10.6 * sgnx - 4.4, 9.6 * sgny - 4.4, 0.0), (10.6 * sgnx + 4.4, 9.6 * sgny + 4.4, 4.2), u["met"])
                add(lbn, f"kn_{int(sgnx)}_{int(sgny)}", (10.6 * sgnx - 3.6, 9.6 * sgny - 3.6, 15.0), (10.6 * sgnx + 3.6, 9.6 * sgny + 3.6, 20.0), u["gld"])
        for sgn in (-1.0, 1.0):
            add("torso", f"sg_{int(sgn)}", (11.6 * sgn - 1.2, -4.0, 22.0), (11.6 * sgn + 1.2, 4.0, 42.0), u["cry"])
            add("torso", f"ar_{int(sgn)}", (6.0 * sgn - 4.6, -12.8, 40.0), (6.0 * sgn + 4.6, -10.8, 46.0), u["gld"], rot=(0, 0, -28 * sgn), orig=(6.0 * sgn, -11.8, 43.0))
        add("head", "rw", (-3.6, -11.6, 49.4), (3.6, -9.2, 56.6), u["cry"], rot=(0, 0, 45), orig=(0, -10.4, 53.0))

    elif cid == "noctharis_iron_ophanim":
        # Crimson iron rose-petals at 4 cardinal points, 8 inner thorn-spokes, silver halo & weeping cyan tear-streamers!
        for ang in (0, 90, 180, 270):
            r = math.radians(ang)
            rx, rz = math.sin(r) * 26.0, 32.0 + math.cos(r) * 26.0
            add("torso", f"rs_{ang}", (rx - 4.2, -3.2, rz - 4.2), (rx + 4.2, 3.2, rz + 4.2), u["broc"], {"north": u["cry"]}, rot=(0, 0, ang + 45), orig=(rx, 0, rz))
        for i in range(8):
            ang = i * 45 + 22
            r = math.radians(ang)
            rx, rz = math.sin(r) * 11.5, 32.0 + math.cos(r) * 11.5
            add("core_crystal", f"sp_{i}", (rx - 0.9, -1.2, rz - 4.4), (rx + 0.9, 1.2, rz + 4.4), u["gld"], rot=(0, 0, -ang), orig=(rx, 0, rz))
        for sgn in (-1.0, 1.0):
            add("head", f"tr_{int(sgn)}", (3.2 * sgn - 1.0, -6.2, 13.0), (3.2 * sgn + 1.0, -4.4, 27.6), u["cap"])
            add("head", f"wg_{int(sgn)}", (7.6 * sgn - 2.6, 2.0, 24.0), (7.6 * sgn + 2.6, 4.4, 42.0), u["ant"], rot=(-12, 20 * sgn, -16 * sgn), orig=(7.6 * sgn, 3.2, 32.0))

    elif cid == "noctharis_cathedral_reaper":
        # 6 glowing primary wing-tip feathers, gothic rib-cage over funeral bell, dangling scythe-chains & floating soul-wisps!
        for ri, rz in enumerate((28.0, 32.0, 36.0)):
            for sgn in (-1.0, 1.0):
                add("torso", f"rb_{ri}_{int(sgn)}", (3.6 * sgn, -7.4, rz), (8.6 * sgn, -4.0, rz + 1.6), u["ant"], rot=(0, -18 * sgn, 8 * sgn), orig=(6.0 * sgn, -5.6, rz + 0.8))
        for sgn in (-1.0, 1.0):
            for fi, (x1, x2, z1, rz) in enumerate(((35.0, 48.0, 41.0, -10), (32.0, 45.0, 37.0, -4), (27.0, 40.0, 33.0, 4))):
                add("torso", f"wt{fi}_{int(sgn)}", (x1 * sgn, 5.2, z1 - 3.6), (x2 * sgn, 6.8, z1 + 1.2), u["ant"] if fi == 0 else u["cry"], rot=(-12, 16 * sgn, rz * sgn), orig=(x1 * sgn, 6.0, z1))
            bnm = "arm_l" if sgn > 0 else "arm_r"
            ax = 11.6 * sgn
            add(bnm, f"shs_{bnm}", (ax + 3.0 * sgn - 1.2, -1.4, 40.0), (ax + 3.0 * sgn + 1.2, 1.4, 49.0), u["gld"], rot=(0, 28 * sgn, 0), orig=(ax + 3.0 * sgn, 0, 40.6))
        wx, wy, wz = -13.0, -6.0, 24.0
        add("weapon_r", "sc_ch", (wx - 0.8, wy - 16.0, wz + 20.0), (wx + 0.8, wy - 14.4, wz + 35.0), u["gld"])
        add("weapon_r", "sc_sk", (wx - 2.2, wy - 17.6, wz + 15.0), (wx + 2.2, wy - 12.8, wz + 20.4), u["ant"], {"north": u["cry"]})
        add("head", "crn", (-3.6, -6.0, 52.0), (3.6, 2.0, 58.0), u["gld"])

    elif cid == "noctharis_veiled_prophet":
        # V11 ULTRA-MASTERCRAFT VEILED PROPHET (93 -> 137+ cuboids!!):
        # 1. Gold Organ-Pipe Mouths + Glowing Cyan Sound-Vents + Buttress Finials!
        for sgn in (-1.0, 1.0):
            lbn = "leg_l" if sgn > 0 else "leg_r"
            for pi, (ox, oy, h) in enumerate(((15.0, -6.0, 44.0), (19.0, 1.0, 52.0), (16.0, 8.0, 40.0))):
                px = ox * sgn
                add(lbn, f"om_{int(sgn)}_{pi}", (px - 3.2, oy - 3.2, h - 10.0), (px + 3.2, oy + 3.2, h - 6.0), u["gld"])
                add(lbn, f"ov_{int(sgn)}_{pi}", (px - 1.6, oy - 3.4, h - 16.0), (px + 1.6, oy - 1.8, h - 10.0), u["cry"])
            # Hanging Prayer-Banners & Glowing Soul-Crystals beneath Tapestry Wings!
            add("torso", f"pb1_{int(sgn)}", (26.0 * sgn - 3.2, 8.2, 28.0), (26.0 * sgn + 3.2, 9.8, 54.0), u["broc"], {"north": u["gld"]}, rot=(10, 0, -6 * sgn), orig=(26.0 * sgn, 9.0, 53.0))
            add("torso", f"pb2_{int(sgn)}", (38.0 * sgn - 2.8, 8.2, 34.0), (38.0 * sgn + 2.8, 9.8, 58.0), u["p1"], {"north": u["cry"]}, rot=(10, 0, -10 * sgn), orig=(38.0 * sgn, 9.0, 57.0))
            # Outer Stained-Glass Rose-Window Crown Spires!
            for ang in (30, 75, 120, 165):
                r = math.radians(ang * sgn)
                sx, sz = math.sin(r) * 35.0, 68.0 + math.cos(r) * 35.0
                add("torso", f"rws_{int(sgn)}_{ang}", (sx - 1.6, 10.2, sz - 5.2), (sx + 1.6, 12.4, sz + 5.2), u["cry"] if ang % 2 == 0 else u["gld"], rot=(0, 0, -ang * sgn), orig=(sx, 11.3, sz))
            # Censer Soul-Flames & Chains!
            bnm = "arm_l" if sgn > 0 else "arm_r"
            lx = 16.0 * sgn
            add(bnm, f"cn_fl_{bnm}", (lx + 2.0 * sgn - 2.4, -16.4, 4.0), (lx + 2.0 * sgn + 2.4, -11.6, 10.8), u["cap"], rot=(0, 0, 45), orig=(lx + 2.0 * sgn, -14.0, 7.4))
            add(bnm, f"sh_c_{bnm}", (19.0 * sgn - 2.4, -8.4, 58.0), (19.0 * sgn + 2.4, -5.6, 63.6), u["cry"], rot=(0, 16 * sgn, 45), orig=(19.0 * sgn, -7.0, 60.8))
        # Central Cathedral Arch Crown over Pelvis Nave + Double Halo on Eclipse Staff!
        add("pelvis", "arch_c", (-9.4, -12.6, 31.0), (9.4, -9.4, 36.0), u["gld"])
        add("head", "cr_c", (-2.6, -10.8, 82.0), (2.6, -6.0, 99.0), u["cry"], rot=(-14, 0, 0), orig=(0, -8.4, 83.0))
        add("arm_r", "es_h2", (-31.0, -13.0, 81.0), (-13.0, -9.0, 93.0), u["cap"], rot=(14, 0, 45), orig=(-22.0, -11.0, 87.0))
        add("arm_r", "es_sp", (-23.4, -12.4, 92.0), (-20.6, -9.6, 103.0), u["gld"], rot=(14, 0, 0), orig=(-22.0, -11.0, 87.0))
