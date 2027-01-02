# Buildings

Own shapes, scripted for the building kit of dow4-factions (`tools/remake`, read its GUIDE.md). `common_tau.py` holds the colours and shared parts, one recipe per building
(`bld_*.py`) beside it. The built models stay out of git.

`tau_stage.py` adds what the buildings do in a match: panels that slide together, drones that circle while something is made or studied, and doors that sink into the floor (the vehicle bay's ship lifts off, the Kroot nest opens a lobe).
It is a layer over the finished recipes (dow4-factions `tools/remake/stagekit.py`): the kit sorts the standing parts into pieces by itself and writes the clips `build`,
`door`, `make`, `work` and `study`; the script says per building where the way out is cut, what opens and what moves.

1. Copy the recipes to `out/remake/` (git-ignored) and run `tools/remake/build.sh <this repo>/out/remake/<model>.py final` from a dow4-factions checkout. Box and height
   come from the old models in `out/glb/`.
2. `flock out/.install.lock <dow4-factions>/tools/remake/install_staged.py <this repo> [model ...]` puts finished buildings into the pack: `"stages"` in `pack/mapping.json`,
   `out/models` and the colour shares.

What the stages mean: dow4-factions `docs/building-doors.md`. Light, sparks and steam are in `pack/effects.json`, list `"work"`.
