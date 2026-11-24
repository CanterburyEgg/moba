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
- `hero=<id>` start as that hero. `heroshot[=lmb|Q|E|R|run|<clip>]` logs a 3/4 close-up of the player;
  `shotdelay=<s>` waits longer first (12 or so to let props load).
- `shotat=x,z&reveal&shotdist=<m>` three close-ups around a map point (e.g. golem camp `-29,-5`, `shotdist=6`).
  `shotbot=<bot id>`, `shotbone=<Bone>` same idea around a bot or a bone. Pair these with `heroshot`.
- `mapshot[=cx,cz,halfWidth]` top-down render of the map (or a region); `shotdelay` works here too.
- `talenttest`, `itemtest`, `selftest`, `duel`, `profile`, `simfast&botlog=N`, `norender` (headless speed),
  `devdie=N`, `devturret=N`, `clipscan=<hero>`, `devtuck` (Imp's tucked-cannon pose), `chaoscarry=<hero>`.

## Props waiting for textures (batch 2026-11-22, meshes in assets/props/ and assets/map/spyglass/)
Each needs texturing, `tools/add_asset.py` + `tools/pack_assets.py`, then code to use it:
- **Monolith:** the Sorceress R. **Pit post:** the Brawler's arena. **Ward:** a vision ward (exact use still to design).
- **Spyglass:** on the lookout deck. **Bear trap:** the Coyote Q. Its mesh is weak (one jaw toothless, springs fused
  into a bar); the user decides whether to texture it as is or re-roll.
- Also queued with Tripo: a scrap heap (the Imp's scrap), minion sword and bow, later the ballista.
