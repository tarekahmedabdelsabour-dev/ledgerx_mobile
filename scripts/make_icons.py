"""Draws the launcher icons for the apps added after the first two (employee, salesman, fleet driver).
Run from mobile/: python3 scripts/make_icons.py   (needs Pillow). The PNGs it writes are committed."""
import os
from PIL import Image, ImageChops, ImageDraw

SIZES = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
S = 2048  # drawn big, then scaled down for smooth edges
ROOT = os.path.join(os.path.dirname(__file__), "..", "resources")
WHITE = (255, 255, 255, 255)

# top colour, bottom colour of the vertical gradient
PALETTE = {
	"employee": ((127, 42, 128), (58, 18, 55)),     # purple
	"salesman": ((196, 150, 60), (118, 80, 22)),    # champagne gold, dark enough for white glyphs
	"fleet": ((82, 24, 76), (36, 11, 34)),          # deep plum
	"scanner": ((154, 63, 159), (74, 29, 73)),      # light purple to plum
	"restaurant": ((176, 80, 150), (88, 28, 80)),   # magenta to plum
	"kitchen": ((196, 112, 52), (112, 52, 22)),     # warm bronze: the stove
}


def u(v):  # 0..512 design units -> big canvas pixels
	return round(v * S / 512)


def background(top, bottom):
	img = Image.new("RGBA", (S, S))
	px = ImageDraw.Draw(img)
	for y in range(S):
		t = y / (S - 1)
		px.line([(0, y), (S, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(top, bottom)) + (255,))
	mask = Image.new("L", (S, S), 0)
	ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=u(96), fill=255)
	img.putalpha(mask)
	return img


def glyph_employee(d, ink):
	d.ellipse([u(176), u(92), u(336), u(252)], fill=WHITE)  # head
	d.rounded_rectangle([u(110), u(284), u(402), u(430)], radius=u(70), fill=WHITE)  # shoulders
	d.rounded_rectangle([u(206), u(318), u(306), u(344)], radius=u(13), fill=ink)  # id badge slot


def glyph_salesman(d, ink):
	d.arc([u(190), u(96), u(322), u(228)], 180, 360, fill=WHITE, width=u(26))  # handle
	d.rectangle([u(190), u(160), u(216), u(228)], fill=WHITE)
	d.rectangle([u(296), u(160), u(322), u(228)], fill=WHITE)
	d.rounded_rectangle([u(86), u(200), u(426), u(412)], radius=u(36), fill=WHITE)  # case
	d.rectangle([u(86), u(280), u(426), u(296)], fill=ink)  # seam
	d.rounded_rectangle([u(228), u(262), u(284), u(318)], radius=u(10), fill=ink)  # clasp


def glyph_fleet(d, ink):
	d.ellipse([u(96), u(96), u(416), u(416)], outline=WHITE, width=u(34))  # rim
	d.ellipse([u(226), u(226), u(286), u(286)], fill=WHITE)  # hub
	d.rectangle([u(122), u(232), u(390), u(280)], fill=WHITE)  # horizontal spoke
	d.rectangle([u(232), u(280), u(280), u(410)], fill=WHITE)  # lower spoke


def glyph_scanner(d, ink):
	"""Four scan corners around a barcode, with a gold scan line through it."""
	arm, thick, lo, hi = 70, 26, 96, 416
	for x, y, sx, sy in ((lo, lo, 1, 1), (hi, lo, -1, 1), (lo, hi, 1, -1), (hi, hi, -1, -1)):
		d.rounded_rectangle(sorted([u(x), u(x + sx * arm)])[:1] + sorted([u(y), u(y + sy * thick)])[:1] + sorted([u(x), u(x + sx * arm)])[1:] + sorted([u(y), u(y + sy * thick)])[1:], radius=u(10), fill=WHITE)
		d.rounded_rectangle(sorted([u(x), u(x + sx * thick)])[:1] + sorted([u(y), u(y + sy * arm)])[:1] + sorted([u(x), u(x + sx * thick)])[1:] + sorted([u(y), u(y + sy * arm)])[1:], radius=u(10), fill=WHITE)
	x = 150
	for w in (18, 8, 26, 10, 18, 8, 30, 10, 22, 8, 14):      # barcode bars
		d.rectangle([u(x), u(168), u(x + w), u(344)], fill=WHITE)
		x += w + 10
	d.rounded_rectangle([u(112), u(246), u(400), u(266)], radius=u(10), fill=(241, 221, 166, 255))  # gold scan line


def glyph_restaurant(d, ink):
	"""A serving dome (cloche) on a tray, with a gold knob."""
	d.pieslice([u(96), u(176), u(416), u(496)], 180, 360, fill=WHITE)             # dome
	d.rounded_rectangle([u(72), u(336), u(440), u(372)], radius=u(18), fill=WHITE)  # tray
	d.rounded_rectangle([u(132), u(392), u(380), u(416)], radius=u(12), fill=WHITE)  # plate edge
	d.rectangle([u(244), u(138), u(268), u(184)], fill=WHITE)                      # stem
	d.ellipse([u(228), u(96), u(284), u(152)], fill=(241, 221, 166, 255))          # gold knob


def glyph_kitchen(d, ink):
	"""A chef's hat: three puffs on a band, with a gold stripe."""
	d.ellipse([u(110), u(132), u(262), u(284)], fill=WHITE)
	d.ellipse([u(250), u(132), u(402), u(284)], fill=WHITE)
	d.ellipse([u(180), u(86), u(332), u(238)], fill=WHITE)
	d.rounded_rectangle([u(140), u(214), u(372), u(376)], radius=u(26), fill=WHITE)  # body of the hat
	d.rounded_rectangle([u(140), u(352), u(372), u(412)], radius=u(20), fill=WHITE)  # band
	d.rounded_rectangle([u(160), u(376), u(352), u(392)], radius=u(8), fill=(241, 221, 166, 255))  # gold stripe


GLYPHS = {"employee": glyph_employee, "salesman": glyph_salesman, "fleet": glyph_fleet, "scanner": glyph_scanner,
          "restaurant": glyph_restaurant, "kitchen": glyph_kitchen}


def build(name):
	top, bottom = PALETTE[name]
	img = background(top, bottom)
	layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
	GLYPHS[name](ImageDraw.Draw(layer), bottom + (255,))
	img = Image.alpha_composite(img, layer)
	img.resize((512, 512), Image.LANCZOS).save(os.path.join(ROOT, f"{name}-512.png"))
	for density, px in SIZES.items():
		folder = os.path.join(ROOT, name, f"mipmap-{density}")
		os.makedirs(folder, exist_ok=True)
		square = img.resize((px, px), Image.LANCZOS)
		square.save(os.path.join(folder, "ic_launcher.png"))
		circle = Image.new("L", (px * 4, px * 4), 0)
		ImageDraw.Draw(circle).ellipse([0, 0, px * 4 - 1, px * 4 - 1], fill=255)
		round_icon = Image.new("RGBA", (px, px), (0, 0, 0, 0))
		round_icon.paste(img.resize((px, px), Image.LANCZOS), (0, 0), circle.resize((px, px), Image.LANCZOS))
		round_icon.save(os.path.join(folder, "ic_launcher_round.png"))


if __name__ == "__main__":
	for key in PALETTE:
		build(key)
		print("icons for", key)
