"""Vehicles of the pack, made by vehicles/ (vehicle.py, vkits.py): what the pack's mapping says about them. "of": the model file of another entry.
moveSpeed = ground speed at which wheels roll without sliding: once round the tyre per move_1 (hoverers: about their pace in the game)."""
_t = lambda **a: dict({"idle": ["idle_1"], "move": ["move_1"], "fire": ["fire_1"], "die": ["die_1"], "melee": [], "aim": [{"yaw": "turret", "pitch": ["gun"]}], "lift": None, "_note": None, "height": None}, **a)
KITS = {}
OTHER = {"sagitaur": dict(size=1.344, map=_t()), "sagitaur_beamer": dict(size=1.344, map=_t()),
         "pioneer": dict(size=1, map=_t(melee=["melee_1", "melee_2"], aim=None)), "hekaton": dict(size=1.355, map=_t()), "trailmaster": dict(size=1.2, map=_t(melee=["melee_1", "melee_2"], aim=None))}
MOVE = {"sagitaur": {"moveSpeed": 4.48}, "sagitaur_beamer": {"moveSpeed": 4.48}, "hekaton": {"moveSpeed": 4.59}, "pioneer": {"moveSpeed": 7}, "trailmaster": {"moveSpeed": 7}}
