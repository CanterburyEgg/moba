#!/usr/bin/env python3
"""Compress every shipped .glb under moba/assets/game/ with gltfpack (meshopt, EXT_meshopt_compression), in place,
then refresh the content hashes (v) in every manifest.js. Files that are already compressed are skipped.

usage: pack_assets.py [--gltfpack PATH] [--dry] [files...]
gltfpack: the npm build lives at ~/.local/gltfpack/node_modules/.bin/gltfpack (needs node on PATH)."""
import sys, os, re, json, glob, hashlib, struct, subprocess, tempfile

MOBA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(MOBA, 'assets', 'game')
args = sys.argv[1:]
GLTFPACK = os.path.expanduser('~/.local/gltfpack/node_modules/.bin/gltfpack')
if '--gltfpack' in args:
    GLTFPACK = args[args.index('--gltfpack') + 1]
DRY = '--dry' in args
files = [a for a in args if a.endswith('.glb')] or sorted(glob.glob(GAME + '/**/*.glb', recursive=True))

def gltf_json(path):
    d = open(path, 'rb').read(20 + 4 * 1024 * 1024)
    n = struct.unpack_from('<I', d, 12)[0]
    return json.loads(d[20:20 + n])

env = dict(os.environ, PATH='/opt/homebrew/bin:' + os.environ.get('PATH', ''))
# rigs converted from FBX ('scene: true' in a manifest) get the game's own material + texture: -kv keeps their UVs
# (gltfpack drops attributes no texture uses, and the converter strips the embedded texture) and -vtf keeps them plain
# floats (quantized UVs rely on a texture transform stored in the GLB's material, which the game replaces)
scene_files = set()
for man in glob.glob(GAME + '/*/manifest.js'):
    for m in re.finditer(r'\{"file": "([^"]+)"[^\n]*"scene": true', open(man).read()):
        scene_files.add(os.path.join(os.path.dirname(man), m.group(1)))
before = after = 0
for f in files:
    f = os.path.abspath(f)
    j = gltf_json(f)
    size0 = os.path.getsize(f)
    before += size0
    if 'EXT_meshopt_compression' in j.get('extensionsUsed', []):
        after += size0
        print('  skip (packed) %s' % os.path.relpath(f, GAME))
        continue
    tmp = tempfile.mktemp(suffix='.glb')
    # -cc: meshopt compression; -kn: keep named nodes (props are positioned by their node structure)
    r = subprocess.run([GLTFPACK, '-i', f, '-o', tmp, '-cc', '-kn'] + (['-vtf', '-kv'] if f in scene_files else []), capture_output=True, text=True, env=env)
    if r.returncode != 0 or not os.path.exists(tmp):
        print('  FAIL %s: %s' % (f, (r.stderr or r.stdout)[-300:]))
        after += size0
        continue
    size1 = os.path.getsize(tmp)
    after += size1
    print('  %-34s %7.0f KB -> %6.0f KB' % (os.path.relpath(f, GAME), size0 / 1024, size1 / 1024))
    if DRY:
        os.remove(tmp)
    else:
        os.replace(tmp, f)

# refresh manifest hashes
for man in glob.glob(GAME + '/*/manifest.js'):
    gdir = os.path.dirname(man)
    text = open(man).read()
    def fix(m):
        e = json.loads(m.group(2))
        p = os.path.join(gdir, e['file'])
        if os.path.exists(p):
            e['v'] = hashlib.sha1(open(p, 'rb').read()).hexdigest()[:8]
        return '  %s: %s' % (m.group(1), json.dumps(e))
    new = re.sub(r'^  ([A-Za-z0-9_]+): (\{"file"[^\n]*\})', fix, text, flags=re.M)
    if new != text and not DRY:
        open(man, 'w').write(new)
print('glb total %.1f MB -> %.1f MB' % (before / 1e6, after / 1e6))
