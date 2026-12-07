"""Draws the 1200×630 social preview cards (link previews in Messages, Slack, Facebook, X) into assets/og/.

    python3 src/make_og.py      # needs Pillow and SF Pro (macOS); build.py uses the cards when they exist

Run it again after changing a feature's name, tagline or screenshot. Text comes from content.py.
"""
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import content as C

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "og"
SF = "/System/Library/Fonts/SFNS.ttf"
W, H = 1200, 630
ORANGE = (255, 106, 38)


def font(size, weight=400):
    f = ImageFont.truetype(SF, size)
    f.set_variation_by_axes([100, max(17, min(96, size * .75)), 400, weight])
    return f


def wrap(d, text, f, width):
    lines, line = [], ""
    for word in text.split():
        trial = (line + " " + word).strip()
        if d.textlength(trial, font=f) <= width or not line:
            line = trial
        else:
            lines.append(line); line = word
    return lines + [line]


def phone(shot, height):
    im = Image.open(ROOT / "assets" / "screens" / f"{shot}.jpg").convert("RGB")
    w = round(height * im.width / im.height)
    im = im.resize((w, height), Image.LANCZOS)
    pad = 10
    body = Image.new("RGBA", (w + 2 * pad, height + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(body).rounded_rectangle([0, 0, body.width - 1, body.height - 1], radius=58, fill=(40, 41, 46), outline=(80, 82, 88), width=2)
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, height - 1], radius=50, fill=255)
    body.paste(im, (pad, pad), mask)
    return body


def card(name, eyebrow, title, line, shot):
    bg = Image.open(ROOT / "assets" / "topo.jpg").convert("RGB")
    s = max(W / bg.width, H / bg.height)
    bg = bg.resize((round(bg.width * s), round(bg.height * s))).crop((0, 0, W, H))
    img = Image.blend(bg, Image.new("RGB", (W, H)), .62).convert("RGBA")
    p = phone(shot, 760)
    p = p.rotate(-4, resample=Image.BICUBIC, expand=True)
    shadow = Image.new("RGBA", p.size, (0, 0, 0, 0)); shadow.putalpha(p.getchannel("A").point(lambda a: a * .7))
    shadow = shadow.filter(ImageFilter.GaussianBlur(24))
    x, y = W - p.width + 30, 70
    img.alpha_composite(shadow, (x + 10, y + 24)); img.alpha_composite(p, (x, y))
    d = ImageDraw.Draw(img)
    icon = Image.open(ROOT / "assets" / "icon.png").convert("RGBA").resize((56, 56), Image.LANCZOS)
    m = Image.new("L", icon.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 55, 55], radius=13, fill=255)
    img.paste(icon, (64, 58), m)
    d.text((134, 86), "ImpacTAK", font=font(34, 700), fill="white", anchor="lm")
    d.text((64, 178), eyebrow.upper(), font=font(22, 600), fill=ORANGE)
    tf = font(68 if len(title) < 22 else 58, 760)
    yy = 214
    for ln in wrap(d, title, tf, 640)[:3]:
        d.text((64, yy), ln, font=tf, fill="white"); yy += tf.size * 1.08
    lf = font(28, 400)
    yy += 18
    for ln in wrap(d, line, lf, 620)[:3]:
        d.text((64, yy), ln, font=lf, fill=(190, 194, 202)); yy += 38
    foot = "getimpactak.com" + ("" if C.LAUNCHED else "  ·  Coming soon to the App Store")
    d.text((64, H - 56), foot, font=font(22, 500), fill=(150, 154, 162), anchor="lm")
    OUT.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(OUT / f"{name}.jpg", quality=84, optimize=True, progressive=True)


if __name__ == "__main__":
    card("home", "Works without signal", "Your team, your map. No signal needed.",
         "Offline maps and turn-by-turn, encrypted team chat and push-to-talk, and mesh radios for iPhone and Mac.", "nav-guidance")
    card("features", "Features", "Everything in ImpacTAK",
         f"{len(C.FEATURES)} features, from push-to-talk and offline navigation to drones, water and ballistics.", "map-tools")
    card("pricing", "Pricing", "Free to start. Pay for what you use.",
         "Maps, team chat, push-to-talk and radios are free. Add field layers one at a time, or all with Pro.", "emergency-map")
    card("support", "Support", "ImpacTAK help",
         "Answers to common questions, and how to reach us.", "connections")
    card("privacy", "Privacy", "No account. No ads. No tracking.",
         "How ImpacTAK handles your data: encrypted on your phone, readable only by your team.", "team-chat")
    for f in C.FEATURES:
        card(f["slug"], f["short"], f["name"], f["tagline"], f["shot"])
    print("Wrote", len(os.listdir(OUT)), "cards to", OUT.relative_to(ROOT))
