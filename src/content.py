"""Everything the site says, in one place. build.py turns it into pages.

Every number comes from stats.json (shared with the Instagram reels). Run `python src/update_stats.py` to recount the
bullet library from the app's own data; catalog counts (water, fuel, ...) are edited in stats.json when the content
server catalog is rebuilt. Never type a count into this file.
"""
import json as _json, os as _os

# Launch switch. While False, every call to action on the site is the launch email list; on App Store day set it to
# True and rebuild: the buttons become App Store links and the Smart App Banner and app listing data turn on.
LAUNCHED = True
APP_STORE_ID = "6840101503"
# App Store campaign link: paste the provider token from App Store Connect (Apps → Analytics → Acquisition → Campaigns →
# Generate a campaign link, the number after pt=). Set, every App Store button carries ct=website so App Analytics
# shows the downloads that came from this site.
APP_STORE_PT = "129644079"
APP_STORE_CAMPAIGN = "Website"
APP_STORE_PLAIN = f"https://apps.apple.com/app/id{APP_STORE_ID}"
APP_STORE = APP_STORE_PLAIN + (f"?pt={APP_STORE_PT}&amp;ct={APP_STORE_CAMPAIGN}&amp;mt=8" if APP_STORE_PT else "")  # HTML-escaped
# GoatCounter (cookieless page and click counts): the account code, the part before .goatcounter.com. Empty turns it off.
GOATCOUNTER = "impactak"
CONTACT = "support@getimpactak.com"
INSTAGRAM = "https://www.instagram.com/getimpactak/"
INSTAGRAM_HANDLE = "@getimpactak"
# Every profile, in the order shown in the footer. Set live=True once the account exists (and fix the URL if the
# handle had to differ); only live ones are linked from the site, the emails and the Organization data.
SOCIAL = [
    dict(name="Instagram", url=INSTAGRAM, live=True),
    dict(name="YouTube", url="https://www.youtube.com/@getimpactak", live=True),
    dict(name="TikTok", url="https://www.tiktok.com/@getimpactak", live=False),
    dict(name="Facebook", url="https://www.facebook.com/getimpactak", live=True),
    dict(name="X", url="https://x.com/getimpactak", live=True),
    dict(name="Threads", url="https://www.threads.net/@getimpactak", live=True),
    dict(name="Bluesky", url="https://bsky.app/profile/getimpactak.com", live=True),
    dict(name="LinkedIn", url="https://www.linkedin.com/company/getimpactak", live=False),
    dict(name="Reddit", url="https://www.reddit.com/user/getimpactak", live=True),
    dict(name="Discord", url="", live=False),   # paste the permanent invite link
]
SOCIAL_LIVE = [x for x in SOCIAL if x["live"] and x["url"]]
# Where the launch list form posts {"email": ..., "source": ...} as JSON. Left empty, the form opens a ready-to-send
# email to CONTACT instead, so sign-ups still arrive before a list service is connected.
WAITLIST_ENDPOINT = ""
# Kit (the mailing service): paste the number of the Kit form for the launch list (Kit → Grow → Landing Pages & Forms →
# the form → its URL or embed code shows /forms/<number>). Set, it wins over WAITLIST_ENDPOINT and sign-ups go straight
# into Kit; the source page goes in as the custom field "source" if you create that field in Kit.
KIT_FORM_ID = "10298159"
if KIT_FORM_ID:
    WAITLIST_ENDPOINT = f"https://app.kit.com/forms/{KIT_FORM_ID}/subscriptions"

_RAW = _json.load(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "stats.json")))
LIB = _RAW["ballistics"]
STATS = {k: f"{v:,}" for k, v in _RAW.items() if isinstance(v, int)}
STATS.update(states="50 + DC", bullets=f"{LIB['bullets']:,}", loads=f"{LIB['factory_loads']:,}",
             library=f"{LIB['total']:,}", makers=str(LIB["makers"]))


def _list(names):
    return ", ".join(names[:-1]) + " and " + names[-1]


MAKERS = _list(LIB["maker_names"])

GROUPS = [
    ("team", "Talk to Your Team"),
    ("map", "Maps and Directions"),
    ("awareness", "What's Around You"),
    ("layers", "Places to Find"),
    ("tools", "Specialist Tools"),
]

# Who it's for, on the home page: (who, what they use it for, feature slug)
AUDIENCE = [
    ("Hunting", "Offline maps, your party on one channel, and the hold for the shot.", "ballistics"),
    ("Search and rescue", "Positions, check-ins and push-to-talk where there's no signal.", "team"),
    ("Overlanding", "Turn-by-turn with no bars, plus fuel and water on the way.", "navigation"),
    ("Ham radio", "Repeaters with programming steps, and mesh radios on the map.", "repeaters"),
    ("Preparedness", "Hospitals, water and fuel downloaded before you need them.", "emergency"),
]

# "How it works" on the home page: (step, text)
HOW = [
    ("Download your area", "While you still have signal, save the maps, roads and places for where you're going."),
    ("Bring your team", "Everyone joins one encrypted team channel and shows up on the map."),
    ("Go past the last bar", "Chat, talk and navigate over your relay, a mesh radio or a direct link, with or without cell service."),
]

# Home page questions: (question, answer). Answers may hold simple HTML links written with {root}.
FAQ = [
    ("Where can I get ImpacTAK?", "It's out now on the App Store for iPhone, iPad and Mac. It's free to download, with optional in-app purchases."),
    ("Does it really work without cell service?", "Yes. Maps, directions and the place layers are downloaded ahead of time, and your team stays connected over a mesh radio, your own relay or a direct link between phones."),
    ("Do I need a radio or other gear?", "No. Everything works on an iPhone by itself with a connection. A Meshtastic or MeshCore radio, an APRS radio such as the BTECH UV-PRO, UV-50PRO or Vero VR-N76, or a Reticulum gateway adds off-grid messaging, free."),
    ("Which radios work with ImpacTAK?",
     "Connecting a radio is always free."
     "<ul>"
     "<li><b>Mesh radios:</b> any Meshtastic or MeshCore radio with Bluetooth, such as RAK WisMesh, Heltec, LilyGO and "
     "SenseCAP T1000-E. Meshtastic radios on your network connect over Wi-Fi too.</li>"
     "<li><b>APRS over Bluetooth:</b> BTECH UV-PRO and UV-50PRO, Vero VR-N76 and VR-N7500, Radioddity GA-5WB, and any "
     "radio connected to a Mobilinkd TNC3 or TNC4.</li>"
     "<li><b>APRS over your network:</b> Direwolf or any other KISS TNC that serves TCP.</li>"
     "<li><b>Reticulum:</b> LXMF messaging through a Reticulum gateway, which can bridge RNode LoRa radios.</li>"
     "<li><b>Push-to-talk links:</b> Wi-Fi HaLow bridges and 2.4 or 5 GHz mesh nodes, plus Bluetooth PTT buttons "
     "and wired PTT adapters.</li>"
     "<li><b>Repeater programming steps:</b> Baofeng UV-5R and BF-F8HP, BTECH and other Benshi radios, Yaesu FT-60R, "
     "Kenwood TH-D74, TH-D75 and TM-V71A, AnyTone AT-D878UV and AT-D578UV, Alinco DJ-MD5, GMRS radios from Midland, "
     "Wouxun, Rocky Talkie and Cobra, and anything CHIRP supports.</li>"
     "</ul>"),
    ("What does it cost?", 'The app, maps, team chat, push-to-talk and radio connections are free. Field layers and tools are one-time purchases, or all of them with Pro. <a href="{root}pricing/">See pricing</a>.'),
    ("Does SOS call 911?", "No. ImpacTAK alerts and SOS go only to your own team. Call your local emergency number in an emergency."),
    ("Do I need an account?", "No. There's no account, no ads and no tracking. Your team's messages are encrypted end to end."),
    ("What happens to my email?", "We use it only to tell you when ImpacTAK launches and about major updates. We never share it, and every email has a one-click unsubscribe."),
]

FREE = "Included free"

# Each feature becomes /features/<slug>/.
#   price      FREE, or the in-app purchase name (each is $4.99 once, or part of Pro and Lifetime)
#   stats      big numbers at the top: (value, label)
#   gets       "What you get": (lead, text)
#   steps      the walkthrough: (title, text, screenshot)
#   free/paid  what works before and after the purchase
#   sources    where the data comes from
#   notes      field notes: the honest limits
FEATURES = [
    dict(
        slug="team", group="team", name="Encrypted Team Chat and Push-to-Talk", short="Team Chat and PTT",
        price=FREE, shot="team-chat", tile_focus="center 86%", alt="Encrypted team chat under the map, with the team on it",
        tagline="Your team on one channel, end-to-end encrypted, over whatever link you have.",
        stats=[("E2EE", "messages, voice and positions"), ("4", "ways to key up: screen, Lock Screen, Action Button, PTT button"), ("0", "accounts to make")],
        intro="Radios are loud, group texts leak, and most team apps need everyone on the same carrier with good signal. "
              "ImpacTAK puts chat, push-to-talk and positions on one encrypted team channel that rides your own relay, a "
              "mesh radio or a direct link between phones, and keeps queuing when nothing is reachable.",
        gets=[
            ("Push-to-talk", "Hold to talk and release to send. Key up from the Lock Screen and Dynamic Island, the Action Button, Control Center or a Bluetooth PTT button."),
            ("Encrypted chat", "Text, photos and voice clips, end-to-end encrypted, with read receipts. Messages queue offline and send when a connection comes back."),
            ("Positions and trails", "Everyone on the map with fading trails, geofence alerts and a warning when someone stops reporting."),
            ("Check-ins and SOS", "Timed check-ins that tell the team when one is missed, and an SOS from your iPhone or Apple Watch."),
            ("After-action replay", "Play back where everyone went on a timeline, and export it as GPX."),
            ("Your own relay", "Run the team relay yourself, connect to a TAK server, or go phone to phone with no server at all."),
        ],
        steps=[
            ('Talk', "Hold Talk or your PTT button. Teammates hear it live and see who's speaking.", 'clip:team'),
            ('Message', 'Text, photos and voice clips, end-to-end encrypted, with read receipts.', 'team-chat'),
        ],
        free=["Everything on this page"], paid=[],
        sources=["Your team's own relay, a TAK server you choose, a mesh radio, or a direct IP link"],
        notes=["Team alerts and SOS go only to your team. They do not call emergency services.",
               "Push-to-talk needs some link between phones: internet, a relay on your network, or a direct connection."],
        requires=["iPhone with iOS 18 or later", "Apple Watch optional for SOS"],
    ),
    dict(
        slug="mesh", group="team", name="Mesh Radios", short="Mesh Radios",
        price=FREE, shot="mesh", tile_focus="center 30%", alt="Mesh radio traffic drawn between nodes across Colorado",
        tagline="Meshtastic, MeshCore, APRS radios and Reticulum on your map, free, with no cell service at all.",
        stats=[("Free", "Meshtastic, MeshCore, APRS and Reticulum connections"), ("4", "protocols: TAK, APRS, LXMF, mesh"), ("Live", "packet traffic on the map")],
        intro="LoRa mesh radios carry your team's positions and messages for miles with no towers, but their own apps "
              "show a list, not a picture. ImpacTAK pairs the radio over Bluetooth and draws the mesh on your map: who "
              "is heard, how well, and where the traffic flows.",
        gets=[
            ("Pair over Bluetooth", "Meshtastic and MeshCore radios connect from Settings, with TAK, APRS and LXMF traffic on the same map."),
            ("APRS radios", "Positions and messages over Bluetooth KISS from the BTECH UV-PRO and UV-50PRO, Vero VR-N76 and VR-N7500, Radioddity GA-5WB, or any radio on a Mobilinkd TNC, or a KISS TNC such as Direwolf over TCP. On BTECH radios you also get channel, power and signal from your phone."),
            ("Live traffic", "Packets drawn between nodes as they're heard, with clustering, a time window and filters."),
            ("Mesh health", "Signal, battery and last heard for every node, and an alert when a repeater goes quiet."),
            ("Coverage planning", "Suggests where a new node would reach the most ground, from terrain."),
        ],
        steps=[
            ('Pick a mesh', "Your own radio, or a regional feed such as Colorado's.", 'connections'),
            ('Watch it live', "Packets drawn between nodes as they're heard, with the feed underneath.", 'clip:mesh'),
        ],
        free=["Everything on this page, including Meshtastic, MeshCore, APRS and Reticulum connections"], paid=[],
        sources=["Your own radio, and public regional feeds such as CoreScope where available"],
        notes=["Mesh range depends on terrain, antennas and node placement.",
               "Public regional feeds show other people's traffic; your team's own channel stays encrypted."],
        requires=["A Meshtastic or MeshCore radio, a Bluetooth KISS radio (BTECH UV-PRO or UV-50PRO, Vero VR-N76 or VR-N7500, Radioddity GA-5WB), a Mobilinkd or other KISS TNC, or a Reticulum gateway"],
    ),
    dict(
        slug="maps", group="map", name="Offline Maps", short="Offline Maps",
        price=FREE, shot="map-tools", tile_focus="center 30%", alt="Map tools sheet over a satellite map",
        tagline="Satellite, topo and street maps that keep working when the bars run out.",
        stats=[("250 km", "free offline area size"), ("MGRS", "grid, coordinates and bearings"), ("Night + glove", "modes for the field")],
        intro="Most map apps go blank right when you need them. ImpacTAK saves the areas you'll work in ahead of time and "
              "puts the tools for planning and talking about ground, like grids, routes, phase lines and measurements, "
              "one tap away.",
        gets=[
            ("Offline map areas", "Save satellite, topo and street maps for any area up to 250 km across, free."),
            ("MGRS and coordinates", "Grid, compass, center coordinates and distance and bearing from you."),
            ("Plan on the map", "Points, routes, phase lines, areas and measurements, shared with your team in one tap."),
            ("Line of sight", "Coverage and line of sight from terrain, for radios, glassing and placement."),
            ("Night and glove modes", "A red night mode that protects your eyes, and larger controls for gloves."),
            ("Map tools you arrange", "Every layer and tool in one sheet you can reorder, with the ones you use most first."),
        ],
        steps=[
            ('Open Map tools', 'Every layer and tool in one sheet. Tap to turn on, hold for settings.', 'map-tools'),
            ('Drop points and draw a route', 'Pan to place each point. Every leg and the total distance show as you go.', 'clip:maps'),
            ('Draw a phase line', 'Set the two ends and it labels itself PL 1, PL 2 and on, with its length.', 'clip:maps-phase'),
            ('Mark a no-go area', 'Place the corners and it fills in red with its acreage, so nobody wanders in.', 'clip:maps-nogo'),
            ('Go dark', 'Night mode turns the whole app red for low light.', 'night'),
        ],
        free=["Offline maps of any area up to 250 km", "Every planning tool on this page"],
        paid=["Whole-state and whole-country mission maps come with Offline Navigation"],
        sources=["Apple Maps satellite and street imagery", "USGS terrain"],
        notes=["Save areas while you have a good connection; large areas take a while to download."],
        requires=["iPhone with iOS 18 or later"],
    ),
    dict(
        slug="navigation", group="map", name="Offline Navigation", short="Offline Navigation",
        price="Offline Navigation", shot="nav-guidance", tile_focus="center 0%", alt="Turn-by-turn guidance: turn left onto Speer Boulevard in 272 feet",
        tagline="Turn-by-turn directions with no signal, from road maps stored on your phone.",
        stats=[(STATS["states"], "state road packs"), ("0 bars", "needed to route and reroute"), ("Drive + walk", "routing modes")],
        intro="Phone navigation stops at the edge of coverage, which is usually where the trip gets interesting. "
              "ImpacTAK downloads a state's roads once, then routes, reroutes and times your trip entirely on the phone.",
        gets=[
            ("State road packs", "Download the roads for any state from the ImpacTAK content server, for all 50 states and DC."),
            ("Routing with no signal", "Turn-by-turn directions and rerouting with no connection."),
            ("Multiple stops", "Add stops and drag them to reorder, and swipe between route choices with arrival times."),
            ("Tactical mode", "For travel where the roads don't go."),
            ("Back to route", "Guidance back to the road when you leave it."),
            ("Mission maps", "Whole-state and whole-country map downloads for working offline."),
        ],
        steps=[
            ('Pick a destination', 'Routes appear with times. Swipe between them, then Go.', 'clip:navigation'),
            ('Follow the turns', "Turn-by-turn guidance with what's next, from road packs on your phone.", 'clip:guidance'),
        ],
        free=["Turn-by-turn with a connection (Apple Maps)", "Offline maps of any area up to 250 km"],
        paid=["State road packs", "Offline turn-by-turn and rerouting", "Whole-state and whole-country mission maps"],
        sources=["OpenStreetMap roads (ODbL), packaged by state on the ImpacTAK content server"],
        notes=["Road data comes from OpenStreetMap and can be out of date in places. Watch the road, not the phone.",
               "Download the packs you need before you leave coverage."],
        requires=["Storage for the state packs you choose"],
    ),
    dict(
        slug="weather", group="awareness", name="Weather", short="Weather",
        price="Weather", shot="weather-radar", tile_focus="center 35%", alt="Weather radar over the map",
        tagline="Radar on your map, 24 hours back and 24 hours ahead.",
        stats=[("48 h", "radar loop: 24 back, 24 ahead"), ("7-day", "forecast with rain and wind"), ("NWS", "alerts for your area")],
        intro="Weather decides the day, and switching apps to check it costs you the map. ImpacTAK lays radar right on top "
              "of your ground and lets you scrub back to see where the storm came from and forward to see where it's going.",
        gets=[
            ("Radar loop", "The past 24 hours of NEXRAD radar and the HRRR forecast 24 hours ahead, on your map."),
            ("7-day forecast", "Rain chance, wind and temperature for wherever the map is centered."),
            ("Weather alerts", "National Weather Service alerts for your area."),
        ],
        steps=[
            ('Radar and forecast', 'Turn on Radar and Forecast. Press play to run the loop back and ahead.', 'clip:weather'),
        ],
        free=["Radar right now", "A 2-day forecast"],
        paid=["Radar loop 24 h back and ahead", "7-day forecast", "Weather alerts"],
        sources=["NEXRAD and HRRR imagery from the Iowa Environmental Mesonet", "National Weather Service forecasts and alerts"],
        notes=["Forecast radar is a model, not an observation. Treat it as a guide."],
        requires=["A connection to load radar and forecasts"],
    ),
    dict(
        slug="aircraft", group="awareness", name="Live Aircraft", short="Live Aircraft",
        price="Live Aircraft", shot="aircraft-map", tile_focus="center 35%", alt="Aircraft with callsigns on a satellite map of Denver",
        tagline="Every aircraft broadcasting ADS-B, live on your map.",
        stats=[("Live", "ADS-B positions"), ("2", "sources: your receiver or the regional feed"), ("CoT", "tracks shared to TAK")],
        intro="Helicopters, tankers and survey planes change the picture on the ground. ImpacTAK shows every aircraft "
              "broadcasting ADS-B around you, from your own receiver with no internet, or from the public regional feed.",
        gets=[
            ("Every aircraft in range", "Callsign, type, altitude, speed, climb rate, squawk and distance."),
            ("Your own receiver", "An ImpacTAK node with an ADS-B receiver feeds the map with no internet."),
            ("TAK sharing", "Aircraft go out as Cursor-on-Target tracks."),
        ],
        steps=[
            ('Turn on Aircraft', 'Every aircraft broadcasting ADS-B appears with its callsign.', 'aircraft-map'),
            ('Open one', 'Type, registration, altitude, speed, track and climb rate.', 'clip:aircraft'),
        ],
        free=["The 5 nearest aircraft with callsign and type"],
        paid=["Every aircraft in range", "Full details", "Cursor-on-Target tracks"],
        sources=["adsb.lol open data", "Your own ADS-B receiver on an ImpacTAK node"],
        notes=["Aircraft that don't broadcast ADS-B won't appear."],
        requires=["A connection for the regional feed, or an ImpacTAK node with an ADS-B receiver"],
    ),
    dict(
        slug="drones", group="awareness", name="Drones and Live Video", short="Drones and Live Video",
        price=FREE, shot="drones", tile_focus="center 74%", alt="A Remote ID drone and its pilot on a satellite map",
        tagline="See the drones around you, and put your own drone's video in front of the team.",
        stats=[("Remote ID", "drones and their pilots"), ("Any", "drone brand for live video"), ("0", "servers to set up")],
        intro="Drones are everywhere, and most broadcast who and where they are. ImpacTAK listens for them. When the drone "
              "is yours, its live video goes to every phone on the team, with the camera's view drawn on the ground.",
        gets=[
            ("Remote ID detection", "Drones and where their pilots stand, live on the map, heard over Bluetooth."),
            ("Live video from any drone", "DJI, Autel, Parrot, Skydio, ArduPilot and PX4 stream to an ImpacTAK node, and every phone on the team finds the feed on its own."),
            ("The camera's view on the map", "The footprint of what the camera sees, drawn on the ground from position, heading and gimbal angle."),
            ("Share a feed", "Send a feed to a teammate in one tap."),
        ],
        steps=[
            ('Spot drones', 'Remote ID drones and where their pilots stand, live on the map.', 'clip:drones'),
        ],
        free=["Everything on this page"], paid=[],
        sources=["Remote ID broadcasts heard by your phone", "Video relayed by an ImpacTAK node"],
        notes=["Remote ID is self-reported. It can be missing, wrong or spoofed.",
               "Your phone listens for Remote ID only while the Drones layer is on and ImpacTAK is open."],
        requires=["Live video needs an ImpacTAK node on the team network"],
    ),
    dict(
        slug="cameras", group="awareness", name="Live Cameras", short="Live Cameras",
        price="Live Cameras", shot="cameras-map", tile_focus="center 40%", tile="camera-cones", alt="Live cameras on the map, each with a cone for the way it looks",
        tagline="Road, park and scenic cameras on your map, pointed the right way.",
        stats=[(STATS["cameras"], "camera views"), (STATS["cameras_live"], "live video streams"), (STATS["cameras_still"], "still cameras that refresh")],
        intro="Before you drive a pass or a flooded road, you want to see it. State DOTs, parks and weather networks "
              "publish thousands of cameras on hundreds of websites. ImpacTAK puts them on one map, with which way each one looks.",
        gets=[
            ("Thousands of cameras", "Live video and refreshing stills from state DOTs, parks, USGS river cameras and scenic feeds."),
            ("View cones", "Where a camera's view is known, the map shows which way it points."),
            ("Camera wall", "Watch several at once, and keep favorites."),
            ("Snapshots", "Grab a captioned frame and pin it to the map."),
        ],
        steps=[
            ('Cameras along the road', 'Each camera with a cone for the way it looks.', 'cameras-map'),
            ('Open one', 'The live picture, who runs it, MGRS, and a snapshot to share.', 'clip:cameras'),
        ],
        free=["Map locations", "Three preview cameras", "Your own camera feeds"],
        paid=["The full camera catalog", "Camera wall"],
        sources=["State DOT and 511 systems", "National parks and USGS", "NOAA and other public camera networks"],
        notes=["Cameras play from their owners' servers and can be late, frozen or offline."],
        requires=["A connection to play cameras"],
    ),
    dict(
        slug="emergency", group="layers", name="Emergency Services", short="Emergency Services",
        price="Emergency Services", shot="emergency-map", tile_focus="center 44%", alt="Fire, police, hospitals and urgent care around you on the map",
        tagline="Every hospital, ER, fire, police and EMS station on your map, offline.",
        stats=[(STATS["emergency"], "places"), (STATS["fire_stations"], "fire stations"), (STATS["hospitals"], "hospitals")],
        intro="When something goes wrong far from town, the question is where the nearest real help is, and the phone "
              "usually has no signal to answer it. ImpacTAK downloads every emergency service in your state ahead of time.",
        gets=[
            ("Hospitals with ER status", f"Hospitals marked by whether they run an emergency room, plus {STATS['urgent_care']} urgent care clinics."),
            ("Fire, police and EMS", f"{STATS['fire_stations']} fire stations, {STATS['police']} police stations and {STATS['ambulance']} ambulance stations."),
            ("Pharmacies", f"{STATS['pharmacies']} pharmacies."),
            ("Nearest of each", "Distance and bearing to the nearest of every kind, with Call and Navigate."),
            ("Offline by state", "Downloaded by state, about 0.4 MB each, then works with no signal."),
        ],
        steps=[
            ("Turn on Emergency", "One tap in Map tools. Fire, police, hospitals, urgent care and EMS appear around you.", "clip:emergency"),
            ("Open a place", "Distance and bearing from you, the address, and Navigate or Copy coordinates.", "emergency-card"),
        ],
        free=["The nearest emergency room, always"],
        paid=["Every hospital, urgent care, fire, police, ambulance station and pharmacy", "Every Nearest row", "Place cards with Call and Navigate"],
        sources=["USGS National Structures Dataset", "CMS Hospital General Information", "OpenStreetMap (ODbL)"],
        notes=["Call your local emergency number in an emergency. Listings can be out of date."],
        requires=["About 0.4 MB per state"],
    ),
    dict(
        slug="water", group="layers", name="Water Sources", short="Water Sources",
        price="Water Sources", shot="water-map", tile_focus="center 35%", alt="Springs, lakes and stream gauges on a satellite map",
        tagline="Springs, lakes, wells, live stream gauges and dams on your map, offline.",
        stats=[(STATS["water"], "water sources"), ("Live", "USGS stream flow"), ("50 + DC", "states")],
        intro="Water is the first thing you run out of and the hardest thing to find on a normal map. ImpacTAK maps "
              "every spring, lake, well and gauge in the state, and tells you how to make it safe to drink.",
        gets=[
            ("Springs, lakes and waterfalls", "From USGS place names, downloaded by state."),
            ("Wells and dams", "Wells from USGS and dams from the National Inventory of Dams."),
            ("Live stream gauges", "Flow and height from USGS gauges when you have signal."),
            ("Nearest water", "Distance and bearing to the nearest of each kind."),
            ("Treatment guide", "Boil, bleach and iodine directions, and a boil timer, free."),
        ],
        steps=[
            ("Turn on Water", "One tap in Map tools. Springs, lakes, gauges and dams appear around you.", "clip:water"),
            ("Open one", "Distance, bearing and county, a reminder to treat it, then Navigate.", "water-card"),
            ("Find water", "Nearest water, by kind, with distance and bearing, and how to treat it.", "water-panel"),
        ],
        free=["The water treatment guide and boil timer"],
        paid=["Every source on the map", "Nearest water", "Place cards with live flow"],
        sources=["USGS National Water Information System", "USGS GNIS", "National Inventory of Dams (USACE)"],
        notes=["A mapped source can be dry, private or unsafe. Treat all wild water before drinking."],
        requires=["About 7 MB per state on average"],
    ),
    dict(
        slug="fuel", group="layers", name="Fuel Finder", short="Fuel Finder",
        price="Fuel Finder", shot="fuel-map", tile_focus="center 35%", alt="Gas stations and truck stops on the map",
        tagline="Gas, diesel, truck stops, propane, marine and aviation fuel on your map, offline.",
        stats=[(STATS["fuel"], "fuel stops"), (STATS["gas_stations"], "gas stations"), (STATS["ev_chargers"], "EV chargers")],
        intro="Running dry in a truck, a boat or a plane ends the trip. ImpacTAK maps every kind of fuel, so the "
              "nearest diesel, propane fill or Jet A is a tap away with no signal.",
        gets=[
            ("Gas and diesel", f"{STATS['gas_stations']} gas stations, with diesel marked, and {STATS['truck_stops']} truck stops."),
            ("Propane and marine", f"{STATS['propane']} propane fills and {STATS['marine_fuel']} marine fuel docks."),
            ("Aviation", f"Avgas and Jet A at {STATS['airports_fuel']} public airports, with attended hours."),
            ("Alternative fuels", f"{STATS['ev_chargers']} EV chargers, {STATS['e85']} E85 stations, biodiesel, renewable diesel, CNG, LNG and hydrogen."),
            ("Range calculator", "Vehicle range and generator runtime, free."),
        ],
        steps=[
            ("See every fuel stop", "Gas, diesel, truck stops and more, grouped when you zoom out.", "fuel-map"),
            ("Open one", "Tap a stop for distance, bearing, address and fuel types, then Navigate.", "clip:fuel"),
        ],
        free=["The vehicle range and generator runtime calculator"],
        paid=["Every fuel stop on the map", "Nearest fuel", "Place cards with hours and fuel types"],
        sources=["OpenStreetMap (ODbL)", "U.S. Department of Energy Alternative Fuels Data Center", "FAA NASR"],
        notes=["Hours and fuel types change. Call ahead when it matters."],
        requires=["About 0.9 MB per state on average"],
    ),
    dict(
        slug="repeaters", group="layers", name="Repeater Directory", short="Repeater Directory",
        price="Repeater Directory", shot="repeaters-map", tile_focus="center 35%", alt="Repeaters around Denver, colored by band",
        tagline="Every listed repeater in your state, offline, with steps to program your radio.",
        stats=[(STATS["repeaters"], "repeaters and linked nodes"), (STATS["repeaters_analog"], "analog FM repeaters"), (STATS["repeaters_digital"], "digital repeaters")],
        intro="Finding a repeater is half the job; getting it into a Baofeng in the dark is the other half. ImpacTAK "
              "maps them all by state and walks you through programming your radio with that repeater's own numbers.",
        gets=[
            ("Every listed repeater", f"About {round(_RAW['repeaters'], -3):,} U.S. repeaters and linked nodes from HearHam, colored by band and grouped when you zoom out."),
            ("Programming steps", "Keypad steps for Baofeng, Quansheng, BTECH, Yaesu, Kenwood, AnyTone, TYT and GMRS radios, filled in for that repeater."),
            ("CHIRP files", "Load nearby repeaters from a computer."),
            ("Linked networks", "IRLP, AllStar, EchoLink and DMR details."),
            ("Line of sight", "Coverage from terrain, with FCC tower heights."),
        ],
        steps=[
            ('Find one', 'Every repeater on the map, colored by band.', 'repeaters-map'),
            ('Program it', 'Open a repeater, pick your radio, follow the keypad steps.', 'clip:repeaters'),
        ],
        free=["OpenStreetMap repeaters", "Imported lists", "Line of sight and coverage", "FCC towers and your notes"],
        paid=["HearHam state downloads", "Programming steps for popular radios", "CHIRP export", "Linked-network details"],
        sources=["HearHam.com and its contributors", "FCC tower data", "OpenStreetMap"],
        notes=["Check the repeater's current frequency, offset and tone before you transmit, and transmit only where your license allows."],
        requires=["About 0.1 MB per state"],
    ),
    dict(
        slug="plate-readers", group="layers", name="Plate Reader Map", short="Plate Reader Map",
        price="Plate Reader Map", shot="plates-map", tile_focus="center 30%", alt="Mapped license plate readers around Houston",
        tagline="Mapped license plate reader cameras on your map, which way they face, and alerts as you drive.",
        stats=[(STATS["plates"], "mapped plate readers"), (STATS["flock"], "Flock Safety cameras"), (STATS["plate_makers"], "makers identified")],
        intro="Automated license plate readers log every car that passes. Volunteers have mapped where they are. "
              "ImpacTAK puts that map on your phone, shows which way each camera faces, and can warn you as you approach one.",
        gets=[
            ("Every mapped camera", f"{STATS['plates']} fixed plate readers from OpenStreetMap, colored by maker: Flock Safety, Motorola, Genetec, Axis, Leonardo, Rekor and more."),
            ("View cones", "Which way each camera faces, where it's mapped."),
            ("Drive alerts", "A notification and an optional spoken warning as you approach one, even with the screen locked."),
            ("Drive stats", "Cameras passed and alerts, kept on your phone."),
        ],
        steps=[
            ('See them', 'Every mapped plate reader, with its view cone.', 'plates-map'),
            ('Open one', 'Who makes it, which way it faces, what it watches, and when it was mapped.', 'clip:plates'),
            ('Set alerts', 'Choose how far ahead to warn you and whether to speak it.', 'plate-alerts'),
        ],
        free=["The nearest mapped plate reader"],
        paid=["Every mapped plate reader", "View cones", "Drive alerts with spoken warning", "Drive stats"],
        sources=["OpenStreetMap (ODbL), mapped largely by DeFlock volunteers"],
        notes=["The map shows only cameras volunteers have found and mapped. Many aren't.",
               "Your location stays on your phone."],
        requires=["About 0.5 MB per state"],
    ),
    dict(
        slug="ballistics", group="tools", name="Ballistics", short="Ballistics",
        price="Ballistics Pro", shot="dope", tile_focus="center 74%", tile="ballistics-targets", alt="A dope table with elevation and wind holds out to 600 yards",
        tagline="A G1/G7 solver that puts the hold on the target you dropped on the map.",
        stats=[(STATS["bullets"], "bullets from published libraries"), (STATS["loads"], "factory loads with muzzle velocity"), (STATS["makers"], "makers, G1 + G7 drag models")],
        intro="A ballistic app that doesn't know where the target is makes you range, read angle and guess wind by hand. "
              "ImpacTAK takes the target from the map, the terrain angle from elevation data and the wind from your "
              "weather meter, then gives you the hold.",
        gets=[
            ("Published bullet libraries", f"{STATS['bullets']} bullets and {STATS['loads']} factory loads from {MAKERS}, with their G1 and G7 coefficients."),
            ("Targets from the map", "Range, terrain angle, elevation and wind holds for every target you place."),
            ("Live weather", "Wind, temperature, pressure and humidity from a Bluetooth weather meter such as Calypso."),
            ("Dope tables", "Full tables to your chosen range, target cards and sharing with your team."),
            ("Range rings", "Rings around you on the map."),
        ],
        steps=[
            ('Drop targets', 'Each target gets range, elevation hold and wind, right on the map.', 'clip:ballistics'),
            ('Read the dope', 'A full table for your load, out to the range you choose.', 'dope'),
        ],
        free=["Full solutions out to 500 m"],
        paid=["Solutions at every range", "Full dope tables", "Course of fire with live wind and angle"],
        sources=[f"Bullet and ammunition data published by {MAKERS}"],
        notes=["Confirm every solution on paper at known distances before relying on it."],
        requires=["Optional: a Bluetooth weather meter such as Calypso"],
    ),
    dict(
        slug="team-vitals", group="tools", name="Team Vitals", short="Team Vitals",
        price="Team Vitals", shot="vitals", tile_focus="center 20%", alt="Team vitals: live heart rate, SpO2, HRV and resting heart rate for two teammates",
        tagline="See your whole team's heart rate and readings, and know when someone needs you.",
        stats=[("Live", "heart rate on the roster"), ("3", "sources: Apple Watch, Garmin, Bluetooth straps"), ("Timed", "sharing that ends on its own")],
        intro="Heat, altitude and exhaustion don't announce themselves. ImpacTAK shares each person's readings with the "
              "team for a set time, so someone notices before it turns into an emergency.",
        gets=[
            ("Teammates' vitals", "Live heart rate, trend and readings for everyone on the roster."),
            ("Alerts", "When a teammate goes critical or their signal goes stale."),
            ("Watches and straps", "Apple Watch, Garmin watches through the ImpacTAK Vitals app, and Bluetooth chest straps."),
            ("SOS", "From your phone or watch, to your team."),
        ],
        steps=[
            ("Watch the roster", "Each teammate's heart rate, trend, SpO2, HRV and resting rate, colored by how they're doing.", "clip:vitals"),
            ("Connect your watch", "Pick your Garmin or pair a strap; readings start flowing.", "garmin"),
        ],
        free=["Your own readings", "Sharing them with your team", "SOS"],
        paid=["Teammates' vitals on the roster", "Critical and stale alerts", "Bluetooth strap and Garmin broadcast heart rate"],
        sources=["Apple Health", "Garmin Connect IQ app ImpacTAK Vitals", "Bluetooth heart rate straps"],
        notes=["Not a medical device. Readings can be wrong or late."],
        requires=["Apple Watch, a Garmin watch or a Bluetooth heart rate strap"],
    ),
    dict(
        slug="direction-finding", group="tools", name="Direction Finding", short="Direction Finding",
        price="Direction Finding", shot="df-map", tile_focus="center 35%", alt="Bearing lines and an estimated transmitter on the map",
        tagline="Find a transmitter with your SDR node and the phone's compass.",
        stats=[("Bearings", "crossed into a fix"), ("SDR", "RTL-SDR or HackRF on a node"), ("Practice", "mode with a simulated signal")],
        intro="Finding a stuck mic, a lost beacon or an interfering transmitter means walking bearings and doing the "
              "math in your head. ImpacTAK takes sweeps from an SDR on your node, crosses your bearings and draws the estimate.",
        gets=[
            ("Live sweeps", "Signal strength from an RTL-SDR or HackRF on your ImpacTAK node."),
            ("Bearings to a fix", "Take bearings from several spots; they're crossed into an estimate."),
            ("On the map", "Bearings and the estimate drawn where you can walk to them."),
        ],
        steps=[
            ("Listen and turn", "Pick your node and a frequency, then turn slowly. The sweep shows where it's strongest.",
             "clip:direction-finding"),
            ("Cross your bearings", "Save a bearing, move a few hundred metres and take another. The estimate gets a grid reference.",
             "df-estimate"),
            ("Walk to it", "Bearing lines and the estimated transmitter on the map.", "df-map"),
        ],
        free=["Practice mode with a simulated signal"],
        paid=["Live signal sweeps from your SDR node", "Bearing crossing", "Bearings and estimate on the map"],
        sources=["Your own SDR on an ImpacTAK node"],
        notes=["Reflections off terrain and buildings throw bearings off. Take more of them from spread-out spots."],
        requires=["An ImpacTAK node with an RTL-SDR or HackRF"],
    ),
]

PLANS = [
    ("Single feature", "$4.99", "one time", "Any one paid feature, yours for good."),
    ("Pro monthly", "$3.99", "a month", "Every paid feature, billed monthly. New subscribers get 7 days free."),
    ("Pro yearly", "$39.99", "a year", "Every paid feature, billed yearly. Best value. New subscribers get 7 days free."),
    ("Lifetime", "$74.99", "once", "Every paid feature, one payment, map packs included."),
]
