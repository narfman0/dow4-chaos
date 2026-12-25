#!/usr/bin/python3
"""Read-only: per mesh primitive of a GLB, the material, bounds, UV range and the brightness of the texels its
vertices sample. Flags primitives that sample (nearly) black or lie outside the 0..1 UV square.

usage: glbtex.py file.glb [...]
"""
import io
import json
import struct
import sys

import numpy as np
from PIL import Image

CT = {5120: 'b', 5121: 'B', 5122: 'h', 5123: 'H', 5125: 'I', 5126: 'f'}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def read(path):
    data = open(path, 'rb').read()
    off, js, binc = 12, None, None
    while off < len(data):
        clen, ctype = struct.unpack_from('<I4s', data, off)
        chunk = data[off + 8: off + 8 + clen]
        if ctype == b'JSON':
            js = json.loads(chunk)
        elif ctype == b'BIN\0':
            binc = chunk
        off += 8 + clen
    return js, binc


def acc(js, binc, i):
    a = js['accessors'][i]
    bv = js['bufferViews'][a['bufferView']]
    n = NC[a['type']]
    dt = np.dtype('<' + CT[a['componentType']])
    start = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    stride = bv.get('byteStride') or dt.itemsize * n
    if stride == dt.itemsize * n:
        return np.frombuffer(binc, dt, a['count'] * n, start).reshape(a['count'], n)
    return np.array([np.frombuffer(binc, dt, n, start + k * stride) for k in range(a['count'])])


def image(js, binc, idx, cache={}):
    key = (id(binc), idx)
    if key not in cache:
        im = js['images'][idx]
        bv = js['bufferViews'][im['bufferView']]
        raw = binc[bv.get('byteOffset', 0): bv.get('byteOffset', 0) + bv['byteLength']]
        cache[key] = np.asarray(Image.open(io.BytesIO(raw)).convert('RGBA')).astype(float)
    return cache[key]


for path in sys.argv[1:]:
    js, binc = read(path)
    name = path.split('/')[-1]
    lo_all, hi_all = None, None
    rows = []
    for n in js['nodes']:
        if 'mesh' not in n:
            continue
        m = js['meshes'][n['mesh']]
        for p in m['primitives']:
            pos = acc(js, binc, p['attributes']['POSITION']).astype(float)
            idx = acc(js, binc, p['indices']).ravel() if 'indices' in p else np.arange(len(pos))
            used = np.unique(idx)
            pos = pos[used]
            lo, hi = pos.min(0), pos.max(0)
            lo_all = lo if lo_all is None else np.minimum(lo_all, lo)
            hi_all = hi if hi_all is None else np.maximum(hi_all, hi)
            mat = js['materials'][p['material']] if 'material' in p else {}
            mname = mat.get('name', '-')
            pbr = mat.get('pbrMetallicRoughness', {})
            tex = pbr.get('baseColorTexture')
            note = ''
            lum = alpha = None
            if tex is not None and 'TEXCOORD_0' in p['attributes']:
                uv = acc(js, binc, p['attributes']['TEXCOORD_0']).astype(float)[used]
                img = image(js, binc, js['textures'][tex['index']]['source'])
                h, w = img.shape[:2]
                outside = float(((uv < -0.01) | (uv > 1.01)).any(1).mean())
                u = np.clip((uv[:, 0] % 1.0) * w, 0, w - 1).astype(int)
                v = np.clip((uv[:, 1] % 1.0) * h, 0, h - 1).astype(int)
                px = img[v, u]
                lum = px[:, :3].mean()
                alpha = px[:, 3].mean()
                dark = float((px[:, :3].max(1) < 8).mean())
                note = 'lum %5.1f alpha %5.1f black %3.0f%% uv-out %3.0f%%' % (lum, alpha, dark * 100, outside * 100)
                if dark > 0.6:
                    note += '  <-- BLACK'
                if alpha < 40:
                    note += '  <-- TRANSPARENT'
            else:
                note = 'no texture, factor %s' % pbr.get('baseColorFactor')
            rows.append('  %-30s %-38s %5d v  x %6.2f..%6.2f up %6.2f..%6.2f z %6.2f..%6.2f  %s %s' % (
                n.get('name'), mname[:38], len(pos), lo[0], hi[0], lo[1], hi[1], lo[2], hi[2],
                mat.get('alphaMode', 'OPAQUE')[:5], note))
    print('== %s  box x %.2f..%.2f  up %.2f..%.2f  z %.2f..%.2f' % (name, lo_all[0], hi_all[0], lo_all[1], hi_all[1], lo_all[2], hi_all[2]))
    only_flag = '--flag' in sys.argv
    for r in rows:
        if not only_flag or '<--' in r:
            print(r)
