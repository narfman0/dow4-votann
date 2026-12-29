#!/usr/bin/python3
"""badge.py : the lobby badge out/cards/faction.png, drawn here: a hammer over an anvil on a six-sided plate."""
import math, os
from PIL import Image, ImageDraw
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = 1024; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
hexa = lambda r: [(S / 2 + r * math.sin(math.radians(60 * i)), S / 2 - r * math.cos(math.radians(60 * i))) for i in range(6)]
d.polygon(hexa(505), fill=(206, 192, 164, 255)); d.polygon(hexa(462), fill=(196, 96, 28, 255)); d.polygon(hexa(436), fill=(38, 41, 46, 255))
bone, steel, glow = (222, 210, 184, 255), (118, 126, 134, 255), (232, 128, 44, 255)
d.polygon([(258, 560), (400, 560), (400, 548), (770, 548), (770, 612), (640, 640), (606, 706), (668, 770), (668, 806), (356, 806), (356, 770), (418, 706), (396, 640), (318, 622)], fill=steel)   # anvil
d.rectangle((400, 548, 770, 566), fill=glow)
d.polygon([(480, 330), (544, 330), (544, 536), (480, 536)], fill=bone)                                       # haft
d.polygon([(336, 214), (688, 214), (716, 242), (716, 348), (688, 376), (336, 376), (308, 348), (308, 242)], fill=bone); d.rectangle((372, 214, 394, 376), fill=(38, 41, 46, 255)); d.rectangle((630, 214, 652, 376), fill=(38, 41, 46, 255))
os.makedirs(f"{R}/out/cards", exist_ok=True); im.resize((256, 256), Image.LANCZOS).save(f"{R}/out/cards/faction.png")
