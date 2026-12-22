#!/usr/bin/env python3
"""Builds the ImpacTAK site into the repository root as plain HTML (GitHub Pages serves it as is; see .nojekyll).

    python3 src/build.py

Pages: / (home), /features/, /features/<slug>/, /pricing/, /support/, /privacy/. Text lives in src/content.py, the
support and privacy pages in src/support.md and src/privacy.md. Links are relative, so the site works on the
github.io address and on its own domain alike.
"""
import html
import itertools
import json
import re
from pathlib import Path

import content as C

ROOT = Path(__file__).resolve().parents[1]
E = html.escape
BY_SLUG = {f["slug"]: f for f in C.FEATURES}

APPLE = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M16.37 12.6c-.02-2.2 1.8-3.26 1.88-3.31-1.03-1.5-2.62-1.7-3.18-1.73-1.35-.14-2.64.8-3.33.8-.69 0-1.74-.78-2.87-.76-1.47.02-2.84.86-3.6 2.18-1.54 2.67-.39 6.62 1.1 8.79.73 1.06 1.6 2.25 2.73 2.2 1.1-.04 1.51-.71 2.84-.71 1.32 0 1.7.71 2.86.69 1.18-.02 1.93-1.08 2.65-2.14.84-1.23 1.18-2.42 1.2-2.48-.03-.01-2.3-.88-2.32-3.53zM14.2 6.13c.6-.73 1.01-1.75.9-2.76-.87.04-1.92.58-2.54 1.31-.56.65-1.05 1.69-.92 2.68.97.08 1.96-.49 2.56-1.23z"/></svg>'
LOCK = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 1.8a5.2 5.2 0 0 0-5.2 5.2v3H6a2.2 2.2 0 0 0-2.2 2.2v8.6A2.2 2.2 0 0 0 6 23h12a2.2 2.2 0 0 0 2.2-2.2v-8.6A2.2 2.2 0 0 0 18 10h-.8V7A5.2 5.2 0 0 0 12 1.8zm-3.2 5.2a3.2 3.2 0 1 1 6.4 0v3H8.8V7z"/></svg>'

RADIO = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M12 13v9M9 22h6"/><circle cx="12" cy="10" r="2.2" fill="currentColor" stroke="none"/><path d="M8.2 6.2a5.4 5.4 0 0 0 0 7.6M15.8 6.2a5.4 5.4 0 0 1 0 7.6M5.4 3.4a9.4 9.4 0 0 0 0 13.2M18.6 3.4a9.4 9.4 0 0 1 0 13.2"/></svg>'


def shot(root, name):
    return f"{root}assets/screens/{name}.jpg"


def media(root, name, alt="", lazy=False):
    """A screenshot, or for "clip:<name>" a short silent recording of the app that plays when it's on screen."""
    if name.startswith("clip:"):
        clip = name[5:]
        return (f'<video muted loop playsinline preload="none" data-src="{root}assets/clips/{clip}.mp4" '
                f'poster="{root}assets/clips/{clip}.jpg" aria-label="{E(alt)}"></video>')
    loading = ' loading="lazy"' if lazy else ""
    return f'<img src="{shot(root, name)}" alt="{E(alt)}"{loading}>'


def price_line(f):
    if f["price"] == C.FREE:
        return "<b>Included free</b> with ImpacTAK"
    return f"<b>{E(f['price'])}</b> · a one-time purchase, or included in ImpacTAK Pro"


_form_ids = itertools.count(1)


def cta(root, source, label="Notify me at launch", small=False, note=True):
    """The page's call to action: before launch the email form for the launch list, after it an App Store button."""
    if C.LAUNCHED:
        return f'<a class="button{" small" if small else ""}" href="{C.APP_STORE}">{APPLE}{"App Store" if small else "Download on the App Store"}</a>'
    n = next(_form_ids)
    fine = '<p class="form-note" role="status">One email when it\'s on the App Store. No spam, unsubscribe anytime.</p>' if note else '<p class="form-note" role="status"></p>'
    return (f'<form class="notify" method="post" action="{E(C.WAITLIST_ENDPOINT or "mailto:" + C.CONTACT)}" '
            f'data-endpoint="{E(C.WAITLIST_ENDPOINT)}" data-mailto="{E(C.CONTACT)}" data-source="{E(source)}">'
            f'<label class="sr" for="email-{n}">Email address</label>'
            f'<input id="email-{n}" type="email" name="email" required autocomplete="email" placeholder="you@example.com">'
            f'<input class="sr" type="text" name="company" tabindex="-1" autocomplete="off" aria-hidden="true">'
            f'<button class="button" type="submit">{E(label)}</button>{fine}</form>')


def nav_cta(root):
    if C.LAUNCHED:
        return f'<a class="button small" href="{C.APP_STORE}">{APPLE}App Store</a>'
    return '<a class="button small" href="#notify">Get notified</a>'


def notify_band(root, source):
    if C.LAUNCHED:
        return f"""<div class="band topo dim" id="notify">
  <div class="wrap"><h2>Take it past <em>the last bar</em>.</h2><p>Free on the App Store for iPhone and Mac.</p>
  {cta(root, source)}</div>
</div>"""
    return f"""<div class="band topo dim" id="notify">
  <div class="wrap"><span class="eyebrow">Coming soon to the App Store</span><h2>Be first <em>past the last bar</em>.</h2>
  <p>ImpacTAK is almost ready for iPhone and Mac. Leave your email and we'll tell you the day it's out.</p>
  {cta(root, source)}</div>
</div>"""


def og_image(slug):
    """The page's 1200×630 social card from src/make_og.py, or the app icon when there isn't one."""
    return f"{SITE}/assets/og/{slug}.jpg" if (ROOT / "assets" / "og" / f"{slug}.jpg").exists() else f"{SITE}/assets/icon.png"


INSTAGRAM_ICON = ('<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2">'
                  '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/>'
                  '<circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/></svg>')


_SVG = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round">'
# Outline icons for the footer's profile row; a profile without one shows its name.
SOCIAL_ICONS = {
    "Instagram": INSTAGRAM_ICON.replace('width="18" height="18"', 'width="20" height="20"'),
    "YouTube": _SVG + '<rect x="2.5" y="5" width="19" height="14" rx="4"/><path d="M10 9l5 3-5 3z" fill="currentColor"/></svg>',
    "Facebook": _SVG + '<path d="M14 8h3V4h-3a4 4 0 0 0-4 4v3H7v4h3v7h4v-7h3l1-4h-4V8z"/></svg>',
    "X": _SVG + '<path d="M4 4l16 16M20 4L4 20" stroke-linecap="round"/></svg>',
    "Threads": _SVG + '<circle cx="12" cy="12" r="3.5"/><path d="M15.5 9v4.5a2.5 2.5 0 0 0 5 0V12a8.5 8.5 0 1 0-3.4 6.8" stroke-linecap="round"/></svg>',
    "Bluesky": _SVG + '<path d="M12 11C10.5 8 7 5 4.5 4.5 3 4.2 3 5.5 3.3 7.5c.4 2.5 1.5 4 4.2 4.2-2.8.6-3.3 2.4-1.5 4.1C8.6 18.2 10.5 15.5 12 13c1.5 2.5 3.4 5.2 6 2.8 1.8-1.7 1.3-3.5-1.5-4.1 2.7-.2 3.8-1.7 4.2-4.2.3-2-.3-3.3-1.2-3C17 5 13.5 8 12 11z"/></svg>',
    "Reddit": _SVG + '<ellipse cx="12" cy="14" rx="8" ry="5.5"/><circle cx="9" cy="13.5" r="1" fill="currentColor" stroke="none"/><circle cx="15" cy="13.5" r="1" fill="currentColor" stroke="none"/><path d="M9.5 16.5c1.5 1 3.5 1 5 0M12 8.5l1-4.5 3.5 1" stroke-linecap="round"/><circle cx="18" cy="5" r="1.3"/></svg>',
}


def social_links():
    """Instagram with its icon when it's the only profile; once there are more, a row of names after the handle."""
    live = C.SOCIAL_LIVE
    if len(live) == 1:
        return f'<a class="social" href="{live[0]["url"]}" rel="me">{INSTAGRAM_ICON}<span>{C.INSTAGRAM_HANDLE} on {live[0]["name"]}</span></a>'
    def link(x):
        icon = SOCIAL_ICONS.get(x["name"])
        body = icon if icon else x["name"]
        return f'<a href="{x["url"]}" rel="me" aria-label="{C.INSTAGRAM_HANDLE} on {x["name"]}" title="{x["name"]}">{body}</a>'
    return (f'<span class="social-row"><span>Follow {C.INSTAGRAM_HANDLE}</span>'
            f'<span class="social-icons">{"".join(link(x) for x in live)}</span></span>')


def organization_head():
    org = {"@context": "https://schema.org", "@type": "Organization", "name": "ImpacTAK", "url": SITE,
           "logo": SITE + "/assets/icon.png", "email": C.CONTACT, "sameAs": [x["url"] for x in C.SOCIAL_LIVE],
           "parentOrganization": {"@type": "Organization", "name": "Vaquero Technologies"}}
    return f'<script type="application/ld+json">{json.dumps(org)}</script>\n'


def launch_head():
    if not C.LAUNCHED:
        return ""
    app = {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "ImpacTAK",
           "operatingSystem": "iOS, macOS", "applicationCategory": "NavigationApplication", "url": SITE,
           "downloadUrl": C.APP_STORE_PLAIN, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}}
    tag = f", affiliate-data=pt={C.APP_STORE_PT}&amp;ct={C.APP_STORE_CAMPAIGN}" if C.APP_STORE_PT else ""
    return (f'<meta name="apple-itunes-app" content="app-id={C.APP_STORE_ID}{tag}">\n'
            f'<script type="application/ld+json">{json.dumps(app)}</script>\n')


# The site's own address: canonical links, social previews, sitemap and the GitHub Pages CNAME.
SITE = "https://getimpactak.com"
PAGES = []


def goatcounter_head():
    """Cookieless visit and click counts; nothing is stored in the browser and no personal data is collected."""
    if not C.GOATCOUNTER: return ""
    return (f'<script data-goatcounter="https://{C.GOATCOUNTER}.goatcounter.com/count" async '
            f'src="//gc.zgo.at/count.js"></script>\n')


def page(title, description, root, body, og="home", band=True):
    menu = []
    for gid, gname in C.GROUPS:
        menu.append(f'<div><div class="group">{E(gname)}</div>' + "".join(
            f'<a href="{root}features/{f["slug"]}/">{E(f["short"])}<span>{E(f["tagline"].rstrip("."))}</span></a>'
            for f in C.FEATURES if f["group"] == gid) + "</div>")
    # Five groups in three columns: pair the shorter ones.
    cols = [menu[0] + menu[1], menu[2], menu[3] + menu[4]]
    mega = "".join(f"<div>{c}</div>" for c in cols)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(description)}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(description)}">
<link rel="canonical" href="__CANONICAL__">
<meta property="og:url" content="__CANONICAL__">
<meta property="og:image" content="{og_image(og)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
{organization_head() if root == '' else ''}{launch_head()}
<meta name="theme-color" content="#000000">
<link rel="icon" href="{root}assets/icon.png">
<link rel="apple-touch-icon" href="{root}assets/apple-touch-icon.png">
<link rel="stylesheet" href="{root}assets/site.css">
<script src="{root}assets/site.js" defer></script>
{goatcounter_head()}</head>
<body>
<header class="top">
  <div class="wrap">
    <a class="brand" href="{root}"><img src="{root}assets/icon.png" alt="">ImpacTAK</a>
    <button class="menu-toggle" aria-expanded="false" aria-label="Menu">Menu</button>
    <nav class="nav">
      <div class="menu"><button aria-haspopup="true">Features</button>
        <div class="mega">{mega}<div class="all"><a href="{root}features/">All Features →</a></div></div>
      </div>
      <a href="{root}pricing/">Pricing</a>
      <a href="{root}support/">Support</a>
      {nav_cta(root)}
    </nav>
  </div>
</header>
<main>
{body}
{notify_band(root, og) if band else ""}
</main>
{footer(root)}
</body>
</html>
"""


def footer(root):
    def links(gids):
        return "".join(f'<a href="{root}features/{f["slug"]}/">{E(f["short"])}</a>' for f in C.FEATURES if f["group"] in gids)
    return f"""<footer>
  <div class="wrap">
    <div>
      <a class="brand" href="{root}"><img src="{root}assets/icon.png" alt="">ImpacTAK</a>
      <p style="margin-top:16px;max-width:26em">Team maps, push-to-talk and field tools for iPhone that work with or without signal.</p>
      <p style="margin-top:18px">{f'<a class="button small" href="{C.APP_STORE}">{APPLE}Download on the App Store</a>' if C.LAUNCHED else f'<a class="button small" href="#notify">Get notified at launch</a>'}</p>
      <p style="margin-top:14px">{social_links()}</p>
    </div>
    <div><h4>Team and Maps</h4>{links({"team", "map"})}</div>
    <div><h4>Around You and Tools</h4>{links({"awareness", "tools"})}</div>
    <div><h4>Places to Find</h4>{links({"layers"})}<h4 style="margin-top:26px">ImpacTAK</h4>
      <a href="{root}pricing/">Pricing</a><a href="{root}support/">Support</a><a href="{root}privacy/">Privacy Policy</a><a href="mailto:{C.CONTACT}">Contact</a></div>
    <p class="legal">© 2026 Vaquero Technologies. ImpacTAK team alerts and SOS go only to your team; they do not contact emergency services. Map and layer data come from public sources and can be incomplete or out of date. Meshtastic, MeshCore, Garmin, Apple Watch, DJI and other names belong to their owners; ImpacTAK isn't affiliated with them.</p>
  </div>
</footer>"""


def walkthrough(root, steps):
    n = len(steps)
    imgs = "".join(media(root, s[2], s[0]) for s in steps)
    items = "".join(
        f'<li><div class="count">{i + 1:02d} / {n:02d}<i></i></div><h3>{E(t)}</h3><p>{E(d)}</p>'
        f'<div class="phone sm shot">{media(root, img, t, lazy=True)}</div></li>'
        for i, (t, d, img) in enumerate(steps))
    return f'<div class="walk"><div class="stage"><div class="phone">{imgs}</div></div><ol>{items}</ol></div>'


def stats_html(stats, cls=""):
    return f'<div class="stats {cls}">' + "".join(f"<div><b>{E(v)}</b><span>{E(l)}</span></div>" for v, l in stats) + "</div>"


def home():
    root = ""
    s = C.STATS
    big = [(s["water"], "water sources mapped"), (s["fuel"], "fuel stops"), (s["plates"], "plate readers mapped"),
           (s["emergency"], "hospitals, fire, police and EMS"), (s["cameras"], "live camera views"),
           (s["repeaters"], "repeaters, with programming steps"), (s["states"], "states with offline road packs"),
           (s["bullets"], "bullets in the ballistics library")]
    headline = ["team", "navigation", "mesh", "drones", "emergency", "cameras", "repeaters", "ballistics"]
    tiles = "".join(
        f'<a class="tile" href="features/{f["slug"]}/"><div class="shot-wrap"><img src="{shot(root, f.get("tile", f["shot"]))}" alt="" '
        f'loading="lazy" style="object-position:{f["tile_focus"]}"></div>'
        f'<div class="cap"><small>{E(dict(C.GROUPS)[f["group"]])}</small><h3>{E(f["short"])}</h3><p>{E(f["tagline"])}</p></div></a>'
        for f in (BY_SLUG[k] for k in headline))
    rest = [f for f in C.FEATURES if f["slug"] not in headline]
    cells = "".join(f'<div><h3><a href="features/{f["slug"]}/" style="color:inherit">{E(f["short"])}</a></h3><p>{E(f["tagline"])}</p></div>' for f in rest)
    who = "".join(f'<a href="features/{slug}/"><b>{E(w)}</b><span>{E(d)}</span></a>' for w, d, slug in C.AUDIENCE)
    how = "".join(f'<li><span class="n">{i}</span><h3>{E(h)}</h3><p>{E(d)}</p></li>' for i, (h, d) in enumerate(C.HOW, 1))
    faq = "".join(f'<details><summary>{E(q)}</summary>' + (f'<div class="answer">{a.format(root=root)}</div>' if "<ul>" in a
                  else f'<p>{a.format(root=root)}</p>') + '</details>' for q, a in C.FAQ)
    day = [
        ("Plan the ground", "Save the area offline, drop points and routes, and share them with the team in one tap.", "clip:maps-route"),
        ("Move with no signal", "Turn-by-turn directions and rerouting from road packs on your phone.", "clip:navigation"),
        ("Stay on one channel", "Push-to-talk and encrypted chat over your relay, a mesh radio or a direct link.", "clip:team"),
        ("Watch the sky", "Aircraft and Remote ID drones around you, live on the map.", "clip:aircraft"),
    ]
    status = '<span class="soon">Coming soon to the App Store</span>' if not C.LAUNCHED else ""
    body = f"""
<div class="hero topo">
  <div class="wrap">
    <div>
      <span class="eyebrow">End-to-end encrypted · Works without signal</span>
      <h1>Your team, your map, your shot. <em>No signal needed.</em></h1>
      <p class="lead">ImpacTAK is a field app for iPhone and Mac: offline maps and turn-by-turn, encrypted team chat and push-to-talk, mesh radios, and millions of mapped places you need when things go sideways.</p>
      <div class="cta">{status}{cta(root, "home-hero")}</div>
      <p class="fine">Free to download. Maps, team chat, push-to-talk and radio connections are free. <a href="features/">See every feature →</a></p>
    </div>
    <div class="devices trio">
      <div class="dev-mac"><img src="{root}assets/hero-mac.jpg" width="1200" height="800" alt="ImpacTAK on a MacBook Pro: the Denver map with emergency and fuel layers" style="-webkit-mask-image: url({root}assets/hero-mac-mask.png); mask-image: url({root}assets/hero-mac-mask.png)"></div>
      <div class="dev-phone"><img src="{root}assets/hero-iphone.jpg" width="480" height="980" alt="ImpacTAK on iPhone: fire, police, ER, urgent care and fuel around you on a satellite map" style="-webkit-mask-image: url({root}assets/hero-iphone-mask.png); mask-image: url({root}assets/hero-iphone-mask.png)"></div>
    </div>
  </div>
</div>

<section class="tight who-row">
  <div class="wrap"><span class="eyebrow">Built for</span><div class="who">{who}</div></div>
</section>

<section>
  <div class="wrap">
    <div class="head"><span class="eyebrow">What it does</span><h2>One app instead of <em>six</em>.</h2>
      <p>Maps, radio, team chat, navigation and the places you'd otherwise look up one website at a time, on one screen that keeps working past the last cell tower.</p></div>
    <div class="tiles">{tiles}</div>
    <p style="margin-top:26px"><a href="features/">See all {len(C.FEATURES)} features →</a></p>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="head"><span class="eyebrow">How it works</span><h2>Ready in <em>three steps</em>.</h2></div>
    <ol class="how">{how}</ol>
  </div>
</section>

<section class="tight">
  <div class="wrap">
    <div class="head" style="margin-bottom:32px"><span class="eyebrow">On your phone, offline</span><h2>Millions of places, <em>no signal needed</em>.</h2></div>
    {stats_html(big)}
  </div>
</section>

<section>
  <div class="wrap">
    <div class="head"><span class="eyebrow">A day in the field</span><h2>From plan to destination, <em>on one map</em>.</h2></div>
    {walkthrough(root, day)}
  </div>
</section>

<section class="topo dim">
  <div class="wrap lock">
    {RADIO}
    <h2>Your radios connect <em>free</em>.</h2>
    <p>Pair a Meshtastic or MeshCore radio, an APRS radio such as the BTECH UV-PRO, UV-50PRO or Vero VR-N76, or a Reticulum gateway, at no charge. Positions and messages go over the air with no cell service, and land on the same map as your team.</p>
    <div class="chips"><span>Meshtastic</span><span>MeshCore</span><span>APRS</span><span>Reticulum</span></div>
    <p style="margin-top:26px"><a href="features/mesh/">See how radios work in ImpacTAK →</a></p>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="head"><span class="eyebrow">Everything else</span><h2>Downloaded by state. <em>Ready offline.</em></h2>
      <p>Public data from USGS, the FAA, the Department of Energy, CMS, OpenStreetMap and HearHam, cleaned up and packed into small downloads for each state.</p></div>
    <div class="cells">{cells}</div>
  </div>
</section>

<section class="topo dim">
  <div class="wrap lock">
    {LOCK}
    <h2>Encrypted on your phone. <em>Readable only by your team.</em></h2>
    <p>Chat, photos, voice, positions and markers are encrypted before they leave your iPhone. They travel through your own relay, a mesh radio or a direct link. No ads, no tracking, no account.</p>
    <div class="chips"><span>Chat</span><span>Photos</span><span>Push-to-talk</span><span>Positions</span><span>Markers</span><span>Routes</span></div>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="head"><span class="eyebrow">Pricing</span><h2>Free to start. <em>Pay for what you use.</em></h2>
      <p>Each field layer and tool is a one-time purchase, or ImpacTAK Pro unlocks all of them, including ones added later. Family Sharing works for every purchase.</p></div>
    {plans_html()}
    <p style="margin-top:22px"><a href="pricing/">Compare what's free and what each purchase adds →</a></p>
  </div>
</section>

<section>
  <div class="wrap faq-wrap">
    <div class="head"><span class="eyebrow">Questions</span><h2>Good to <em>know</em>.</h2>
      <p>Something else? <a href="mailto:{C.CONTACT}">{C.CONTACT}</a></p></div>
    <div class="faq">{faq}</div>
  </div>
</section>
"""
    return page("ImpacTAK · Team maps, push-to-talk and field tools that work without signal",
                "Offline maps and navigation, encrypted team chat and push-to-talk, mesh radios, ballistics, drones and millions of mapped field places for iPhone.",
                root, body, og="home")


def plans_html():
    return '<div class="plans">' + "".join(
        f'<div class="plan{" best" if name == "Pro yearly" else ""}"><small>{E(name)}</small><div class="amount">{E(amount)}</div>'
        f'<div class="per">{E(per)}</div><p>{E(text)}</p></div>' for name, amount, per, text in C.PLANS) + "</div>"


def feature_page(i, f):
    root = "../../"
    gets = "".join(f"<div><b>{E(a)}</b><p>{E(b)}</p></div>" for a, b in f["gets"])
    free = "".join(f"<li>{E(x)}</li>" for x in f["free"])
    if f["paid"]:
        paid = "".join(f"<li>{E(x)}</li>" for x in f["paid"])
        compare = f"""<div class="compare">
      <div><h3>Free <small>with ImpacTAK</small></h3><ul>{free}</ul></div>
      <div class="paid"><h3>{E(f['price'])} <small>one-time purchase · or in Pro</small></h3><ul>{paid}</ul></div>
    </div>"""
    else:
        compare = f'<div class="compare"><div class="paid" style="grid-column:1/-1"><h3>Included free <small>no purchase needed</small></h3><ul>{free}</ul></div></div>'
    lists = lambda xs: "<ul>" + "".join(f"<li>{E(x)}</li>" for x in xs) + "</ul>"
    prev, nxt = C.FEATURES[i - 1], C.FEATURES[(i + 1) % len(C.FEATURES)]
    walk = ""
    if f["steps"]:
        walk = f"""<section>
  <div class="wrap">
    <div class="head"><span class="eyebrow">How it works</span><h2>{E(f['short'])}, <em>step by step</em>.</h2></div>
    {walkthrough(root, f['steps'])}
  </div>
</section>"""
    body = f"""
<div class="hero topo">
  <div class="wrap">
    <div>
      <div class="crumbs"><a href="{root}features/">Features</a> / {E(dict(C.GROUPS)[f['group']])}</div>
      <span class="eyebrow">{E(f['short'])}</span>
      <h1 style="font-size:clamp(40px,5.4vw,72px)">{E(f['name'])}</h1>
      <p class="lead">{E(f['tagline'])}</p>
      <div class="price-pill">{price_line(f)}</div>
      <div class="cta">{cta(root, f["slug"])}</div>
    </div>
    <div style="display:flex;justify-content:center"><div class="phone" style="width:300px;transform:rotate(2deg)"><img src="{shot(root, f['shot'])}" alt="{E(f['alt'])}"></div></div>
  </div>
</div>

<section class="tight">
  <div class="wrap">{stats_html(f['stats'], 'three')}</div>
</section>

<section>
  <div class="wrap">
    <div class="head"><span class="eyebrow">Why it's in the app</span><p style="color:var(--text);font-size:clamp(21px,2.2vw,28px);line-height:1.4;margin-top:20px">{E(f['intro'])}</p></div>
    <div class="head" style="margin:72px 0 24px"><span class="eyebrow">What you get</span></div>
    <div class="gets">{gets}</div>
  </div>
</section>

{walk}

<section>
  <div class="wrap">
    <div class="head"><span class="eyebrow">Free and unlocked</span><h2>What you get <em>for what you pay</em>.</h2></div>
    {compare}
  </div>
</section>

<section>
  <div class="wrap">
    <div class="notes">
      <div><h3>Where the data comes from</h3>{lists(f['sources'])}</div>
      <div><h3>Field notes</h3>{lists(f['notes'])}</div>
      <div><h3>What you need</h3>{lists(f['requires'])}</div>
    </div>
  </div>
</section>

<section class="tight">
  <div class="wrap next">
    <a href="{root}features/{prev['slug']}/"><small>← Previous</small><b>{E(prev['short'])}</b></a>
    <a href="{root}features/{nxt['slug']}/"><small>Next →</small><b>{E(nxt['short'])}</b></a>
  </div>
</section>
"""
    return page(f"{f['name']} · ImpacTAK", f["tagline"], root, body, og=f["slug"])


def features_index():
    root = "../"
    groups = ""
    for gid, gname in C.GROUPS:
        cards = "".join(
            f'<a class="card" href="{f["slug"]}/"><img src="{shot(root, f["shot"])}" alt="{E(f["alt"])}" loading="lazy"><div><h3>{E(f["short"])}</h3>'
            f'<p>{E(f["tagline"])}</p><div class="stat">{E(f["stats"][0][0])} {E(f["stats"][0][1])}</div></div></a>'
            for f in C.FEATURES if f["group"] == gid)
        groups += f'<div class="index-group"><span class="eyebrow">{E(gname)}</span><div class="list">{cards}</div></div>'
    body = f"""
<div class="hero topo" style="padding-bottom:40px">
  <div class="wrap" style="display:block">
    <span class="eyebrow">Features</span>
    <h1 style="margin-top:22px">Everything in <em>ImpacTAK</em>.</h1>
    <p class="lead">Every feature has its own page: what it does, the numbers behind it, what's free, and its honest limits.</p>
  </div>
</div>
<section style="border-top:0;padding-top:40px"><div class="wrap">{groups}</div></section>
"""
    return page("Features · ImpacTAK", "Every ImpacTAK feature, with what it gives you and what it costs.", root, body, og="features")


def pricing():
    root = "../"
    rows = "".join(
        f'<tr><td><a href="{root}features/{f["slug"]}/">{E(f["short"])}</a></td><td data-label="Purchase">{E(f["price"] if f["price"] != C.FREE else "Free")}</td>'
        f'<td data-label="Free">{"; ".join(E(x) for x in f["free"])}</td><td data-label="Unlocked">{"; ".join(E(x) for x in f["paid"]) or "Nothing to buy"}</td></tr>'
        for f in C.FEATURES)
    body = f"""
<div class="hero topo" style="padding-bottom:48px">
  <div class="wrap" style="display:block">
    <span class="eyebrow">Pricing</span>
    <h1 style="margin-top:22px">Free to start. <em>Pay for what you use.</em></h1>
    <p class="lead">The app is free. Each field layer and tool is a one-time $4.99, or ImpacTAK Pro unlocks every one of them, including features added later. Family Sharing works for every purchase.</p>
  </div>
</div>
<section style="border-top:0;padding-top:30px"><div class="wrap">{plans_html()}<p class="muted" style="margin-top:18px;font-size:14px">U.S. prices. App Store pricing applies in other countries. Pro renews until you cancel in your Apple Account settings.</p>
  <p style="margin-top:14px">Connecting your radios is always free: <a href="{root}features/mesh/">Meshtastic, MeshCore, APRS and Reticulum</a>, with no purchase or subscription.</p></div></section>
<section><div class="wrap">
  <div class="head"><span class="eyebrow">Feature by feature</span><h2>What's free, and what <em>each purchase adds</em>.</h2></div>
  <div class="matrix-wrap"><table class="matrix"><thead><tr><th>Feature</th><th>Purchase</th><th>Free</th><th>Unlocked</th></tr></thead><tbody>{rows}</tbody></table></div>
</div></section>
"""
    return page("Pricing · ImpacTAK", "ImpacTAK is free. Each field feature is $4.99 once, or every feature with ImpacTAK Pro.", root, body, og="pricing")


def markdown(text, root):
    """Just enough Markdown for the support and privacy pages."""
    text = re.sub(r"^---.*?---\s*", "", text, flags=re.S).replace("{{ site.baseurl }}/", root)
    out, para, items, toc = [], [], [], []

    def inline(s):
        s = E(s, quote=False)
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", r'<img class="shot" src="\2" alt="\1" loading="lazy">', s)
        s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
        return s

    def flush():
        if para: out.append(f"<p>{inline(' '.join(para))}</p>"); para.clear()
        if items: out.append("<ul>" + "".join(f"<li>{inline(x)}</li>" for x in items) + "</ul>"); items.clear()

    for line in text.splitlines():
        m = re.match(r"^(#{1,3})\s+(.*)", line)
        if m:
            flush(); n = len(m.group(1)); hid = re.sub(r"[^a-z0-9]+", "-", m.group(2).lower()).strip("-")
            if n > 1: toc.append((n, hid, m.group(2)))
            out.append(f'<h{n} id="{hid}">{inline(m.group(2))}</h{n}>')
        elif line.strip() == "[toc]":
            flush(); out.append("\0TOC\0")
        elif re.match(r"^\s*[-*]\s+", line):
            if para: flush()
            items.append(re.sub(r"^\s*[-*]\s+", "", line))
        elif not line.strip():
            flush()
        else:
            if items: flush()
            para.append(line.strip())
    flush()
    jump = ('<nav class="toc" aria-label="On this page"><h4>On this page</h4><ul>' + "".join(
        f'<li class="l{n}"><a href="#{hid}">{inline(text)}</a></li>' for n, hid, text in toc) + "</ul></nav>")
    return "\n".join(out).replace("\0TOC\0", jump)


def prose(slug, title, description):
    root = "../"
    md = (ROOT / "src" / f"{slug}.md").read_text()
    body = f'<section style="border-top:0;padding-top:72px"><div class="wrap prose">{markdown(md, root)}</div></section>'
    return page(title, description, root, body, og=slug)


def write(rel, text):
    if rel.endswith(".html"):
        url = SITE + "/" + rel.removesuffix("index.html")
        text = text.replace("__CANONICAL__", url)
        PAGES.append(url)
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


if __name__ == "__main__":
    write("index.html", home())
    write("features/index.html", features_index())
    for i, f in enumerate(C.FEATURES):
        write(f"features/{f['slug']}/index.html", feature_page(i, f))
    write("pricing/index.html", pricing())
    write("support/index.html", prose("support", "Support · ImpacTAK", "Help with ImpacTAK."))
    write("privacy/index.html", prose("privacy", "Privacy policy · ImpacTAK", "How ImpacTAK handles your data."))
    write(".nojekyll", "")
    write("CNAME", SITE.removeprefix("https://") + "\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"  <url><loc>{u}</loc></url>\n" for u in PAGES) + "</urlset>\n")
    print("Built", 5 + len(C.FEATURES), "pages")
