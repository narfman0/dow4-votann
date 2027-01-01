# Buildings

Own design, scripted for the building kit of dow4-factions (`tools/remake`, read its GUIDE.md). `common_votann.py` holds the colours and
shared parts, `post_votann.py` the three tiers of the Prospect Marker, one recipe per building beside them.

1. Copy the recipes to `out/remake/` (git-ignored) and run `tools/remake/build.sh <this repo>/out/remake/<model>.py final` from a
   dow4-factions checkout. Box, height and the Sentry Gun's bones come from the models of dow4-inquisition (`SOURCE`), which must be built.
2. `flock out/.install.lock art/install_buildings.py` puts finished buildings into the pack.

The Sentry Gun's barrels look to +y, away from the model's front, as on its stand-in: its mapping needs `"front": 180`. The Bulwark
Emplacement has a yaw and a pitch bone of its own (`guns=` in `VKit`) and looks to -y.

The Muster Hall, the Forge, the Armoury and the Hearthhold let their units out (clip `door`), and every building has stage clips: `build`, `study`, and where it makes
something `make` and `work` (mapping `"stages"`, dow4-factions `docs/building-doors.md`). Helpers for them are in `common_votann.py`, "going up, at work":

- `with pieces(K, name, a, b, cell, ...)`: the fixed parts built inside go up in pieces between the shares a and b of the construction; `cell(centre)` says which piece a
  solid belongs to (`sectors()`: by direction and height).
- `with lamps(K, group)`: what shines on those parts hangs on a lamp group (`light()`), which comes on last. `hidden(K)` at the end: panes and the length of the clip.
- `forge_pane`, `skylight`, `study`, `ice`: panes that lie under dark glass until something is made or studied; `desk`: the lamps that fill with the progress.
- Two panes must not share a corner, or `finish()` welds them together.

The Forge has a box of its own (`VKit(box=...)`): it is larger than its stand-in, because the Hekaton has to drive out of it.
