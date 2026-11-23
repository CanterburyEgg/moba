#!/usr/bin/env python3
"""Convert a group's .fbx files to .glb via tools/fbx2glb.html in headless Chrome, then point the manifest at them.

usage: fbx2glb.py <group> [group...] [--port 8091] [--keep-fbx]
Needs a local server running from the folder that contains moba/ (e.g. ~/Documents/GitHub), so the
game is at http://localhost:<port>/moba/ (default port 8091). Run headless Chrome with extensions off: a managed
extension silently blocks js/arena/models.js. After converting, run pack_assets.py to
meshopt-compress the new .glb files. Manifest entries become { file: 'x.glb', v, scene: true }: MobaAssets parses them
up front so the kits' fbxLoader.parse(...) calls get the ready model (see models.js)."""
import sys, os, re, json, base64, hashlib, subprocess, tempfile, time

MOBA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(MOBA, 'assets', 'game')
args = sys.argv[1:]
port = args[args.index('--port') + 1] if '--port' in args else '8091'
keep = '--keep-fbx' in args
groups = [a for a in args if not a.startswith('--') and a != port]
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'

logf = tempfile.mktemp(suffix='.log')
prof = tempfile.mkdtemp(prefix='fbx2glb-')
url = 'http://localhost:%s/moba/tools/fbx2glb.html?groups=%s' % (port, ','.join(groups))
with open(logf, 'w') as lf:
    p = subprocess.Popen([CHROME, '--headless=new', '--user-data-dir=' + prof, '--enable-logging=stderr', '--v=0',
                          '--disable-extensions', '--enable-unsafe-swiftshader', '--use-angle=swiftshader', url], stderr=lf, stdout=subprocess.DEVNULL)
    for _ in range(900):
        time.sleep(1)
        if 'FBXDONE' in open(logf, errors='ignore').read():
            break
    p.kill()
txt = open(logf, errors='ignore').read()
for m in re.finditer(r'FBXERR ([^"]*)', txt):
    print('ERROR', m.group(1)[:500])
chunks = {}
for name, i, n, data in re.findall(r'FBXOUT (\S+) (\d+)/(\d+) ([A-Za-z0-9+/=]+)', txt):
    chunks.setdefault(name, {})[int(i)] = data
    chunks[name]['n'] = int(n)
written = {}
for name, parts in chunks.items():
    n = parts.pop('n')
    if len(parts) != n:
        print('INCOMPLETE', name, len(parts), '/', n)
        continue
    data = base64.b64decode(''.join(parts[i] for i in range(n)))
    open(os.path.join(GAME, name), 'wb').write(data)
    written[name] = data
    print('wrote %-30s %7.0f KB' % (name, len(data) / 1024))
for m in re.findall(r'"([a-z]+/\S+\.fbx -> [^"]*)"', txt):
    print('  ', m)

# manifests: .fbx entries that got a .glb -> point at it, mark scene: true
for g in groups:
    man = os.path.join(GAME, g, 'manifest.js')
    text = open(man).read()
    def fix(m):
        e = json.loads(m.group(2))
        if not e['file'].endswith('.fbx'):
            return m.group(0)
        glb = e['file'][:-4] + '.glb'
        key = g + '/' + glb
        if key not in written:
            return m.group(0)
        if not keep:
            try: os.remove(os.path.join(GAME, g, e['file']))
            except OSError: pass
        e = {'file': glb, 'v': hashlib.sha1(written[key]).hexdigest()[:8], 'scene': True}
        return '  %s: %s' % (m.group(1), json.dumps(e))
    open(man, 'w').write(re.sub(r'^  ([A-Za-z0-9_]+): (\{"file"[^\n]*\})', fix, text, flags=re.M))
os.remove(logf)
