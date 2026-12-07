"""Marketing email templates, written to emails/ (HTML ready to paste into the mailing service) with their images in
emails/img/ (served from getimpactak.com once the site is pushed, which is where the emails load them from).

    cd src && ../path/to/venv/bin/python emails.py      # needs Pillow for the images

Every email shares one layout (`shell`): the logo bar, a dark 600 px card, bold system-font type, one orange button and
a footer with the legal line, the mailing address and the unsubscribe link. Email clients ignore most modern CSS, so
the layout is tables with inline styles; keep it that way when editing. Text comes from content.py and counts from
stats.json, as on the site. Never type a count or a price here.

Two things the mailing service fills in: UNSUBSCRIBE (its unsubscribe merge tag) and ADDRESS (a postal address is
required in marketing email by US law). Set both below once the service is chosen.
"""
import html, os, sys
from urllib.parse import quote

from content import FEATURES, STATS, HOW, APP_STORE, CONTACT, LAUNCHED, INSTAGRAM, INSTAGRAM_HANDLE, SOCIAL_LIVE

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
OUT = os.path.join(ROOT, "emails")
IMG = os.path.join(OUT, "img")
SITE = "https://getimpactak.com/"

UNSUBSCRIBE = "{{ unsubscribe_url }}"      # the mailing service's unsubscribe merge tag
ADDRESS = "Vaquero Technologies · P.O. Box 9082, Horseshoe Bay, TX 78675"

ORANGE, ORANGE_TEXT = "#ff5200", "#ff6a26"
BG, CARD, PANEL, LINE = "#000000", "#0c0c0e", "#141417", "#26272c"
TEXT, DIM, FAINT = "#f3f3f5", "#a3a7af", "#6f737b"
SANS = "-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'SF Pro Text', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, 'SF Mono', Menlo, Consolas, monospace"

F = {f["slug"]: f for f in FEATURES}
e = html.escape
WORDS = dict(enumerate("Zero One Two Three Four Five Six Seven Eight Nine Ten Eleven Twelve Thirteen Fourteen Fifteen Sixteen Seventeen Eighteen Nineteen Twenty".split()))


def link(path, campaign):
    sep = "&" if "?" in path else "?"
    url = path if path.startswith("http") else SITE + path
    if url.startswith(SITE):
        url += f"{sep}utm_source=email&utm_medium=email&utm_campaign={quote(campaign)}"
    return url


# --- building blocks ------------------------------------------------------------------------------------------------

def eyebrow(t):
    return (f'<p style="margin:0 0 14px;font:600 12px/1.4 {MONO};letter-spacing:2px;text-transform:uppercase;'
            f'color:{ORANGE_TEXT};">{e(t)}</p>')


def h1(t, accent=None):
    t = e(t)
    if accent:
        t = t.replace(e(accent), f'<span style="color:{ORANGE_TEXT};">{e(accent)}</span>')
    return (f'<h1 style="margin:0;font:800 38px/1.08 {SANS};letter-spacing:-1px;color:{TEXT};" class="h1">{t}</h1>')


def h2(t):
    return f'<h2 style="margin:0 0 10px;font:750 24px/1.15 {SANS};letter-spacing:-.4px;color:{TEXT};">{e(t)}</h2>'


def para(t, size=17, color=DIM, top=16, raw=False):
    return (f'<p style="margin:{top}px 0 0;font:400 {size}px/1.55 {SANS};color:{color};">'
            f'{t if raw else e(t)}</p>')


def button(label, url, top=28):
    # A table button: Outlook shows padding and the colour only on table cells.
    return f'''<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin-top:{top}px;">
  <tr><td bgcolor="{ORANGE}" style="border-radius:12px;">
    <a href="{url}" style="display:inline-block;padding:15px 28px;font:700 17px/1 {SANS};color:#ffffff;text-decoration:none;border-radius:12px;">{e(label)}&nbsp;&nbsp;&rarr;</a>
  </td></tr></table>'''


def text_link(label, url):
    return f'<a href="{url}" style="color:{ORANGE_TEXT};text-decoration:none;font-weight:600;">{e(label)} &rarr;</a>'


def image(src, alt, width=600, radius=0, href=None):
    tag = (f'<img src="{SITE}emails/img/{src}" width="{width}" alt="{e(alt)}" style="display:block;width:100%;'
           f'max-width:{width}px;height:auto;border:0;border-radius:{radius}px;color:{DIM};font:14px {SANS};">')
    return f'<a href="{href}" style="text-decoration:none;">{tag}</a>' if href else tag


def pad(inner, top=40, side=40, bottom=0, bg=None):
    style = f"padding:{top}px {side}px {bottom}px;" + (f"background:{bg};" if bg else "")
    return f'<tr><td class="pad" style="{style}">{inner}</td></tr>'


def rule(top=36):
    return f'<tr><td class="pad" style="padding:{top}px 40px 0;"><div style="height:1px;line-height:1px;background:{LINE};">&nbsp;</div></td></tr>'


def feature_grid(slugs, campaign):
    """Two columns of feature cards (stack to one on phones)."""
    rows = []
    for i in range(0, len(slugs), 2):
        cells = []
        for j, s in enumerate(slugs[i:i + 2]):
            f = F[s]
            side = "padding:0 7px 14px 0;" if j == 0 else "padding:0 0 14px 7px;"
            cells.append(f'''<td class="col" width="50%" valign="top" style="{side}">
  <a href="{link(f'features/{s}/', campaign)}" style="display:block;text-decoration:none;background:{PANEL};border:1px solid {LINE};border-radius:16px;padding:20px 20px 22px;">
    <img src="{SITE}emails/img/thumb-{s}.jpg" width="56" height="56" alt="" style="display:block;border:0;border-radius:12px;margin-bottom:14px;">
    <span style="display:block;font:700 17px/1.25 {SANS};color:{TEXT};">{e(f['short'])}</span>
    <span style="display:block;margin-top:6px;font:400 14px/1.5 {SANS};color:{DIM};">{e(f['tagline'])}</span>
  </a></td>''')
        rows.append("<tr>" + "".join(cells) + "</tr>")
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">'
            + "".join(rows) + "</table>")


def steps(items):
    """Numbered steps: an orange number, a bold title and a line of text."""
    rows = []
    for n, (title, text) in enumerate(items, 1):
        rows.append(f'''<tr>
  <td width="44" valign="top" style="padding:0 0 20px;"><div style="width:32px;height:32px;border-radius:16px;background:rgba(255,82,0,.14);border:1px solid rgba(255,82,0,.45);text-align:center;font:700 15px/32px {SANS};color:{ORANGE_TEXT};">{n}</div></td>
  <td valign="top" style="padding:3px 0 20px;"><span style="display:block;font:700 17px/1.3 {SANS};color:{TEXT};">{e(title)}</span>
    <span style="display:block;margin-top:4px;font:400 15px/1.55 {SANS};color:{DIM};">{text}</span></td></tr>''')
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{"".join(rows)}</table>'


def stat_row(items):
    cells = "".join(
        f'''<td class="stat" width="{100 // len(items)}%" valign="top" style="padding:18px 8px;text-align:center;">
  <span style="display:block;font:800 28px/1 {SANS};letter-spacing:-.5px;color:{TEXT};">{e(v)}</span>
  <span style="display:block;margin-top:8px;font:500 12px/1.35 {SANS};color:{FAINT};">{e(l)}</span></td>'''
        for v, l in items)
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
            f'style="background:{PANEL};border:1px solid {LINE};border-radius:16px;"><tr>{cells}</tr></table>')


def update_item(thumb, title, text, url):
    return f'''<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-top:22px;">
  <tr><td width="112" valign="top" style="padding-right:20px;"><img src="{SITE}emails/img/{thumb}" width="92" height="92" alt="" style="display:block;border:0;border-radius:16px;"></td>
  <td valign="top"><span style="display:block;font:700 18px/1.3 {SANS};color:{TEXT};">{e(title)}</span>
    <span style="display:block;margin-top:6px;font:400 15px/1.55 {SANS};color:{DIM};">{text}</span>
    <span style="display:block;margin-top:8px;font:14px {SANS};">{text_link('Learn more', url)}</span></td></tr></table>'''


# --- the shared layout ----------------------------------------------------------------------------------------------

def shell(subject, preheader, rows, campaign, why):
    # Pads the preview text so the inbox doesn't fill the rest of the line with the email's first words.
    filler = "&#8199;&#847;" * 90
    return f'''<!DOCTYPE html>
<html lang="en" xmlns="http://www.w3.org/1999/xhtml">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="x-apple-disable-message-reformatting">
<meta name="color-scheme" content="light dark">
<meta name="supported-color-schemes" content="light dark">
<title>{e(subject)}</title>
<style>
  :root {{ color-scheme: light dark; supported-color-schemes: light dark; }}
  body {{ margin:0; padding:0; background:{BG}; -webkit-text-size-adjust:100%; }}
  a {{ color:{ORANGE_TEXT}; }}
  @media (max-width: 620px) {{
    .card {{ border-radius:0 !important; }}
    .pad {{ padding-left:24px !important; padding-right:24px !important; }}
    .h1 {{ font-size:31px !important; }}
    .col {{ display:block !important; width:100% !important; box-sizing:border-box; padding:0 0 12px !important; }}
    .stat span:first-child {{ font-size:22px !important; }}
  }}
</style>
</head>
<body style="margin:0;padding:0;background:{BG};">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;mso-hide:all;">{e(preheader)}{filler}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{BG}" style="background:{BG};">
<tr><td align="center" style="padding:28px 0 40px;">
  <table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0" style="width:100%;max-width:600px;">
    <tr><td class="pad" style="padding:0 40px 22px;">
      <a href="{link('', campaign)}" style="text-decoration:none;">
        <img src="{SITE}emails/img/logo.png" width="32" height="32" alt="" style="display:inline-block;vertical-align:middle;border:0;border-radius:8px;">
        <span style="display:inline-block;vertical-align:middle;margin-left:10px;font:700 18px/32px {SANS};color:{TEXT};letter-spacing:.2px;">ImpacTAK</span>
      </a></td></tr>
    <tr><td>
      <table role="presentation" class="card" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{CARD}" style="background:{CARD};border:1px solid {LINE};border-radius:22px;overflow:hidden;">
        {"".join(rows)}
        <tr><td style="padding:0 0 44px;">&nbsp;</td></tr>
      </table>
    </td></tr>
    <tr><td class="pad" style="padding:28px 40px 0;font:400 12px/1.6 {SANS};color:{FAINT};">
      <p style="margin:0;">{why} Questions? Just reply, or write to <a href="mailto:{CONTACT}" style="color:{DIM};">{CONTACT}</a>.</p>
      <p style="margin:12px 0 0;">ImpacTAK team alerts and SOS go only to your team; they do not contact emergency services.</p>
      <p style="margin:12px 0 0;">{e(ADDRESS)}</p>
      <p style="margin:12px 0 0;"><a href="{UNSUBSCRIBE}" style="color:{DIM};">Unsubscribe</a> &nbsp;·&nbsp; <a href="{link('privacy/', campaign)}" style="color:{DIM};">Privacy</a> &nbsp;·&nbsp; <a href="{link('', campaign)}" style="color:{DIM};">getimpactak.com</a> &nbsp;·&nbsp; {" &nbsp;·&nbsp; ".join(f'<a href="{x["url"]}" style="color:{DIM};">{x["name"]}</a>' for x in SOCIAL_LIVE)} {INSTAGRAM_HANDLE}</p>
    </td></tr>
  </table>
</td></tr></table>
</body></html>
'''


LIST_WHY = "You're getting this because you joined the ImpacTAK launch list."
USER_WHY = "You're getting this because you signed up for ImpacTAK news."


# --- the emails -----------------------------------------------------------------------------------------------------

def welcome():
    c = "welcome"
    return dict(
        name="Welcome to the launch list", file="01-welcome.html",
        subject="You're on the ImpacTAK launch list",
        preheader="We'll email you the day it's on the App Store. Here's what you'll be able to do.",
        body=shell("You're on the ImpacTAK launch list", "We'll email you the day it's on the App Store.", [
            pad(eyebrow("You're on the list") + h1("Thanks for signing up. Launch day is close.", "Launch day is close.")
                + para("ImpacTAK keeps your team, your maps and your directions working past the last bar of signal. "
                       "We'll email you the day it's on the App Store. Until then, here's how it works.")),
            pad(steps([(t, e(x)) for t, x in HOW]), top=34),
            pad(image("hero-launch.jpg", "ImpacTAK on iPhone: offline directions, team chat and live aircraft", 520, 16), top=6),
            pad(h2(f"{WORDS[len(FEATURES)]} features, one app.")
                + para("Offline maps and directions, encrypted push-to-talk, mesh radios, live aircraft, and "
                       f"{STATS['water']} water sources across all 50 states and DC, to name a few.", top=0)
                + button("See every feature", link("features/", c))),
        ], c, LIST_WHY))


def launch():
    c = "launch"
    picks = ["team", "navigation", "mesh", "emergency"]
    return dict(
        name="Launch day", file="02-launch.html",
        subject="ImpacTAK is live on the App Store",
        preheader="Your team, maps and directions, past the last bar of signal. Free to download today.",
        body=shell("ImpacTAK is live on the App Store", "Free to download today.", [
            pad(eyebrow("Available now · iPhone and Mac") + h1("ImpacTAK is here. Go past the last bar.", "Go past the last bar.")
                + para("Encrypted team chat and push-to-talk, offline maps and turn-by-turn directions, and the places "
                       "you need to find, all working with or without cell service.")
                + button("Download on the App Store", APP_STORE)),
            pad(image("hero-launch.jpg", "ImpacTAK on iPhone: offline directions, team chat and live aircraft", 520, 16), top=34),
            pad(stat_row([(STATS["water"], "water sources"), (STATS["fuel"], "fuel stops"),
                          (STATS["emergency"], "emergency services")]), top=30),
            pad(h2("Start with these") + feature_grid(picks, c), top=40),
            pad(h2("Free to start")
                + para("The app, maps, team chat, push-to-talk and radio connections are free. Add field layers and "
                       "tools one at a time, or get all of them with Pro.", top=0)
                + para(text_link("Compare plans", link("pricing/", c)), raw=True, top=12)),
            rule(),
            pad(para(f"<strong style=\"color:{TEXT};\">Setting up your team?</strong> Create a team in the PTT tab, "
                     "share the QR code, and everyone's on one encrypted channel. "
                     + text_link("Read the setup guide", link("support/", c)), raw=True, top=0), top=30),
        ], c, LIST_WHY))


def spotlight(slug="aircraft"):
    c = f"spotlight-{slug}"
    f = F[slug]
    gets = "".join(
        f'<tr><td width="22" valign="top" style="padding:3px 0 14px;font:700 15px/1.5 {SANS};color:{ORANGE_TEXT};">&#9679;</td>'
        f'<td style="padding:0 0 14px;font:400 15px/1.55 {SANS};color:{DIM};"><strong style="color:{TEXT};">{e(a)}.</strong> {e(b)}</td></tr>'
        for a, b in f["gets"][:4])
    setup = [(t, e(x)) for t, x, _ in f["steps"]][:3]
    return dict(
        name=f"Feature spotlight ({f['short']})", file=f"03-spotlight-{slug}.html",
        subject=f"{f['short']}: {f['tagline'].rstrip('.')}",
        preheader=f"How {f['short'].lower()} works in ImpacTAK, and how to set it up in a minute.",
        body=shell(f["short"], f["tagline"], [
            pad(eyebrow("Feature spotlight") + h1(f["name"]) + para(f["tagline"])),
            pad(image(f"feature-{slug}.jpg", f.get("alt") or f["name"], 520, 16), top=30),
            pad(para(e(f["intro"]), raw=True, top=0, color=DIM)
                + f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-top:22px;">{gets}</table>', top=30),
            rule(16),
            pad(h2("Set it up") + steps(setup), top=30),
            pad(button(f"See {f['short'].lower()} in detail", link(f"features/{slug}/", c), top=0), top=6),
        ], c, USER_WHY))


def update():
    c = "update-vitals"
    items = [
        ("thumb-team-vitals.jpg", "Garmin HRV and resting heart rate",
         "Team Vitals now reads heart rate variability and resting heart rate from Garmin watches, with no internet.",
         link("features/team-vitals/", c)),
        ("thumb-vitals-o2.jpg", "Blood oxygen from Apple Watch",
         "SpO2 readings from Apple Watch now show beside heart rate on the team list.",
         link("features/team-vitals/", c)),
        ("thumb-weather.jpg", "Fahrenheit or Celsius",
         "Choose your scale once in Settings, under Display and map. Weather, water gauges and vitals all follow it.",
         link("features/weather/", c)),
    ]
    return dict(
        name="Update roundup", file="04-update.html",
        subject="New in ImpacTAK: Garmin HRV, blood oxygen and your choice of °F or °C",
        preheader="Three updates to Team Vitals and the map, ready in the App Store now.",
        body=shell("New in ImpacTAK", "Three updates, ready now.", [
            pad(eyebrow("What's new") + h1("Better readings from every wrist.", "every wrist.")
                + para("Three updates, live now. Open the App Store and update ImpacTAK to get them.")),
            pad("".join(update_item(*i) for i in items), top=14),
            pad(button("Update ImpacTAK", APP_STORE), top=10),
        ], c, USER_WHY))


def seasonal():
    c = "season-hunting"
    checklist = [
        ("Download your hunting area", "Save satellite and topo maps for the whole unit while you still have signal."),
        ("Mark camp, stands and access", "Drop points before you leave so they're on every phone in the party."),
        ("Put the party on one channel", "Create a team, share the QR code, and test push-to-talk from the truck."),
        ("Save the nearest ER", f"Turn on Emergency services. {STATS['hospitals']} hospitals are on the map, offline."),
        ("Check your dope", "Pick your load from the ballistics library and drop a target to get the hold."),
    ]
    return dict(
        name="Seasonal (hunting season)", file="05-season-hunting.html",
        subject="Your opening-week checklist",
        preheader="Five things to set up in ImpacTAK before you lose signal.",
        body=shell("Your opening-week checklist", "Five things to set up before you lose signal.", [
            pad(eyebrow("Hunting season") + h1("Set it up at the trailhead, not in the timber.", "not in the timber.")
                + para("Five minutes with signal saves an afternoon without it. Here's what to do before opening day.")),
            pad(image("season-hunting.jpg", "ImpacTAK offline map of backcountry terrain with water sources marked", 520, 16), top=30),
            pad(steps([(t, e(x)) for t, x in checklist]), top=30),
            pad(h2("Built for the hunt") + feature_grid(["maps", "team", "ballistics", "water"], c), top=10),
        ], c, USER_WHY))


# --- images ---------------------------------------------------------------------------------------------------------

def images():
    from PIL import Image, ImageDraw, ImageFilter
    os.makedirs(IMG, exist_ok=True)
    A = os.path.join(ROOT, "assets")

    def shot(name):
        return Image.open(os.path.join(A, "screens", name + ".jpg")).convert("RGB")

    def rounded(im, r):
        m = Image.new("L", im.size, 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], r, fill=255)
        out = Image.new("RGBA", im.size)
        out.paste(im, (0, 0), m)
        return out

    def phone(im, h):
        w = round(im.width * h / im.height)
        p = im.resize((w, h), Image.LANCZOS)
        r = round(w * .13)
        framed = Image.new("RGB", (w + 16, h + 16), (34, 35, 39))
        framed.paste(p, (8, 8))
        return rounded(framed, r + 8)

    def backdrop(w, h):
        topo = Image.open(os.path.join(A, "topo.jpg")).convert("RGB")
        s = max(w / topo.width, h / topo.height)
        topo = topo.resize((round(topo.width * s), round(topo.height * s)), Image.LANCZOS)
        topo = topo.crop(((topo.width - w) // 2, (topo.height - h) // 2, (topo.width - w) // 2 + w, (topo.height - h) // 2 + h))
        bg = Image.blend(Image.new("RGB", (w, h), (8, 8, 10)), topo, .35)
        glow = Image.new("RGB", (w, h), (0, 0, 0))
        ImageDraw.Draw(glow).ellipse([w * .2, h * .25, w * .8, h * 1.2], fill=(255, 82, 0))
        glow = glow.filter(ImageFilter.GaussianBlur(w // 7))
        return Image.blend(bg, Image.eval(glow, lambda v: v), .22).convert("RGBA")

    def place(bg, ph, x, y):
        sh = Image.new("RGBA", bg.size, (0, 0, 0, 0))
        m = Image.new("L", ph.size, 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, ph.width, ph.height], 60, fill=150)
        sh.paste((0, 0, 0, 255), (x, y + 24), m)
        bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(30)))
        bg.alpha_composite(ph, (x, y))

    def save(im, name, w=None):
        im = im.convert("RGB")
        if w:
            im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        im.save(os.path.join(IMG, name), quality=84, optimize=True, progressive=True)

    # Launch hero: three phones, the middle one in front. 1040 px wide: sharp at 520 px on a 2x screen.
    W, H = 1040, 760
    bg = backdrop(W, H)
    side_h, mid_h = 600, 690
    left, right, mid = phone(shot("team-chat"), side_h), phone(shot("aircraft-map"), side_h), phone(shot("nav-guidance"), mid_h)
    place(bg, left, 120, 120)
    place(bg, right, W - 120 - right.width, 120)
    place(bg, mid, (W - mid.width) // 2, 50)
    save(bg, "hero-launch.jpg")

    # One phone on the backdrop, cropped so the bottom runs off the card.
    def single(name, out):
        bg = backdrop(1040, 720)
        p = phone(shot(name), 980)
        place(bg, p, (1040 - p.width) // 2, 60)
        save(bg, out)

    single(F["aircraft"]["shot"], "feature-aircraft.jpg")
    single("water-map", "season-hunting.jpg")

    # Square thumbnails from the part of each screenshot that shows the feature.
    def thumb(name, out, focus=.5, size=184):
        im = shot(name)
        s = im.width
        y = max(0, min(im.height - s, round(im.height * focus - s / 2)))
        t = im.crop((0, y, s, y + s)).resize((size, size), Image.LANCZOS)
        save(rounded(t, 0), out)

    for slug in ["team", "navigation", "mesh", "emergency", "maps", "ballistics", "water", "weather", "team-vitals"]:
        f = F[slug]
        focus = f.get("tile_focus", "center 50%").split()[-1].rstrip("%")
        thumb(f.get("tile") or f["shot"], f"thumb-{slug}.jpg", int(focus) / 100)
    thumb("vitals", "thumb-vitals-o2.jpg", .62)

    logo = Image.open(os.path.join(A, "icon.png")).convert("RGBA").resize((64, 64), Image.LANCZOS)
    logo.save(os.path.join(IMG, "logo.png"), optimize=True)


def index(emails):
    rows = "".join(
        f'''<section><h2>{e(m["name"])}</h2>
<p><b>Subject:</b> {e(m["subject"])}<br><b>Preview text:</b> {e(m["preheader"])}<br><a href="{m["file"]}">Open the HTML</a></p>
<div class="frames"><iframe src="{m["file"]}" style="width:640px"></iframe><iframe src="{m["file"]}" style="width:375px"></iframe></div></section>'''
        for m in emails)
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8"><title>ImpacTAK email templates</title>
<meta name="robots" content="noindex">
<style>body{{background:#1b1b1f;color:#eee;font:15px/1.5 -apple-system,sans-serif;margin:0;padding:30px}}
section{{margin-bottom:50px}}h2{{margin:0 0 6px}}a{{color:#ff6a26}}.frames{{display:flex;gap:24px;align-items:flex-start}}
iframe{{height:1500px;border:1px solid #333;border-radius:10px;background:#000}}</style></head>
<body><h1>ImpacTAK email templates</h1>{rows}</body></html>'''


def main():
    os.makedirs(OUT, exist_ok=True)
    if "--no-images" not in sys.argv:
        images()
    emails = [welcome(), launch(), spotlight("aircraft"), update(), seasonal()]
    for m in emails:
        with open(os.path.join(OUT, m["file"]), "w") as fh:
            fh.write(m["body"])
    with open(os.path.join(OUT, "index.html"), "w") as fh:
        fh.write(index(emails))
    print(f"{len(emails)} emails -> {os.path.relpath(OUT, ROOT)}/")


if __name__ == "__main__":
    main()
