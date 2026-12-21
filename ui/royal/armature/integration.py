"""Build only the optional local test pack. Run from the review worktree."""
from hashlib import sha1, sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

root = Path('.runtime_sandbox/m35_armature')
base = Path('review/scale-04b/regalia/study/native/AshenRoyalRegalia.zip')
import sys
split = '--split' in sys.argv
patch = root/('split' if split else 'compact')/'V5-wear-local.zip'
out = root/('split' if split else 'integration')/'AshenRoyalRegalia.zip'
out.parent.mkdir(exist_ok=True)
assert sha1(base.read_bytes()).hexdigest() == '1cf05c6a6451608ff6654910b1de2f90148323a5'
assert sha256(patch.read_bytes()).hexdigest() == ('24ca155e917c957a141a5e318dd1e730b546c9dce365d1954b7f4df5fa2b7f76' if split else 'd311199c36c8f6d5b8a696176c0ac0d6a83abb20f8192ef16542be671bbdb958')
textures = {f'assets/ashen/textures/entity/equipment/{layer}/sentinel/human_vanguard_t1.png'
            for layer in ('humanoid','humanoid_leggings')}
program = {'assets/minecraft/shaders/core/rendertype_armor_cutout_no_cull.json',
           'assets/ashen/shaders/core/armature.vsh','assets/ashen/shaders/core/armature.fsh'}
with ZipFile(base) as old, ZipFile(patch) as new:
    overlay = textures | program
    assert overlay & set(old.namelist()) == textures
    with ZipFile(out,'x') as dest:
        for name in sorted(set(old.namelist()) | overlay):
            dest.writestr(ZipInfo(name), (new if name in overlay else old).read(name), ZIP_DEFLATED, 9)
    with ZipFile(out) as result:
        assert result.testzip() is None
        assert len(result.namelist()) == len(old.namelist()) + 3
        assert all(result.read(n) == old.read(n) for n in old.namelist() if n not in textures)
        assert all(result.read(n) == new.read(n) for n in overlay)
assert out.stat().st_size < 32*1024**2
print(out.stat().st_size,sha1(out.read_bytes()).hexdigest(),sha256(out.read_bytes()).hexdigest())
