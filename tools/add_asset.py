#!/usr/bin/env python3
"""Add (or replace) a shipped asset: copy a file into moba/assets/game/<group>/ and point a manifest key at it.

usage: add_asset.py <group> <key> <source file> [name]
  e.g. add_asset.py map monolithGlbB64 assets/props/monolith/monolith_game.glb monolith.glb
The manifest entry gets the file's content hash (v), so browsers fetch the new copy. Images (.jpg/.png) are marked
url: true (loaded by the texture loader); everything else is fetched as bytes. Prints a reminder for the code side
(the key has to be read somewhere, e.g. boot.js loadMapModels)."""
import sys, os, re, json, hashlib, shutil

MOBA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) < 4:
    sys.exit(__doc__)
group, key, src = sys.argv[1], sys.argv[2], sys.argv[3]
name = sys.argv[4] if len(sys.argv) > 4 else os.path.basename(src)
gdir = os.path.join(MOBA, 'assets', 'game', group)
man = os.path.join(gdir, 'manifest.js')
if not os.path.exists(man):
    sys.exit('no manifest at ' + man)
data = open(src if os.path.isabs(src) else os.path.join(os.getcwd(), src), 'rb').read()
if len(data) > 15 * 1024 * 1024:
    sys.exit('%s is %.1f MB: over the 15 MB commit limit, slim it first' % (src, len(data) / 1048576))
open(os.path.join(gdir, name), 'wb').write(data)
entry = {'file': name, 'v': hashlib.sha1(data).hexdigest()[:8]}
if name.lower().endswith(('.jpg', '.jpeg', '.png')):
    entry['url'] = True
text = open(man).read()
line = '  %s: %s' % (key, json.dumps(entry))
pat = re.compile(r'^  %s: \{[^\n]*\}' % re.escape(key), re.M)
if pat.search(text):
    text = pat.sub(lambda m: line, text, count=1)
    print('replaced', key)
else:
    # append to the first global's object (before its closing '};')
    i = text.index('\n};')
    text = text[:i].rstrip() + ',\n' + line + text[i:]
    print('added', key)
open(man, 'w').write(text)
print('%s -> assets/game/%s/%s (%.0f KB, v %s)' % (src, group, name, len(data) / 1024, entry['v']))
