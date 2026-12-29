# From print kit to game model

Sculpts, rigs, bakes and finished models are not in this repository (`../CREDITS.md` names the makers). What is here rebuilds them; working files
lie in `~/.cache/votann` (`KITS=` for another place).

1. Kits: loose STLs, unsupported versions, into `kits/<kit>/` with `_` for blanks. A file that loads empty in Blender has a wrong triangle count in its
   header: write (file size - 84) / 50 into bytes 80-83.
2. Seats: `kits.py` says how each part is turned and moved onto its neighbour. `b.sh seat.py -- <model>`, then `b.sh grid.py -- <out.png> 1000 F,R,B
   <seated folder>`; `shells.py`, `slices.py` for numbers.
3. Rigs: `rigs/` = models of `dow4-inquisition` (`storm_trooper`, ...). `joints.py` lists bones and clips.
4. Fit: `b.sh fit_human.py -- <model> [--fast]`. The size is chosen so that the Kin's legs are as long as the rig's: nothing is stretched and the borrowed
   steps fit; head and trunk come out bigger. `left_hand` keeps the left fist where the sculpt has it on the gun, `on_floor` lifts what sinks into the ground.
   Judge with `b.sh look.py -- <out.png> 440 <glb> <clip:moment[:view]>...`.
5. Into the pack: `install.py <model>`. Feet: `b.sh footspeed.py`, values into `MOVE` in `kits.py`. Badge: `badge.py`.
