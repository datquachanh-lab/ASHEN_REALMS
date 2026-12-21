"""Build native combat clips for worlds 04–07. Never assign a model by fallback."""
import hashlib
from motion_assets import derive
import json
import subprocess
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / 'src/main/resources/config'
PIN = '8e9c0727119b4cce42716903985d58aa2031283b'

# Ordered per named skill. The basic attack is always the native attack clip.
PATTERNS = {
    'drakgor': """
bone_vulture dive
desert_raptor rush
dune_hyena bite
dune_mantis flurry
dune_scarab crush
fossil_centipede sweep
horned_lizard bash
razor_boar rush
sand_cobra venom
totem_wisp ray
tribal_shaman curse
tribal_spearman lance
mammoth_brute rush quake
sand_basilisk snare venom
sand_golem bash quake
sand_rhino rush crush
sun_chieftain flare sweep
tribal_berserker flurry bite
bone_leviathan sweep quake erupt ward
dread_scorpion crush rush bite bash
sabretooth_alpha bite dive roar flurry
warlord_chieftain crush spin hook roar
primal_behemoth bite quake sweep flare rush fan erupt crush
""",
    'noctharis': """
bell_acolyte pulse
chime_chandelier fan
coffin_mimic bite
crawling_hand hook
crypt_ghoul flurry
gargoyle_imp dive
grave_bell_crawler quake
grimoire_mimic curse
hourglass_phantom chill
lantern_wraith ray
soul_leech venom
weeping_banshee roar
blood_mirror fan curse
crypt_vampire dive bite
hearse_wraith rush pulse
iron_executioner sweep crush
iron_maiden hook crush
pendulum_wraith sweep chill
belfry_leviathan quake sweep erupt ward
cathedral_reaper sweep pulse hook roar
dullahan_rider rush flare lance bash
iron_ophanim snare flare hook ward
veiled_prophet sweep pulse ray fan curse quake erupt flare
""",
    'draconis': """
ash_cobra venom
basalt_tortoise bash
cinder_imp ray
crystal_crab crush
ember_drakeling fan
flame_jelly flare
frost_basilisk chill
obsidian_salamander bite
prism_moth fan
rune_obelisk snare
scale_sentinel sweep
volt_wyrmling ray
elemental_archon fan pulse
frost_drake chill dive
magma_behemoth crush erupt
obsidian_warden bash sweep
storm_serpent ray spin
volcanic_wyvern dive fan
glacius_leviathan chill fan dive ward
ignis_hydra fan rush bite pulse
obsidian_juggernaut lance rush quake roar
tempest_sovereign fan spin ray flare
crimson_dragon_lord sweep bite quake flare erupt fan pulse crush
""",
    'aetherion': """
astral_stag rush
astrolabe_wisp ray
celestial_owl dive
eclipse_ophanim pulse
fallen_acolyte curse
ivory_sentinel bash
lunar_moth chill
marble_lion bite
nebula_manta sweep
prism_harp fan
solar_phoenix flare
starlight_cherub ray
astral_pegasus dive rush
fallen_seraph sweep hook
radiant_paladin bash flare
star_leviathan quake sweep
valkyrie_justicar lance dive
zodiac_arbiter snare fan
astral_sphinx dive roar bite bash
cosmic_orrery sweep quake snare ward
fallen_archangel flurry spin hook roar
solaris_phoenix fan dive ray pulse
celestial_sentinel sweep bash fan erupt ray flare quake crush
"""
}

def blob(path):
    return subprocess.check_output(['git', 'show', PIN + ':' + path], cwd=ROOT)

def main():
    def design(name):
        return yaml.safe_load(blob('design_workspace/M4_WORLDS_MAP_QUEST_LORE/config/m4_'+name+'.yml'))
    chains=design('quests_progression')['floors']
    cities=design('npcs_cities')['city_npcs']
    loot=yaml.safe_load(blob('asset_workspace/m4_mobs/config/m4_loot_tables.yml'))['loot_tables']
    items=[('ancient_beastbone','primal_essence'),('grave_metal','soul_fragment'),
           ('draconic_scale','elemental_heart'),('astral_alloy','divine_essence')]
    for floor, materials in enumerate(items,4):
        world=f'world_0{floor}'
        npcs=[n for n in cities[world] if n['role'] in ('BLACKSMITH','MAIN_QUEST_GIVER','BOSS_GATEKEEPER')]
        drops={}
        for rank in ('normal','elite','mini_boss','world_guardian'):
            rolls=loot[world+'_'+rank]['rolls'][:3]
            if [r['item'] for r in rolls]!=[*materials,f'upgrade_stone_t{floor}']:
                raise ValueError(world)
            # The smith and final quest use T6 stones for the T7 milestone.
            ids=[f'mat_floor_{2*floor-1:02d}',f'mat_floor_{2*floor:02d}',f'stone_t{min(6,floor)}']
            drops[rank.upper()]=[dict(item=k, chance=r['chance_pct'], low=r['min_qty'], high=r['max_qty'])
                                 for k,r in zip(ids,rolls,strict=True)]
        (CONFIG/(world+'_hunts.json')).write_text(json.dumps(dict(progression=chains[world],npcs=npcs,drops=drops),indent=2)+'\n',encoding='utf8')
    models = yaml.safe_load(blob('asset_workspace/m4_mobs/config/m4_mobs_registry.yml'))['mobs']
    hashes = {key: (int(f), sha) for f,key,sha in
              (row.split() for row in (CONFIG/'mob_models.sha256').read_text('ascii').splitlines())}
    records = {}
    for floor, (prefix, rows) in enumerate(PATTERNS.items(), 4):
        for row in rows.strip().splitlines():
            species, *styles = row.split()
            key = prefix + '_' + species
            model = models[key]
            data = derive(key,blob(model['bbmodel_file']))
            if (key in records or model['world_id'] != f'world_{floor:02d}' or model['bettermodel_id'] != key
                    or hashes[key] != (floor, hashlib.sha256(data).hexdigest())):
                raise ValueError(key)
            animations = json.loads(data)['animations']
            names = model['animation_clips']
            durations = {a['name']: round(a['length'] * 20) for a in animations}
            if (len(durations) != len(animations) or set(durations) != set(names)
                    or names[6] != 'attack' or len(names) != 7 + len(styles)):
                raise ValueError((key, names, durations))
            records[key] = [dict(clip=c, ticks=durations[c], pattern=s)
                            for c, s in zip(names[6:], ['basic', *styles], strict=True)]
    if len(records) != 92 or set(records) != {k for k,(f,_) in hashes.items() if f >= 4}:
        raise ValueError('Incomplete roster')
    (CONFIG/'frontier_moves.json').write_text(json.dumps(records, separators=(',', ':')).replace('],"', '],\n"')+'\n', encoding='utf8')
    print(len(records), 'native models,', sum(map(len,records.values())), 'combat clips')

if __name__ == '__main__':
    main()
