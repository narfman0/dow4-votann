"""fit_armour.py -- <model> [--fast]: fit_human.py with one more setting: "joints" in a kit's table = function (rig joints, kit joints) -> rig joints to
move before anything is fitted. Needed where a figure's knee sits far from half way down the leg (men on the stilts of an exo-frame): the bone is
moved instead of the leg being stretched; the clips turn the same angles round the new place."""
import os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fit_human.py"); S = open(F).read(); A = "hi, P, SH, ROLE = {}, {}, {}, {}\n"
assert S.count(A) == 1; S = S.replace(A, A + "if 'joints' in C: JR.update(C['joints'](JR, J))\n")
exec(compile(S, F, "exec"), dict(globals(), __file__=F))
