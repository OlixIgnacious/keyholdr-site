#!/usr/bin/env python3
"""Generate a blog post's Open Graph image: blog/<slug>/og-image.png.

Same paper, ink and fonts as the site image (generate_og_image.py). Add a post
to POSTS, then run:  python3 scripts/generate_post_og_image.py <slug>
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

POSTS = {
    "api-keys-for-ai-coding-agents": {
        "eyebrow": "KEYHOLDR BLOG · AI AGENTS",
        "title": "How to let AI coding agents use your API keys without seeing them",
        # Terminal card lines: (text, style). Styles: cmd, prompt, ok, dim.
        # Keep them true to the CLI's real output.
        "terminal": [
            ("$ keyholdr run -e OPENAI_API_KEY=openai -- npm test", "cmd"),
            ("● Touch ID — inject secrets for openai", "prompt"),
            ("✓ tests passed", "dim"),
        ],
    },
    "where-to-store-api-keys-on-a-mac": {
        "eyebrow": "KEYHOLDR BLOG · SECURITY",
        "title": "Where to store API keys on a Mac (and why .env files leak)",
        "terminal": [
            ("$ keyholdr add openai", "cmd"),
            ("Secret for openai (default) — input hidden:", "dim"),
            ("Added openai (default).", "ok"),
        ],
    },
    "mac-api-key-managers-compared": {
        "eyebrow": "KEYHOLDR BLOG · COMPARISON",
        # Shorter than the post's title: the chips below name the apps.
        "title": "Mac API key managers compared (2026)",
        "title_max": 76,
        # A card of option names instead of a terminal, in the post's table order.
        "chips_label": "PRICE · TERMINAL · ONE-COMMAND INJECTION · TOUCH ID · SYNC",
        "chips": ["Keyholdr", "Fidelius", "EnvVault", "Keyring Vault",
                  "Secret Store", "1Password CLI", "security"],
    },
}

W, H = 1200, 630
MARGIN = 80
PAPER = (244, 243, 239)
INK = (18, 18, 18)
INK_60 = (18, 18, 18, 153)
TERM_BG = (24, 24, 22)
TERM_TEXT = (236, 234, 228)
TERM_DIM = (150, 148, 140)
ACCENT = (217, 119, 87)  # the CLI's terracotta Touch ID accent
OK = (120, 190, 120)

SFNS = "/System/Library/Fonts/SFNS.ttf"
SFMONO = "/System/Library/Fonts/SFNSMono.ttf"
# SF Mono draws "-" and "--" as long dashes; commands need Menlo's plain hyphen.
MENLO = "/System/Library/Fonts/Menlo.ttc"


def font(path, size, weight=None):
    f = ImageFont.truetype(path, size)
    if weight:
        try:
            f.set_variation_by_name(weight)
        except (OSError, ValueError):
            pass
    return f


def wrap(draw, text, fnt, width):
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if draw.textlength(trial, font=fnt) <= width:
            line = trial
        else:
            lines.append(line)
            line = word
    lines.append(line)
    return lines


def draw_key(draw, ox, oy, k, fill):
    """The site's key mark (as in generate_og_image.py) on a 32-unit grid."""
    stroke = round(3 * k)
    draw.ellipse([ox + 10 * k, oy + 4 * k, ox + 22 * k, oy + 16 * k], outline=fill, width=stroke)
    for x1, y1, x2, y2 in [(16, 16, 16, 28), (16, 22, 22, 22), (16, 26, 20, 26)]:
        draw.line([(ox + x1 * k, oy + y1 * k), (ox + x2 * k, oy + y2 * k)], fill=fill, width=stroke)


def render(slug):
    post = POSTS[slug]
    img = Image.new("RGBA", (W, H), PAPER + (255,))
    draw = ImageDraw.Draw(img)

    # Eyebrow
    draw.text((MARGIN, 64), post["eyebrow"], font=font(SFMONO, 24), fill=INK_60)

    card_top, card_bottom = 356, H - 72

    # Title: largest size that fits in three lines, centred between the
    # eyebrow and the card.
    for size in range(post.get("title_max", 64), 40, -2):
        title_font = font(SFNS, size, "Medium")
        lines = wrap(draw, post["title"], title_font, W - 2 * MARGIN)
        if len(lines) <= 3:
            break
    step = round(size * 1.18)
    block = step * (len(lines) - 1) + size
    y = round(108 + (card_top - 108 - block) / 2) - round(size * 0.12)
    for line in lines:
        draw.text((MARGIN, y), line, font=title_font, fill=INK)
        y += round(size * 1.18)

    draw.rounded_rectangle([MARGIN, card_top, W - MARGIN, card_bottom], radius=18, fill=TERM_BG)
    if "chips" in post:
        draw_chips(draw, post, card_top)
    else:
        draw_terminal(draw, post, card_top)

    # Site mark in the card's corner
    k = 1.6
    label = "keyholdr.dev"
    label_font = font(SFMONO, 22)
    lx = W - MARGIN - 30 - draw.textlength(label, font=label_font)
    draw.text((lx, card_bottom - 44), label, font=label_font, fill=TERM_DIM)
    draw_key(draw, lx - 30 * k - 4, card_bottom - 44 - 7 * k, k, TERM_DIM)

    out = Path(__file__).resolve().parent.parent / "blog" / slug / "og-image.png"
    img.convert("RGB").save(out, "PNG", optimize=True)
    print("wrote", out.relative_to(Path.cwd()) if out.is_relative_to(Path.cwd()) else out, img.size)


def draw_terminal(draw, post, card_top):
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        cx = MARGIN + 28 + i * 22
        draw.ellipse([cx - 6, card_top + 22 - 6, cx + 6, card_top + 22 + 6], fill=c)
    mono = font(MENLO, 24)
    ty = card_top + 52
    for text, style in post["terminal"]:
        x = MARGIN + 30
        if style == "prompt":
            head, _, rest = text.partition(" — ")
            draw.text((x, ty), head, font=mono, fill=ACCENT)
            x += draw.textlength(head, font=mono)
            draw.text((x, ty), " — " + rest, font=mono, fill=TERM_TEXT)
        else:
            fill = {"cmd": TERM_TEXT, "ok": OK}.get(style, TERM_DIM)
            draw.text((x, ty), text, font=mono, fill=fill)
        ty += 44


def draw_chips(draw, post, card_top):
    x0 = MARGIN + 30
    draw.text((x0, card_top + 26), post["chips_label"], font=font(SFMONO, 19), fill=TERM_DIM)
    chip_font = font(SFNS, 26, "Medium")
    x, y, h, gap = x0, card_top + 70, 46, 12
    for name in post["chips"]:
        w = draw.textlength(name, font=chip_font) + 36
        if x + w > W - MARGIN - 30:
            x, y = x0, y + h + gap
        draw.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, outline=TERM_DIM, width=2)
        draw.text((x + 18, y + h / 2), name, font=chip_font, fill=TERM_TEXT, anchor="lm")
        x += w + gap


if __name__ == "__main__":
    for slug in sys.argv[1:] or POSTS:
        render(slug)
