#!/usr/bin/env python3
"""Generate the Open Graph / social share image for the Keyholdr site (Midnight Snow look)."""

import math
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1200, 630
BG = (7, 8, 11)
SNOW = (244, 248, 255)
SNOW_60 = (244, 248, 255, 170)
ICON = "../keyholder/branding/export/AppIcon-1024.png"  # run from the site root

img = Image.new("RGBA", (W, H), BG + (255,))

# Soft glow behind the icon, and a faint one from the top
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
g = ImageDraw.Draw(glow)
g.ellipse([700, 20, 1180, 500], fill=(191, 216, 255, 70))
g.ellipse([300, -260, 900, 120], fill=(191, 216, 255, 38))
img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))

draw = ImageDraw.Draw(img)
mono = ImageFont.truetype("/System/Library/Fonts/SFNSMono.ttf", 28)
title_font = ImageFont.truetype("/System/Library/Fonts/SFNS.ttf", 120)
sub_font = ImageFont.truetype("/System/Library/Fonts/SFNS.ttf", 40)
margin = 80

# WINDOWS-HIDDEN (restore at launch): "OPEN SOURCE · NATIVE MACOS & WINDOWS"
draw.text((margin, 70), "OPEN SOURCE · NATIVE FOR MACOS", font=mono, fill=SNOW_60)
draw.text((margin, 160), "Keyholdr", font=title_font, fill=SNOW)
draw.text((margin, 330), "Your keys, one keystroke away.", font=sub_font, fill=SNOW_60)
draw.text((margin, 390), "A native vault for your API keys.", font=sub_font, fill=SNOW_60)

# The app icon
icon = Image.open(ICON).convert("RGBA").resize((400, 400), Image.LANCZOS)
shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
shadow.paste((0, 0, 0, 180), (740, 150), icon.split()[3])
img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(24)))
img.alpha_composite(icon, (730, 115))


def glint(cx, cy, r, alpha=230):
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        rad = r if i % 2 == 0 else r * 0.16
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(layer).polygon(pts, fill=(234, 242, 255, alpha))
    img.alpha_composite(layer)


glint(690, 140, 22)
glint(1160, 330, 14)
glint(120, 560, 12, 150)

img.convert("RGB").save("og-image.png", "PNG")
print("wrote og-image.png", img.size)
