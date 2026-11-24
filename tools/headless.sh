#!/bin/zsh
# Headless checks against a running local server (see README: serve ~/Documents/GitHub so the game is at /moba/).
#   tools/headless.sh talenttest            -> PASS/FAIL list (expect 75 PASS as of 2026-11-23)
#   tools/headless.sh itemtest              -> PASS/FAIL list (expect 109 PASS)
#   tools/headless.sh shot out.png "hero=coyote&heroshot=lmb"   -> screenshot (any dev query, see AGENTS.md)
# PORT=8091 tools/headless.sh ...  to use another port (default 8090).
# --disable-extensions matters: a managed Chrome extension silently blocks js/arena/models.js.
PORT=${PORT:-8090}
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
mode=$1
LOG=/tmp/moba_headless_$$.log
PROF=/tmp/moba-headless-$$
case $mode in
  talenttest|itemtest) q="$mode&norender"; marker="[${(U)mode}]"; size=1000,700 ;;
  shot) out=$2; q=$3; marker=RENDEREND; size=1600,1100 ;;
  *) echo "usage: headless.sh talenttest|itemtest|shot <out.png> <query>"; exit 1 ;;
esac
"$CHROME" --headless=new --user-data-dir=$PROF --enable-logging=stderr --v=0 --disable-extensions \
  --enable-unsafe-swiftshader --use-angle=swiftshader --window-size=$size \
  "http://localhost:$PORT/moba/arena3d.html?$q" 2> $LOG &
PID=$!
for i in {1..600}; do
  sleep 1
  if grep -qF "$marker" $LOG; then sleep 1; break; fi
done
kill $PID 2>/dev/null
grep "CONSOLE" $LOG | grep -v chrome-extension | grep -i "uncaught\|keeping primitive" | head -5
if [[ $mode == shot ]]; then
  grep "CONSOLE" $LOG | grep -v chrome-extension | grep "HERODBG" | sed 's/", source.*//' | head -5
  python3 - "$LOG" "$out" <<'EOF'
import re, sys, base64
txt = open(sys.argv[1], errors='ignore').read()
seen = dict(re.findall(r'RENDERPNG (\d{4}) ([A-Za-z0-9+/=]+)', txt))
data = ''.join(seen[k] for k in sorted(seen))
if data:
    open(sys.argv[2], 'wb').write(base64.b64decode(data)); print('wrote', sys.argv[2])
else:
    print('NO IMAGE')
EOF
else
  grep -A 140 -F "$marker" $LOG | grep "PASS \|FAIL " | sed 's/", source.*//'
fi
sleep 1; rm -rf $LOG $PROF 2>/dev/null
