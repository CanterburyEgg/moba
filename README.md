# MOBA

A Three.js MOBA, no build step. Play it at https://canterburyegg.github.io/moba/ (open `arena3d.html`).

## Running locally

Serve the folder that contains this repo, so the game sits at `/moba/` like on GitHub Pages:

```
cd ~/Documents/GitHub
python3 -m http.server 8090
```

Then open http://localhost:8090/moba/arena3d.html. The game must be served over http (it fetches its assets), not opened as a file.

## Assets

Shipped models, clips and textures live in `assets/game/<group>/`, each group with a `manifest.js` the game loads.
Everything else under `assets/` is local source material and is git-ignored.

- `tools/add_asset.py` adds or replaces a file in a group and updates its manifest.
- `tools/pack_assets.py` compresses every `.glb` with gltfpack (meshopt). Run it before committing a new model.
- `tools/fbx2glb.py` converts Mixamo FBX rigs and clips to GLB.
- `tools/pre-commit` rejects any staged file over 15 MB. Install it with
  `cp tools/pre-commit .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit`.

Design and progress notes are in the `*.md` files at the top level (start with `REFACTOR_NOTES.md`).
`AGENTS.md` has the working notes for AI agents: test commands, dev URL flags, what's queued.
Headless checks: `tools/headless.sh talenttest | itemtest | shot <out.png> <query>`.
