# BUILD.md: technical build guide for "Lauter Wasser"

Repo, URL and folder name: `lauter-wasser`. Display name: **Lauter Wasser**. Tagline: *Trocken zur Haltestelle, auch bei Starkregen.*

Build guide for a coding agent, such as a new Claude session, working with the team on the day.
The team plan, with screens, tasks and pitch, is in `plan.html`. This file covers how to build it.

**Context.** 42 Kaiserslautern hackathon "Mobilität", Sat 28.11.2026, Wildcard track. The team has four people.

**Rules that affect the code:**
- All code must be written during the event.
- AI use must be declared.
- Every data source must be credited.
- The app must never present itself as a warning service. It shows model data plus the official DWD warning.

---

## 0. Product in one paragraph

A static web page for Kaiserslautern with four parts:
- **Screens:** "Meine Haltestelle" (`?stop=ID`), a line list for the bus operator (`?view=lines`), a city map (`?view=map`), and a printable QR sticker per stop.
- **What it shows:** which bus stops lie in modelled flood water in three heavy-rain scenarios, and the nearest dry stop for each.
- **Live part:** the official DWD warning for Kaiserslautern is shown in a banner and picks the matching scenario.
- **How the data is built:** the heavy work runs once in Python and writes JSON files. The page only reads those files and calls two live services: the flood map layer and the DWD warnings.

## 1. Verified facts (checked 28.11.2026, do not re-research)

| Thing | Fact |
|---|---|
| GTFS | `data/jadwal/vrn-rnn-gtfs-20261119.zip`, valid 19.11.–31.12.2026. Files: stops.txt 1.6 MB, routes.txt, trips.txt 8 MB, stop_times.txt 160 MB, calendar.txt, calendar_dates.txt. **Never extract shapes.txt (739 MB).** Read files straight from the zip with `zipfile` and `io.TextIOWrapper`. |
| GTFS columns | stops: `stop_id,stop_code,stop_name,stop_lat,stop_lon,location_type,parent_station`. routes: `route_id,agency_id,route_short_name,route_long_name,route_type,...`. trips: `route_id,service_id,trip_id,...`. stop_times: `trip_id,arrival_time,departure_time,stop_id,stop_sequence,...`. calendar: `service_id,monday..sunday,start_date,end_date`. |
| City stops | `stop_id` starting with `de:07312:` = Kaiserslautern city (AGS 07312). This gives 554 rows, which are platforms, and **307 stops** when grouped by the first three parts (`de:07312:NNNN`). The districts (Hohenecken, Einsiedlerhof, ...) are included. **No OSM boundary needed.** Names are inconsistent ("Kaiserslautern, X", "Kaiserslaut., X", "Kaisersl., X"): strip everything up to the first comma for display. |
| Flood WMS | `https://geodienste-wasser.rlp-umwelt.de/maps/visdom/wms`. CORS is `*`. Layers: `Visdom_SRI07_1h_WaterDepth` (label "außergewöhnlich · 1 h"), `Visdom_SRI10_1h_WaterDepth` ("extrem · 1 h"), `Visdom_SRI10_4h_WaterDepth` ("extrem · 4 h"). Licence CC BY 4.0, LfU RLP. |
| WMS scale limit | Images and feature info **only work at scale 1:10,000 or closer**. A 300 px request for 870 m came back blank. Leaflet: the layer is visible at about zoom ≥ 16. |
| Depth at a point | `GetFeatureInfo` returns plain text with a line `GRAY_INDEX = 27.0`. **The value is water depth in cm. `-9999.0` means no water (under 5 cm) → treat as 0.** Verified against all legend colours. |
| Working GetFeatureInfo | `?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetFeatureInfo&SRS=EPSG:4326&BBOX={lon-0.0007},{lat-0.00045},{lon+0.0007},{lat+0.00045}&WIDTH=101&HEIGHT=101&X=50&Y=50&LAYERS={L}&QUERY_LAYERS={L}&STYLES=&INFO_FORMAT=text/plain`. BBOX order in 1.1.1 is minLon,minLat,maxLon,maxLat. A box of about 100 m and 101 px is fine. Tested: returned 27.0. |
| Legend classes (cm) | <5, 5–10, 10–30, 30–50, 50–100, 100–200, 200–400, ≥400. Colours: (189,215,238), (47,117,181), (0,0,255), (255,0,255), (234,125,185), (204,0,153), (128,0,128). Legend image: WMS `GetLegendGraphic`. |
| DWD warnings | `https://maps.dwd.de/geoserver/dwd/ows?service=WFS&version=2.0.0&request=GetFeature&typeName=dwd:Warnungen_Gemeinden&outputFormat=application/json&CQL_FILTER=WARNCELLID%20IN%20(707312001,707312002)`. CORS is `*`. GeoJSON properties include `EVENT, SEVERITY (Minor/Moderate/Severe/Extreme), EC_GROUP, EC_II, ONSET, EXPIRES, HEADLINE, DESCRIPTION, INSTRUCTION`. No features means no warning. Credit: "Quelle: Deutscher Wetterdienst". On 28.11 at 11:34 it returned a FROST warning for both cells. |
| Overpass | `https://overpass-api.de/api/interpreter`, POST `data=`. **A User-Agent header is required**, otherwise you get 406. Area: `area["de:amtlicher_gemeindeschluessel"="07312000"]->.a;` works. Tunnels, schools, hospitals, kindergartens, fire stations and underground parking come to about 175 objects. |
| Sources | Listed in README.md (Data section). Keep it up to date. |

## 2. Repo layout and file ownership

The scaffold already exists. **One owner per file**, so two people never edit the same file.

```
web/config.json          shared (A + B): thresholds, scenarios, WMS/DWD URLs. Tell both before changing.
scripts/                 A · Data
  common.py              load_config, open_gtfs, depth() + cache, haversine, classify
  prepare.py             → web/data/stops.json, web/data/summary.json
  layers.py              optional extra layers → web/data/layers/*.json
  cache/                 gitignored
web/                     B · Map
  index.html  style.css
  js/data.js             load config, texts, data; pick view from ?stop= / ?view=
  js/dwd.js              DWD banner + scenario rule
  js/view-map.js         city map
  js/view-stop.js        Meine Haltestelle
  js/view-lines.js       list per line
  texts.de.json          D · all German UI texts (non-coders edit this, keep the keys)
  sticker.html           C · QR sticker
  data/                  generated by scripts (data: commits only) + stops.sample.json
docs/                    C & D
  hotspots.csv  checks.md  method.md   C · Story
  pitch.md  submission.md              D · Pitch
```

- Python reads thresholds, scenarios and URLs from `web/config.json`, so they are never hard-coded twice.
- B starts with `web/data/stops.sample.json` (3 fake stops) until A delivers the real file.
- If two people work on the web side, split by view file (`view-map.js` vs `view-stop.js` / `view-lines.js`).

- **Python:** standard library only (`zipfile, csv, io, json, urllib.request, math, time`). No pip installs needed.
- **Front end:** plain JS, Leaflet 1.9 from unpkg, and one QR library from a CDN (e.g. `qrcodejs`). No build step.
- **View locally:** `python3 -m http.server 8000 -d web`, then open http://localhost:8000. `fetch()` of the JSON files fails on `file://`.

## 3. Data contracts (agree first, both sides code against these)

`web/data/stops.json`: array, one entry per stop group:
```json
{
  "id": "de:07312:6214",
  "name": "Kennedyplatz",
  "lat": 49.4431, "lon": 7.7712,
  "depth": [12, 35, 61],
  "lines": ["101", "105"],
  "deph": [8, 8, 8],
  "dry": [ {"id": "de:07312:6215", "name": "Nachtschicht", "m": 350}, null, null ]
}
```
- `depth`: cm per scenario [SRI07_1h, SRI10_1h, SRI10_4h], 0 if no water. It is the **maximum** over all platforms of the group and the sample points.
- `deph`: average departures per hour on a normal weekday, the same for all three scenarios.
- `dry[s]`: the nearest stop with `depth[s] < 10` within 800 m for scenario s, or `null`. Only filled when `depth[s] >= 30`.

`web/data/summary.json`:
```json
{
  "generated": "2026-11-28T15:00",
  "threshold_wet": 30, "threshold_edge": 10,
  "scenarios": [
    {"key": "SRI07_1h", "label": "außergewöhnlich · 1 h", "wet": 0, "edge": 0, "total": 307,
     "deph_wet": 0, "top_lines": [["105", 6], ["101", 4]]}
  ]
}
```

`web/data/layers/<name>.json` (optional): `[{"name": "...", "type": "tunnel|parking|hospital|school|kindergarten|fire_station", "lat": 0, "lon": 0, "depth": [0, 0, 0]}]`

Classification, used everywhere: `depth >= 30` → "wet" (red), `10 <= depth < 30` → "edge" (yellow), else "dry" (green). The 30 cm threshold is **our assumption**. Show it in the UI.

## 4. Step by step

Each step ends with a check. Do not move on until the check passes.
Step IDs match the task IDs in `plan.html`.

### Data side (Python)

**S0 Scaffold.** Already done: folders, skeleton files with owners, `web/config.json`, `web/texts.de.json`, `web/data/stops.sample.json`, `.gitignore`.
Each person, once:
- Clone the repo.
- Run `git config user.email "<your GitHub noreply email>"`, because the repo is public.
- Data person only: download the GTFS zip (link in README) to `data/jadwal/vrn-rnn-gtfs-20261119.zip`.
- Still open: `LICENSE` (MIT suggested; ask the team).
- ✔ `git check-ignore data/jadwal/vrn-rnn-gtfs-20261119.zip` prints the path.

**D2 City stops.**
1. Read `stops.txt` from the zip and keep rows where `stop_id` starts with `de:07312:` and `location_type` is not `1`.
2. Group them by `":".join(stop_id.split(":")[:3])`.
3. For each group, the coordinates are the mean of its platforms.
4. The display name is the most common `stop_name`, with everything up to the first comma removed.
5. Keep the list of platform IDs per group, because stop_times uses platform IDs.
- ✔ Prints about 307 groups and 554 platforms.

**D3 depth().**
1. `depth(lat, lon, layer) -> int` uses the GetFeatureInfo URL from section 1 and parses `GRAY_INDEX = x`. -9999 or a missing value → 0. It returns `round(x)`.
2. Wrap it in a JSON cache keyed by `f"{layer}|{lat:.6f}|{lon:.6f}"` and save every 50 calls.
3. Sleep 0.15 s between real requests. Retry up to 3 times on timeout or HTTP error, then return `None` and log it.
- ✔ Test with (49.44445, 7.7658) and SRI07: it must return about 27. Test a few platforms of "Kennedyplatz" or another central stop.

**D4 Depth for all stops.**
1. For each platform, take 5 sample points: the platform itself and four points about 12 m north, south, east and west (Δlat ≈ 0.000108, Δlon ≈ 0.000166).
2. Platform depth = maximum of the 5 points. Group depth = maximum over its platforms. Do this for each of the 3 layers.
3. Request count: 554 × 5 × 3 ≈ 8,300, which is about 25 minutes. **Start with the centre point only (≈ 1,660 requests, about 5 minutes)** and add the ring points later if there is time. The cache keeps reruns cheap.
- ✔ Every group has 3 integers. Print the 10 deepest groups for SRI10_1h and check them by eye on the WMS layer.

**D5 Lines and departures per stop.**
1. Build `route_id → route_short_name` from routes.txt.
2. Build `trip_id → (route_id, service_id)` from trips.txt.
3. Pick a reference weekday, **Wednesday 2026-12-02**. Active services = calendar rows with `wednesday == 1` and a date range covering it, plus calendar_dates exceptions for 20261202 (type 1 adds, type 2 removes).
4. Stream stop_times.txt. This is 160 MB, so read it line by line and never load it into pandas. For rows whose stop_id is one of our platforms:
   - add the line to the group's `lines` set;
   - if the trip's service is active, count it.
5. `deph` = count / 18 (operating hours, our assumption), rounded to 1 decimal.
- ✔ Central stops have several lines and a `deph` above 0. Outer district stops have fewer.

**D6 Export.** Write `web/data/stops.json` and `web/data/summary.json` as in section 3.
- `top_lines` = lines ranked by the number of wet stops.
- `deph_wet` = sum of `deph` over wet stops.
- ✔ Valid JSON. Totals match the counts printed in D4.

**D7 Nearest dry stop.** For each scenario and each wet group, find the nearest group with `depth < 10` by straight-line distance (haversine), up to 800 m.
- ✔ Spot-check one: the distance looks plausible on the map.

**D8 Impact number.** Already covered by `deph_wet` in summary.json.
- ✔ One number per scenario, ready for the pitch.

### Web side

**M2 Map and flood layer.**
1. Leaflet map centred at (49.4447, 7.7690), zoom 14, with OSM tiles and their attribution.
2. Add `L.tileLayer.wms(WMS_URL, {layers, format: "image/png", transparent: true, opacity: 0.65, minZoom: 15, attribution: "LfU RLP (CC BY 4.0)"})`.
3. Add 3 scenario buttons that swap the layer.
- ✔ Water is visible when zoomed into the centre. The buttons change it.

**M3 DWD banner.** `fetch` the DWD URL. If there are no features, show a green banner "Keine amtliche Warnung für Kaiserslautern". Otherwise show `HEADLINE` and "bis" plus `EXPIRES` in local time.
- **Scenario rule (our assumption, show it):** if `EC_GROUP` contains RAIN or THUNDERSTORM, then Moderate → 0, Severe → 1, Extreme → 2. Otherwise keep the user's choice.
- If the fetch fails: grey banner "DWD nicht erreichbar".
- Add a debug switch `?dwd=test` that injects a fake Severe RAIN warning for the demo.
- ✔ Shows today's real warning, e.g. FROST, which does not change the scenario. `?dwd=test` shows a red banner and selects "extrem · 1 h".

**M4 Stops on the map.** Load stops.json and draw `L.circleMarker` coloured by `classify(depth[s])`, redrawing when the scenario changes.
- The popup shows: name, lines, the three depths as range labels (the legend classes, not raw cm), and the nearest dry stop if any.
- ✔ The dots of 3 checked stops match the water colour under them when zoomed in.

**M5 Meine Haltestelle (`?stop=<group id>`).**
1. Phone-first layout with a search box that filters stops by name (case-insensitive) and switches to `?stop=`.
2. A status card: red, yellow or green plus a sentence.
3. An alternative card with the nearest dry stop, its distance and lines.
4. A mini map showing both stops and a dashed line between them.
5. The footer: "Modelldaten LfU RLP · Warnung: DWD · keine eigene Warnung".
- ✔ Works on a real phone over the local network or a deployed URL.

**M6 DWD picks the scenario.** Apply the M3 rule on page load. The user can still override it.
- ✔ `?dwd=test` switches every view.

**M7 Line list (`?view=lines`).** Pick a scenario, then show a table per line: wet stops, depth class and replacement stop. Add a print button and `@media print` CSS.
- ✔ The print preview fits on a page.

**S5 QR sticker (`web/sticker.html?stop=ID`).**
1. An A6 layout with the QR code pointing to `<deployed-url>/?stop=ID`.
2. Headline "Starkregen? Steht diese Haltestelle im Wasser?", one line of English, and the stop name.
- ✔ A phone camera scan opens the right stop page.

**M9 Finish.**
1. Footer with all credits (OSM, LfU, VRN, DWD) and the AI-use note.
2. Deploy as a static site so the QR code works on phones: GitHub Pages from `/web`, or any static host. Ask the team first, because it makes the page public.
3. Record a 60 s screen video as a backup.
- ✔ The page opens on a phone through the public URL.

### Optional extra layers (only after M5–M7 work)

**D10–D13 `layers.py`.** Use Overpass (with a User-Agent) and the area from section 1. Use `out center tags;` so ways and areas get a point.
- Queries:
  - `way["highway"]["tunnel"="yes"]`
  - `way["railway"]["bridge"="yes"]`: the road passing under it is the underpass point
  - `nwr["amenity"="parking"]["parking"="underground"]`
  - `nwr["amenity"~"^(hospital|school|kindergarten|fire_station)$"]`
  - `nwr["amenity"="nursing_home"]` or `nwr["social_facility"="nursing_home"]`
- Depth = max of 5 sample points per object, the same as D4, with the same cache.
- ✔ Each layer file has entries with 3 depths.

**M10–M11 Layer picker.** A checkbox list in the map view, with one symbol per type and a popup showing name, type and depth classes.
- ✔ Ticking a box shows or hides its layer.

**D14 Streets (centre only, optional).** Sample OSM `highway` ways in the centre bbox every 20 m and colour each segment by its max depth. This is many requests, so limit it to about 2 km².

## 5. Honesty and wording (put in the UI)

- „Modelldaten des LfU RLP für Starkregen-Szenarien, keine Vorhersage und keine Warnung. Amtliche Warnungen: DWD."
- „Schwelle 30 cm ist eine Annahme des Teams."
- „Eine Haltestelle im Wasser heißt nicht, dass der Bus nicht fährt."
- Credits: „© OpenStreetMap-Mitwirkende (ODbL) · LfU RLP (CC BY 4.0) · VRN GTFS (DL-DE BY 2.0) · Quelle: Deutscher Wetterdienst"

## 6. Things to avoid

- Querying the WMS for every stop live in the browser. Precompute.
- Extracting or reading shapes.txt.
- Inventing numbers in the UI or the pitch. Every number must come from stops.json or summary.json.
- Calling the app a warning ("Warn-App"). It is a model-based preparation tool.
- Deploying publicly without the team's OK.
