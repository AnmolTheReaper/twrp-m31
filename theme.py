"""Anime-night theme. Usage: python3 theme.py <gui/theme folder>"""
import sys, os, glob, random, colorsys, re
from PIL import Image, ImageDraw, ImageChops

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
# 5. buttons: dark glass with a pink edge instead of grey
for f in glob.glob(f"{IMG}/main_button*.png"):
    im = Image.open(f).convert("RGBA")
    a = im.getchannel("A")
    new = Image.new("RGBA", im.size, (48, 32, 82, 255))
    left = a.getbbox()[0]
    ImageDraw.Draw(new).rectangle([left, 0, left + 11, im.height], fill=(255, 79, 154, 255))
    new.putalpha(a.point(lambda v: v * 225 // 255))
    new.save(f)

# 6. brighter navigation icons
for n in ("back", "home", "console"):
    im = Image.open(f"{IMG}/{n}.png").convert("RGBA")
    white = Image.new("RGBA", im.size, (240, 236, 255, 255))
    white.putalpha(im.getchannel("A"))
    white.save(f"{IMG}/{n}.png")

# 7. torii header logo in place of the TWRP one
old = Image.open(f"{IMG}/logo.png").convert("RGBA")
x0, y0, x1, y1 = old.getchannel("A").getbbox()
icon = Image.new("RGBA", (400, 400))
d = ImageDraw.Draw(icon)
d.ellipse([0, 0, 399, 399], fill=(48, 32, 82, 255))
d.ellipse([130, 50, 270, 190], fill=(255, 214, 232, 255))
for box in ([50, 130, 350, 170], [80, 200, 320, 228], [100, 170, 135, 340], [265, 170, 300, 340]):
    d.rectangle(box, fill=(255, 79, 154, 255))
logo = Image.new("RGBA", old.size)
logo.paste(icon.resize((x1 - x0, y1 - y0), Image.LANCZOS), (x0, y0))
logo.save(f"{IMG}/logo.png")

# 8. title
for f in (f"{T}/common/languages/en.xml", f"{T}/common/portrait.xml"):
    s = open(f).read().replace("Team Win Recovery Project", "Anmol Recovery")
    open(f, "w").write(s)
# 9. frosted glass: blurred wallpaper, see-through buttons and header
from PIL import ImageFilter
wp = Image.new("RGBA", (W, H), (16, 12, 34, 255))
d = ImageDraw.Draw(wp)
for box, col in (([-250, 150, 650, 1000], (255, 79, 154)), ([500, 550, 1350, 1450], (90, 110, 255)),
                 ([-150, 1150, 750, 2050], (150, 70, 230)), ([650, 50, 1050, 450], (255, 180, 210))):
    d.ellipse(box, fill=col + (255,))
wp = wp.filter(ImageFilter.GaussianBlur(130))
wp = Image.alpha_composite(wp, Image.new("RGBA", wp.size, (10, 8, 24, 70)))  # keeps text readable
wp.save(f"{IMG}/wallpaper.png")

for f in glob.glob(f"{IMG}/main_button*.png"):
    a = Image.open(f).convert("RGBA").getchannel("A")
    shape = a.point(lambda v: 255 if v > 100 else 0)
    edge = ImageChops.subtract(shape, shape.filter(ImageFilter.MinFilter(7)))
    glass = Image.new("RGBA", a.size, (255, 255, 255, 0))
    shine = Image.linear_gradient("L").resize(a.size).point(lambda v: 70 - v * 45 // 255)
    glass.putalpha(ImageChops.multiply(shape, shine))
    rim = Image.new("RGBA", a.size, (255, 255, 255, 0))
    rim.putalpha(edge.point(lambda v: v * 120 // 255))
    Image.alpha_composite(glass, rim).save(f)

f = f"{T}/portrait_hdpi/ui.xml"
s = open(f).read()
s, n = re.subn(r'(<template name="page">.*?<fill color=")%accent_color%(")', r'\1#FFFFFF26\2', s, count=1, flags=re.S)
assert n == 1, "header not found"
open(f, "w").write(s)
# 10. glass everywhere: lists, keyboard, nav bar, pop-ups and headers
for f in (f"{T}/portrait_hdpi/ui.xml", f"{T}/common/portrait.xml"):
    s = open(f).read()
    head, sep, tail = s.partition('<template name="page">')
    fix = lambda x: re.sub(r'<background color="(%background_color%|#111111|#140F29)"', '<background color="#FFFFFF1A"', x)
    if sep:   # keep the page's own base colour solid
        first, rest = tail.split('<background color="%background_color%"/>', 1)
        s = fix(head) + sep + first + '<background color="%background_color%"/>' + fix(rest)
    else:
        s = fix(s)
    s = re.sub(r'<fill color="(#000000|%background_color%)"', '<fill color="#FFFFFF14"', s)
    open(f, "w").write(s)

# 11. redraw the whole screen on any change, so see-through areas don't smear
f = f"{T}/../pages.cpp"
if os.path.exists(f):
    s = open(f).read()
    start = s.index("int Page::Update(void)")
    end = s.index("int Page::NotifyTouch", start)
    body = s[start:end].replace("return retCode;", "return retCode > 0 ? 2 : 0;")
    open(f, "w").write(s[:start] + body + s[end:])

# 12. new boot splash
def font(n):
    from PIL import ImageFont
    p = f"{T}/common/fonts/RobotoCondensed-Regular.ttf"
    return ImageFont.truetype(p, n)

big = Image.new("RGBA", (700, 760))
glow = Image.new("RGBA", big.size)
ImageDraw.Draw(glow).ellipse([130, 60, 570, 500], outline=(255, 79, 154, 255), width=34)
big.alpha_composite(glow.filter(ImageFilter.GaussianBlur(28)))
card = Image.new("RGBA", big.size)
d = ImageDraw.Draw(card)
d.ellipse([150, 80, 550, 480], fill=(255, 255, 255, 40), outline=(255, 255, 255, 190), width=5)
d.line([(250, 390), (350, 165), (450, 390)], fill=(255, 255, 255, 255), width=34, joint="curve")
d.line([(292, 312), (408, 312)], fill=(255, 79, 154, 255), width=28)
d.text((350, 590), "ANMOL", font=font(150), fill="white", anchor="mm")
d.text((350, 700), "R E C O V E R Y", font=font(48), fill=(255, 190, 215, 255), anchor="mm")
big.alpha_composite(card)
big.save(f"{IMG}/splashlogo.png")

f = f"{T}/portrait_hdpi/splash.xml"
s = open(f).read()
s = s.replace("</resources>", '\t<image name="wallpaper" filename="wallpaper"/>\n\t</resources>', 1)
s, n = re.subn(r'<fill color="%header_color%">.*?</fill>',
               '<image><image resource="wallpaper"/><placement x="0" y="0"/></image>', s, flags=re.S)
assert n == 1, "splash header not found"
open(f, "w").write(s)

print("theme applied")
