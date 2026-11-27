# Notes for AI agents working on this repo

Read this, then `README.md` and `REFACTOR_NOTES.md` (the running task list; newest plans near the bottom of the
checklist). Design lives in `DESIGN_RULES.md` (heroes, kits), `MAP_DESIGN.md`, `TALENTS_PLAN.md`, `SHOP_PLAN.md`.

## Working agreements
- **The user pushes.** Commit only after the user has checked the change (unless they say to commit). Stage explicit
  paths, never `git add -A` blindly.
- No npm, except the one-time gltfpack install in `~/.local/gltfpack` (already done).
- Tone: human and conversational in anything player-facing or in reports. Invented names get no hyphens and no
  invented compound words (see the user's naming rules).
- Hero pronouns: Coyote, Bodyguard, Scientist, Imp are **he**; Brawler, Sorceress, Panther, Fairy are **she**.
- New models: compress (`tools/pack_assets.py`) before their first commit; raw files stay out of git (15 MB hook).

## Testing
Serve `~/Documents/GitHub` (threaded `python3 -m http.server 8090`), then `tools/headless.sh`:
- `tools/headless.sh talenttest` (75 PASS as of 2026-11-23), `tools/headless.sh itemtest` (109 PASS).
- `arena3d.html?selftest` must match `tests/selftest_baseline.txt` after restructures.
- Headless Chrome needs `--disable-extensions` (built into the script): a managed extension silently blocks
  `js/arena/models.js`, and the page reports "Failed to load js/arena/models.js".
- Sandboxed agents: headless Chrome, localhost requests and `~/.local/gltfpack` need the sandbox bypassed.

## Dev URL flags (arena3d.html?...)
- `hero=<id>` start as that hero, `wtf` no cooldowns or level locks (casts R at level 1). `heroshot[=lmb|Q|E|R|F|run|<clip>]` logs a 3/4 close-up of the player;
  `shotdelay=<s>` waits longer first (12 or so to let props load;
  headless game time crawls, so ability shots need 40+ to see what landed).
- `shotat=x,z&reveal&shotdist=<m>` three close-ups around a map point (e.g. golem camp `-29,-5`, `shotdist=6`).
  `shotbot=<bot id>`, `shotbone=<Bone>` same idea around a bot or a bone. Pair these with `heroshot`.
- `mapshot[=cx,cz,halfWidth]` top-down render of the map (or a region); `shotdelay` works here too.
- `talenttest`, `itemtest`, `selftest`, `duel`, `profile`, `simfast&botlog=N`, `norender` (headless speed),
  `devdie=N`, `devturret=N`, `clipscan=<hero>`, `devtuck` (Imp's tucked-cannon pose), `chaoscarry=<hero>`.

## Props batch 2026-11-22: wired in, waiting for textures
Code is in (2026-11-27). `assets/game/props/` holds **untextured stand-ins** (simplified, packed meshes shown in flat
colors from `PROP_STANDIN` in boot.js). `propModel(name, sizeTo, opts)` in boot.js hands out copies; every use falls back
to the old code-built mesh when a prop is missing.
- **Monolith:** the Sorceress R (player + bot, `makeMonolithObelisk` in sorceress.js). **Pit post:** the Brawler's arena
  (`addPitPosts` / `scalePitArena` in brawler.js). **Spyglass:** the lookout deck (`applySpyglassModel` in the engine cuts
  it into tripod + sweeping head). **Bear trap:** the Coyote Q (one piece, so the snap squeezes it shut).
  **Ward:** the Observer Ward (F, `placeWard` in the engine; only the player places wards, bots don't).
- To finish one: texture `<name>_untextured.glb` in Hunyuan, `tools/glb_slim.py <raw> <name>_game.glb`, then
  `tools/add_asset.py props <key>GlbB64 <name>_game.glb <file>.glb` (keys and files in `assets/game/props/manifest.js`)
  and `tools/pack_assets.py`. No code change needed.
- Bear trap mesh is weak (one jaw toothless, springs fused into a bar); the user decides whether to texture it as is or re-roll.
- Also queued with Tripo: a scrap heap (the Imp's scrap), minion sword and bow, later the ballista.
