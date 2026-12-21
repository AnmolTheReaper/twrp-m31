"""Anime-night theme. Usage: python3 theme.py <gui/theme folder>"""
import sys, os, glob, random, colorsys, re
from PIL import Image, ImageDraw

T = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
IMG = f"{T}/portrait_hdpi/images"
PINK_HUE = 0.93

# 1. icons: turn blue pixels pink, always saved as 8-bit RGBA (TWRP needs this)
for f in glob.glob(f"{IMG}/*.png"):
    im = Image.open(f).convert("RGBA")
    px = im.load()
    changed = False
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            h, s, v = colorsys.rgb_to_hsv(r/255, g/255, b/255)
            if a and s > 0.35 and 0.48 < h < 0.65:
                r, g, b = (int(c*255) for c in colorsys.hsv_to_rgb(PINK_HUE, s*0.75, min(1, v*1.2)))
                px[x, y] = (r, g, b, a)
                changed = True
    if changed:
        im.save(f)

# 2. your splash logo
logo = os.path.join(HERE, "splashlogo.png")
if os.path.exists(logo):
    Image.open(logo).convert("RGBA").save(f"{IMG}/splashlogo.png")

# 3. wallpaper: night sky, moon, hills, petals
W, H = 1080, 1920
random.seed(3)
wp = Image.new("RGBA", (W, H))
d = ImageDraw.Draw(wp)
for y in range(H):
    t = y / H
    d.line([(0, y), (W, y)], fill=(int(13+28*t), int(10+8*t), int(28+40*t), 255))
d.ellipse([720, 300, 960, 540], fill=(92, 72, 112, 255))
d.ellipse([-500, 1600, 800, 2300], fill=(24, 16, 46, 255))
d.ellipse([300, 1690, 1600, 2400], fill=(18, 12, 36, 255))
for _ in range(90):
    x, y, s = random.randrange(W), random.randrange(H), random.randint(4, 11)
    d.ellipse([x, y, x+s*2, y+s], fill=(130, 70, 115, 255))
wp.save(f"{IMG}/wallpaper.png")

# 4. layout: purple panels instead of grey, wallpaper on every main page
colors = {"#555555": "#3A2F5C", "#5b5b5b": "#3A2F5C", "#111111": "#140F29", "#222222": "#1B1533"}
for f in (f"{T}/portrait_hdpi/ui.xml", f"{T}/common/portrait.xml"):
    s = open(f).read()
    for old, new in colors.items():
        s = re.sub(old, new, s, flags=re.I)
    if "portrait_hdpi" in f:
        s = s.replace("</resources>", '\t<image name="wallpaper" filename="wallpaper"/>\n\t</resources>', 1)
        s, n = re.subn(r'(<template name="page">\s*<background color="%background_color%"/>)',
                       r'\1\n\t\t\t<image><image resource="wallpaper"/><placement x="0" y="0"/></image>', s)
        assert n == 1, "page template not found"
    open(f, "w").write(s)
print("theme applied")
