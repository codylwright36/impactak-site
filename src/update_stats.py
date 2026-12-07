"""Recount every number the site and the reels show, and write stats.json.

    python src/update_stats.py                 # content server + newest app checkout under work/
    python src/update_stats.py /path/to/app    # a specific app checkout
    python src/update_stats.py --catalog-only  # content server only (the daily GitHub workflow)

Map layer counts (water, fuel, emergency, plate readers, repeaters and their breakdowns) come from the content server,
https://content.getimpactak.com/catalog.json and the per-state layer files it lists, so they match what the app
downloads. Bullet counts follow BulletLibrary.parse / parseAmmo in the app's Sources/BallisticsKit; without an app
checkout (as on GitHub) the last ballistics counts are kept. Live camera counts aren't on the content server yet and
are edited in stats.json by hand. Never type a count into content.py or the reel scripts.
"""
import collections, concurrent.futures, glob, hashlib, json, os, re, subprocess, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(HERE, "stats.json")
KIT = os.path.join("Sources", "BallisticsKit")
CONTENT = "https://content.getimpactak.com/"
CACHE = os.path.join(HERE, "..", ".cache", "layers")


def num(s):
    try:
        float(s); return True
    except ValueError:
        return False


def find_app():
    best = None
    for lib in glob.glob(os.path.join(WORK, "*", KIT, "BulletLibrary.swift")):
        root = lib[: -len(os.path.join(KIT, "BulletLibrary.swift")) - 1]
        r = subprocess.run(["git", "-C", root, "log", "-1", "--format=%ct", "--", KIT], capture_output=True, text=True)
        t = int(r.stdout.strip() or os.path.getmtime(lib))
        if not best or t > best[0]:
            best = (t, root)
    if not best:
        raise SystemExit("No app checkout with Sources/BallisticsKit found under " + WORK)
    return best[1]


def strings(root):
    """Every `static let name = "..."` / triple-quoted string in BallisticsKit, by name."""
    out = {}
    for f in glob.glob(os.path.join(root, KIT, "*.swift")):
        t = open(f, encoding="utf-8").read()
        for name, body in re.findall(r'static let (\w+)\s*=\s*"""\n(.*?)\n\s*"""', t, re.S):
            out[name] = body
        for name, body in re.findall(r'static let (\w+)\s*=\s*"([^"\n]*)"', t):
            out.setdefault(name, body)
    return out


def bullets(raw):
    n = 0
    for line in raw.split("\n"):
        c = line.split("|")
        if len(c) >= 5 and num(c[0]) and num(c[1]) and (num(c[2]) or num(c[3])):
            n += 1
    return n


def ammo(raw):
    comp = loads = 0
    for line in raw.split("\n"):
        if line.startswith("#"):
            continue
        c = [x.strip() for x in line.split("|")]
        if len(c) < 7 or not (num(c[1]) and num(c[2]) and (num(c[3]) or num(c[4]))):
            continue
        if c[0].lower() == "component":
            comp += 1
        elif num(c[6]):
            loads += 1
    return comp, loads


def library(root):
    src = open(os.path.join(root, KIT, "BulletLibrary.swift"), encoding="utf-8").read()
    names = dict(re.findall(r'(\w+) = "([^"]+)"', src.split("enum BulletMaker", 1)[1].split("}", 1)[0]))
    s = strings(root)
    per = {}
    for parts, maker in re.findall(r'\bparse\(([\w\s+"\\n]+?), maker: \.(\w+)\)', src):
        raw = "\n".join(s[v] for v in re.findall(r"\b(\w+(?:Raw|Extra))\b", parts))
        per.setdefault(names[maker], [0, 0])[0] += bullets(raw)
    for var, maker in re.findall(r"parseAmmo\((\w+), maker: \.(\w+)\)", src):
        comp, loads = ammo(s[var])
        p = per.setdefault(names[maker], [0, 0])
        p[0] += comp; p[1] += loads
    return per


def fetch(path, tries=5):
    for n in range(tries):
        try:
            req = urllib.request.Request(CONTENT + path, headers={"User-Agent": "impactak-site-stats"})
            return urllib.request.urlopen(req, timeout=60).read()
        except Exception as e:
            if n == tries - 1:
                raise
            print(f"  retry {path}: {e}", flush=True)
            time.sleep(5 * (n + 1))


def layer_items(entry):
    """A state's layer file, from the cache when its sha256 still matches the catalog."""
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, entry["sha256"] + ".json")
    if not os.path.exists(p):
        b = fetch(entry["file"])
        if hashlib.sha256(b).hexdigest() != entry["sha256"]:
            return None  # the server rebuilt this file after we read the catalog
        open(p + ".part", "wb").write(b)
        os.replace(p + ".part", p)
    return json.load(open(p))["items"]


def catalog():
    for attempt in range(3):
        cat = json.loads(fetch("catalog.json"))
        L = cat["layers"]
        jobs = [(name, e) for name in ("emergency", "fuel", "repeaters", "alpr") for e in L[name]["states"].values()]
        kinds = collections.defaultdict(collections.Counter)
        with concurrent.futures.ThreadPoolExecutor(4) as ex:
            got = list(ex.map(lambda j: (j[0], layer_items(j[1])), jobs))
        if any(items is None for _, items in got):
            print("  catalog changed while reading it; starting over", flush=True)
            continue
        for name, items in got:
            for i in items:
                kinds[name][i.get("k")] += 1
        total = {name: sum(e["count"] for e in L[name]["states"].values()) for name in L}
        e, f, r, a = kinds["emergency"], kinds["fuel"], kinds["repeaters"], kinds["alpr"]
        return dict(
            catalog_updated=cat["updated"][:10], states=len(L["water"]["states"]),
            water=total["water"], fuel=total["fuel"], plates=total["alpr"], emergency=total["emergency"],
            repeaters=total["repeaters"],
            fire_stations=e["fire"], hospitals=e["hospital"], police=e["police"], ambulance=e["ems"],
            pharmacies=e["pharmacy"], urgent_care=e["urgent"],
            gas_stations=f["gas"], ev_chargers=f["ev"], e85=f["e85"], propane=f["propane"], truck_stops=f["truck"],
            airports_fuel=f["aviation"], marine_fuel=f["marine"],
            repeaters_analog=r["fm"], repeaters_digital=r["digital"],
            flock=a["flock"], plate_makers=len([k for k in a if k not in ("unknown", "other", None)]))
    raise SystemExit("The content catalog kept changing while it was read; try again in a few minutes.")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    stats = json.load(open(OUT)) if os.path.exists(OUT) else {}
    lib = stats.pop("ballistics", None)
    old = dict(stats)
    stats.update(catalog())
    stats.pop("catalog_read", None)
    updated = stats.pop("catalog_updated")  # printed, not stored: it changes on every rebuild even when counts don't
    for k in sorted(stats):
        if isinstance(stats[k], int) and old.get(k) not in (None, stats[k]):
            print(f"  {k}: {old[k]:,} -> {stats[k]:,}")
    print(f"content server catalog of {updated}: {stats['water']:,} water, {stats['fuel']:,} fuel, "
          f"{stats['plates']:,} plate readers, {stats['emergency']:,} emergency, {stats['repeaters']:,} repeaters")
    if "--catalog-only" not in sys.argv:
        lib = ballistics(args[0] if args else find_app())
    stats["ballistics"] = lib
    with open(OUT, "w") as f:
        json.dump(stats, f, indent=1)
        f.write("\n")


def ballistics(root):
    per = library(root)
    nb, na = sum(v[0] for v in per.values()), sum(v[1] for v in per.values())
    lib = dict(bullets=nb, factory_loads=na, total=nb + na, makers=len(per),
               maker_names=sorted(per, key=lambda m: -sum(per[m])),
               per_maker={m: dict(bullets=v[0], factory_loads=v[1]) for m, v in sorted(per.items())},
               source=os.path.relpath(root, WORK))
    print(f"{lib['source']}: {nb:,} bullets + {na:,} factory loads from {len(per)} makers -> {os.path.relpath(OUT, WORK)}")
    for m, v in sorted(per.items()):
        print(f"  {m:13} {v[0]:5} bullets {v[1]:5} loads")
    return lib


if __name__ == "__main__":
    main()
