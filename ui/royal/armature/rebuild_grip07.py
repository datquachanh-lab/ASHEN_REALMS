"""Reconstruct the pinned Grip07 pack from Foundry and the lossless Slate atlas source."""
import json
import lzma
import struct
import sys
import tempfile
import zipfile
import zlib
from itertools import product
from pathlib import Path

from blade_grip import BLADES, RACES, transform
from grip07 import KEYS, digest, fit

HERE = Path(__file__).resolve().parent
SOURCE = HERE / 'slate_source'
FOUNDRY = HERE.parent / 'AshenRoyalFoundry.zip'
RASTER = SOURCE / 'sentinel.rgba.xz'
EXPECTED = 'eb305504a5d7abb46db28f24b3e0b12266b2fee7474236e69553b2962e02e1c7'
SHADERS = ('assets/ashen/shaders/core/armature.fsh',
           'assets/ashen/shaders/core/armature.vsh',
           'assets/minecraft/shaders/core/rendertype_armor_cutout_no_cull.json')


def texture(rows, height):
    width = 2 * height
    data = rows.read((4 * width + 1) * height)
    if len(data) != (4 * width + 1) * height or any(data[::4 * width + 1]):
        raise ValueError('Unexpected RGBA scanline layout')

    def chunk(tag, value):
        return struct.pack('>I', len(value)) + tag + value + struct.pack('>I', zlib.crc32(tag + value))

    header = struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0)
    return (bytes.fromhex('89504e470d0a1a0a') + chunk(b'IHDR', header)
            + chunk(b'IDAT', zlib.compress(data, 6)) + chunk(b'IEND', b''))


def build(output):
    if output.exists() or output.is_symlink():
        raise FileExistsError(output)
    if not __debug__:
        raise ValueError('Keep Python assertions enabled')
    if digest(FOUNDRY) != 'ec1c06cea33390e4b1019e230a3364641d99bd9ab6b837d8f0060181c268bdba':
        raise ValueError('Foundry hash mismatch')
    if digest(RASTER) != 'c12d24dbdab195fe89eaa3c90f8814200c5c21614d7d16b4ae1852ad941ea9f9':
        raise ValueError('Slate hash mismatch')
    overlay = {k:(SOURCE / Path(k).name).read_bytes() for k in SHADERS}
    textures = {}
    for race, role, tier in product(RACES, ('arcanist','ranger','vanguard','warden'), range(1,8)):
        name = f'sentinel/{race}_{role}_t{tier}'
        layers = {}
        for layer,h in [('humanoid',672),('humanoid_leggings',352)]:
            layers[layer] = [{'texture':'ashen:'+name}]
            textures[f'assets/ashen/textures/entity/equipment/{layer}/{name}.png'] = h
        overlay['assets/ashen/equipment/'+name+'.json'] = json.dumps(
            {'layers':layers},separators=(',',':')).encode()
    output.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as scratch:
        staged = Path(scratch) / 'pack.zip'
        with zipfile.ZipFile(FOUNDRY) as base, lzma.open(RASTER) as rows, zipfile.ZipFile(staged,'x') as result:
            entries = set(base.namelist()) | set(overlay) | set(textures)
            assert len(entries)==6312 and set(KEYS)<=set(base.namelist())
            for key in sorted(entries):
                if key in textures:
                    data = texture(rows,textures[key])
                elif key in overlay:
                    data = overlay[key]
                else:
                    data = base.read(key)
                    if key in KEYS:
                        kind = KEYS[key][1]
                        model = json.loads(data)
                        if kind in BLADES:
                            transform(model,kind)
                        fit(model,kind)
                        data = json.dumps(model,separators=(',',':')).encode()
                result.writestr(zipfile.ZipInfo(key),data,zipfile.ZIP_DEFLATED,6)
            if rows.read(1):
                raise ValueError('Unexpected trailing scanlines')
        actual = digest(staged)
        if actual != EXPECTED:
            raise ValueError(f'Unapproved output {actual}, zlib {zlib.ZLIB_RUNTIME_VERSION}')
        # Publish only verified bytes, with atomic no-replace semantics.
        output.hardlink_to(staged)
    print(EXPECTED, output)


if __name__=='__main__':
    if len(sys.argv)!=2:
        raise SystemExit('Usage: python -B rebuild_grip07.py NEW_ZIP_PATH')
    build(Path(sys.argv[1]))
