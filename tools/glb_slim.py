#!/usr/bin/env python3
"""Shrink a Hunyuan textured GLB for the game: keep geometry, keep only the base-color texture (resized JPEG),
drop normal/metallic-roughness maps, matte material. usage: glb_slim.py <in.glb> <out.glb> [--tex 1024]"""
import json, struct, sys, os, subprocess, tempfile

def load(path):
    data = open(path, 'rb').read()
    clen = struct.unpack_from('<I', data, 12)[0]
    j = json.loads(data[20:20 + clen])
    off = 20 + clen
    blen = struct.unpack_from('<I', data, off)[0]
    return j, data[off + 8: off + 8 + blen]

def main():
    src, dst = sys.argv[1], sys.argv[2]
    tex_size = int(sys.argv[sys.argv.index('--tex') + 1]) if '--tex' in sys.argv else 1024
    j, binc = load(src)

    # base color image index
    keep_tex = None
    for m in j.get('materials', []):
        pbr = m.setdefault('pbrMetallicRoughness', {})
        bct = pbr.get('baseColorTexture')
        if bct is not None and keep_tex is None:
            keep_tex = bct['index']
        pbr.pop('metallicRoughnessTexture', None)
        m.pop('normalTexture', None)
        m.pop('occlusionTexture', None)
        m.pop('emissiveTexture', None)
        pbr['metallicFactor'] = 0.0
        pbr['roughnessFactor'] = 0.9
    img_idx = j['textures'][keep_tex]['source']
    img = j['images'][img_idx]
    bv = j['bufferViews'][img['bufferView']]
    raw = binc[bv.get('byteOffset', 0): bv.get('byteOffset', 0) + bv['byteLength']]
    with tempfile.TemporaryDirectory() as td:
        pin = os.path.join(td, 'in.' + ('png' if 'png' in img.get('mimeType', '') else 'jpg'))
        pout = os.path.join(td, 'out.jpg')
        open(pin, 'wb').write(raw)
        subprocess.run(['sips', '-Z', str(tex_size), '-s', 'format', 'jpeg', '-s', 'formatOptions', '85', pin, '--out', pout],
                       check=True, capture_output=True)
        jpg = open(pout, 'rb').read()

    # Rebuild buffer: geometry bufferViews (anything not an image) + one new JPEG view
    image_views = {im['bufferView'] for im in j['images'] if 'bufferView' in im}
    new_views, remap, out = [], {}, bytearray()
    for i, v in enumerate(j['bufferViews']):
        if i in image_views:
            continue
        while len(out) % 4:
            out.append(0)
        chunk = binc[v.get('byteOffset', 0): v.get('byteOffset', 0) + v['byteLength']]
        nv = dict(v)
        nv['byteOffset'] = len(out)
        nv['buffer'] = 0
        out += chunk
        remap[i] = len(new_views)
        new_views.append(nv)
    while len(out) % 4:
        out.append(0)
    jpg_view = len(new_views)
    new_views.append({'buffer': 0, 'byteOffset': len(out), 'byteLength': len(jpg)})
    out += jpg
    for a in j['accessors']:
        if 'bufferView' in a:
            a['bufferView'] = remap[a['bufferView']]
    j['bufferViews'] = new_views
    j['images'] = [{'bufferView': jpg_view, 'mimeType': 'image/jpeg'}]
    sampler = j['textures'][keep_tex].get('sampler')
    j['textures'] = [{'source': 0, **({'sampler': sampler} if sampler is not None else {})}]
    for m in j.get('materials', []):
        bct = m['pbrMetallicRoughness'].get('baseColorTexture')
        if bct is not None:
            bct['index'] = 0
    j['buffers'] = [{'byteLength': len(out)}]
    j.pop('extensionsUsed', None) if not j.get('extensionsUsed') else None

    js = json.dumps(j, separators=(',', ':')).encode()
    while len(js) % 4:
        js += b' '
    while len(out) % 4:
        out.append(0)
    total = 12 + 8 + len(js) + 8 + len(out)
    with open(dst, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, total))
        f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack('<II', len(out), 0x004E4942)); f.write(out)
    print(f'{os.path.basename(src)} {os.path.getsize(src)/1e6:.1f}MB -> {os.path.basename(dst)} {os.path.getsize(dst)/1e6:.2f}MB (tex {len(jpg)/1e3:.0f}KB)')

main()
