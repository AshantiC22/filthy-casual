# tools

- `canvas/`: the page builders. `python3 canvas/hero_model.py` rebuilds every file in `design/canvas/` and prints `ok`. Only needs numpy. Output is deterministic (seeded randomness), and CI checks it byte for byte.
- `imaging/`: image tools. The flat-lay renderer (`flatlay.py`, with the acid-wash texture and tee/tank silhouettes), textures (`wall.py`, `wood.py`, `gen_watchers.py` for the eye ring and veins), photo prep. They read raw photos from `work/` (set `FC_WORK`), which is not in the repo.
- `archive/`: superseded experiments kept for history: the Rip Set gym-set pages (product dropped), the split-personality hero and the women's tile (rejected or postponed).
- `requirements.txt`: pinned packages. numpy is pinned because the ransom letters come from its seeded generator.

See [../docs/engineering/architecture.md](../docs/engineering/architecture.md) for what each builder makes.
