"""Find missing, blank and unusable maps in exported files."""
import base64
import io
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from glb_maps import faults, inspect


def png(*colours):
    im = Image.new('RGB', (2, 1))
    im.putdata([colours[0], colours[-1]])
    out = io.BytesIO()
    im.save(out, 'PNG')
    return out.getvalue()


def document():
    """Stone has every map, glass has none and wood has colour alone."""
    pictures = [png((90, 90, 90), (120, 120, 120)), png((100, 128, 255), (150, 120, 255)),
                png((60, 90, 0), (200, 180, 0))]
    uris = ['data:image/png;base64,'+base64.b64encode(p).decode() for p in pictures]
    uv = dict(POSITION=0, TEXCOORD_0=1)
    return dict(asset=dict(version='2.0'), images=[dict(uri=u) for u in uris],
                textures=[dict(source=i) for i in range(3)],
                materials=[dict(name='stone', normalTexture=dict(index=1), occlusionTexture=dict(index=2),
                                pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),
                                                          metallicRoughnessTexture=dict(index=2))),
                           dict(name='glass'),
                           dict(name='wood', pbrMetallicRoughness=dict(baseColorTexture=dict(index=0))),
                           dict(name='unused')],
                meshes=[dict(primitives=[dict(attributes=dict(uv), material=i) for i in range(3)])])


class Maps(unittest.TestCase):
    needed = ('normal', 'roughness', 'occlusion')

    def rows(self, doc):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'a.gltf'
            path.write_text(json.dumps(doc))
            return inspect(path)

    def test_missing(self):
        rows = self.rows(document())
        self.assertEqual([r['material'] for r in rows], ['stone', 'glass', 'wood'])
        self.assertFalse(rows[0]['tangents'])
        self.assertEqual(faults(rows, self.needed, ['stone']), [])
        self.assertEqual(faults(rows, self.needed, ['stone', 'wood']),
                         [f'wood: no {k} map' for k in self.needed])
        self.assertEqual(len(faults(rows, self.needed, [])), 6)
        with self.assertRaisesRegex(ValueError, 'brick'):
            faults(rows, self.needed, ['brick'])

    def test_blank_and_coordinates(self):
        doc = document()
        # Roughness varies here while the occlusion channel holds one value.
        doc['images'][2]['uri'] = 'data:image/png;base64,'+base64.b64encode(png((255, 90, 0), (255, 180, 0))).decode()
        self.assertEqual(faults(self.rows(doc), self.needed, ['stone']), ['stone: the occlusion map is blank'])
        doc = document()
        doc['materials'][0]['normalTexture']['texCoord'] = 1
        self.assertEqual(faults(self.rows(doc), self.needed, ['stone']),
                         ['stone: the normal map has no texture coordinates'])
        doc = document()
        doc['images'][1]['uri'] = 'data:image/ktx2;base64,'+base64.b64encode(b'not readable').decode()
        row = self.rows(doc)[0]
        self.assertEqual((row['unread'], row['blank']), (['normal'], []))

    def test_binary_command(self):
        doc = document()
        data = png((0, 0, 0), (9, 9, 9))
        doc['images'][0] = dict(bufferView=0, mimeType='image/png')
        doc['bufferViews'] = [dict(buffer=0, byteOffset=4, byteLength=len(data))]
        doc['buffers'] = [dict(byteLength=len(data)+4)]
        body = json.dumps(doc).encode()
        body += b' '*(-len(body) % 4)
        extra = b'\0'*4+data
        extra += b'\0'*(-len(extra) % 4)
        raw = struct.pack('<II', len(body), 0x4E4F534A)+body+struct.pack('<II', len(extra), 0x004E4942)+extra
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'a.glb'
            path.write_bytes(b'glTF'+struct.pack('<II', 2, 12+len(raw))+raw)

            def run(*args):
                return subprocess.run([sys.executable, '-B', str(ROOT/'scripts/glb_maps.py'), str(path), *args],
                                      capture_output=True, text=True)
            good = run('--need', *self.needed, '--only', 'stone')
            self.assertEqual(good.returncode, 0, good.stderr)
            self.assertIn('No tangents', good.stdout)
            bad = run('--need', 'colour', 'normal', '--only', 'wood')
            self.assertEqual(bad.returncode, 1)
            self.assertIn('MISSING wood: no normal map', bad.stdout)
            path.write_bytes(b'glTF')
            self.assertEqual(run().returncode, 2)


if __name__ == '__main__':
    unittest.main()
