# Buildings

Own design, scripted for the building kit of dow4-factions (`tools/remake`, read its GUIDE.md). `common_votann.py` holds the colours and
shared parts, `post_votann.py` the three tiers of the Prospect Marker, one recipe per building beside them.

1. Copy the recipes to `out/remake/` (git-ignored) and run `tools/remake/build.sh <this repo>/out/remake/<model>.py final` from a
   dow4-factions checkout. Box, height and the Sentry Gun's bones come from the models of dow4-inquisition (`SOURCE`), which must be built.
2. `flock out/.install.lock art/install_buildings.py` puts finished buildings into the pack.

The Sentry Gun's barrels look to +y, away from the model's front, as on its stand-in: its mapping needs `"front": 180`. The Bulwark
Emplacement has a yaw and a pitch bone of its own (`guns=` in `VKit`) and looks to -y.

The Muster Hall's front gate opens for the units it makes (clip `door`, mapping `"stages": {"door": "door"}`, dow4-factions `docs/building-doors.md`).
