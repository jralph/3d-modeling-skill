"""List the texture maps an exported GLB or glTF really carries. Fails if a needed one is missing or blank.

  python3 scripts/glb_maps.py house.glb --need normal roughness occlusion --only wood plaster stone
"""
import argparse
import base64
import io
import json
from pathlib import Path
import struct
from urllib.parse import unquote

from detail import need

NAMES = ('colour', 'normal', 'roughness', 'occlusion', 'emissive')


def read(path):
    """Return the glTF document and the binary chunk of a GLB."""
    raw = Path(path).read_bytes()
    if raw[:4] != b'glTF':
        return json.loads(raw.decode('utf8')), None
    need(len(raw) >= 20 and struct.unpack_from('<I', raw, 4)[0] == 2, 'Use a complete glTF 2 file')
    at, doc, binary = 12, None, None
    while at+8 <= len(raw):
        size, kind = struct.unpack_from('<II', raw, at)
        chunk = raw[at+8:at+8+size]
        if kind == 0x4E4F534A:
            doc = json.loads(chunk.decode('utf8'))
        elif kind == 0x004E4942 and binary is None:
            binary = chunk
        at += 8+size
    need(doc is not None, 'No glTF document in this file')
    return doc, binary


def content(uri, folder):
    if uri.startswith('data:'):
        return base64.b64decode(uri.split(',', 1)[1])
    return (folder/unquote(uri)).read_bytes()


def blank(doc, binary, folder, texture, channels):
    """True if the picture holds one flat value, None if this format cannot be read here."""
    from PIL import Image
    index = doc['textures'][texture].get('source')
    if index is None:
        return None
    image = doc['images'][index]
    if 'uri' in image:
        data = content(image['uri'], folder)
    else:
        view = doc['bufferViews'][image['bufferView']]
        buffer = doc['buffers'][view['buffer']]
        source = content(buffer['uri'], folder) if 'uri' in buffer else binary
        data = source[view.get('byteOffset', 0):view.get('byteOffset', 0)+view['byteLength']]
    try:
        with Image.open(io.BytesIO(data)) as im:
            bands = im.convert('RGB').split()
    except OSError:
        return None
    return all(high-low <= 2 for low, high in (bands[c].getextrema() for c in channels))


def inspect(path):
    path = Path(path)
    doc, binary = read(path)
    result = {}
    for mesh in doc.get('meshes', []):
        for part in mesh['primitives']:
            index = part.get('material')
            material = doc['materials'][index] if index is not None else {}
            pbr = material.get('pbrMetallicRoughness', {})
            name = material.get('name') or ('no material' if index is None else f'material {index}')
            slots = dict(colour=(pbr.get('baseColorTexture'), (0, 1, 2)),
                         normal=(material.get('normalTexture'), (0, 1)),
                         roughness=(pbr.get('metallicRoughnessTexture'), (1,)),
                         occlusion=(material.get('occlusionTexture'), (0,)),
                         emissive=(material.get('emissiveTexture'), (0, 1, 2)))
            row = result.setdefault((index, name), dict(material=name, maps={}, blank=[], unread=[],
                                                        no_coordinates=[], tangents=True))
            row['tangents'] &= 'TANGENT' in part['attributes']
            for key, (slot, channels) in slots.items():
                if not slot:
                    continue
                if key not in row['maps']:
                    row['maps'][key] = slot['index']
                    flat = blank(doc, binary, path.parent, slot['index'], channels)
                    if flat is not False:
                        row['blank' if flat else 'unread'].append(key)
                chosen = slot.get('extensions', {}).get('KHR_texture_transform', {}).get('texCoord',
                                                                                         slot.get('texCoord', 0))
                if f'TEXCOORD_{chosen}' not in part['attributes'] and key not in row['no_coordinates']:
                    row['no_coordinates'].append(key)
    return list(result.values())


def faults(rows, needed, only):
    unknown = set(only)-{r['material'] for r in rows}
    need(not unknown, 'No used material called ' + ', '.join(sorted(unknown)))
    found = []
    for row in rows:
        for key in needed if not only or row['material'] in only else ():
            if key not in row['maps']:
                found.append(f'{row["material"]}: no {key} map')
            elif key in row['blank']:
                found.append(f'{row["material"]}: the {key} map is blank')
        found += [f'{row["material"]}: the {key} map has no texture coordinates' for key in row['no_coordinates']]
    return found


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('file', type=Path)
    cli.add_argument('--need', nargs='+', choices=NAMES, default=[], help='Maps the checked materials must have')
    cli.add_argument('--only', nargs='+', default=[], help='Check these materials for needed maps. Default is all')
    args = cli.parse_args()
    try:
        rows = inspect(args.file)
        need(rows, 'No meshes in this file')
        bad = faults(rows, args.need, args.only)
    except (KeyError, IndexError, TypeError, ValueError, OSError) as exc:
        cli.error(f'BLOCKED: {exc!r}')
    for row in rows:
        print(f'{row["material"]}: ' + (', '.join(row['maps']) or 'no maps'))
        if 'normal' in row['maps'] and not row['tangents']:
            print('  No tangents in the file. Check that the engine makes them')
        for key in row['unread']:
            print(f'  Could not read the {key} picture here')
    for item in bad:
        print('MISSING ' + item)
    raise SystemExit(1 if bad else 0)


if __name__ == '__main__':
    main()
