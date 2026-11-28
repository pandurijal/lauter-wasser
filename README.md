# Lauter Wasser

*Trocken zur Haltestelle, auch bei Starkregen.*

When the German Weather Service (DWD) warns of heavy rain, Lauter Wasser shows which bus stops in Kaiserslautern lie in modelled flood water and points to the nearest dry stop. Built at the 42 Kaiserslautern hackathon "Mobilität" (28 Nov 2026, Wildcard track).

> **Status:** work in progress during the hackathon.
> **Note:** this tool shows model data plus the official DWD warning. It is not a warning service of its own.

## Team plan

**[`plan.html`](plan.html)** is the team plan. Download it and open it in a browser. It contains:

- **The idea:** one sentence, three user groups, and the facts behind it with sources.
- **The app:** sketches of the four screens.
  - Meine Haltestelle (phone)
  - QR sticker for a stop
  - List per bus line for the operator
  - City map with optional extra layers
- **How it will be done:**
  - a data-flow diagram;
  - the endpoints and rules;
  - a build-order chart with the critical path.
- **Task board:** small tasks per role (Data, Map, Story, Pitch) in milestones M0–M4. Each task has a "done when" check and dependencies. Ticks are saved in your own browser only.
- **Pitch script:** German, with English notes.
- **Submission checklist.**

All numbers and stop names in the sketches are examples, not results.

## Who uses it

| User | What they get |
|---|---|
| Passengers | Scan the QR code at a stop or search for it: is the stop in water in this scenario, and where is the nearest dry stop? |
| Bus operator | A printable list per line: stops to skip in heavy rain and the replacement stop |
| City | A map of affected stops, to help prioritise the 488 planned flood measures |

## How it works

1. A Python script reads the VRN timetable (GTFS) and keeps the 307 bus stops in Kaiserslautern (stop IDs starting with `de:07312:`).
2. For each stop it asks the LfU flood model for the water depth in three heavy-rain scenarios:
   - außergewöhnlich · 1 h
   - extrem · 1 h
   - extrem · 4 h

   The model answers in cm, via WMS `GetFeatureInfo`. The results are written to `web/data/stops.json`.
3. A static web page (Leaflet + OpenStreetMap) shows:
   - the stops, coloured by depth: ≥ 30 cm red, 10–30 cm yellow, otherwise green;
   - the flood layer;
   - the live DWD warning for Kaiserslautern, which picks the matching scenario.

```
VRN GTFS ─┐
LfU WMS ──┼─► prepare.py (runs once) ─► stops.json ─► web page ─► 4 views
          │                                            ▲   ▲
          └──────────── flood layer (live) ────────────┘   │
DWD warnings (live) ───────────────────────────────────────┘
```

## Data

| Source | Use | Licence |
|---|---|---|
| [LfU Rheinland-Pfalz, Sturzflutgefahrenkarten](https://wasserportal.rlp-umwelt.de/kartendienste) | Water depth per scenario (WMS) | CC BY 4.0 |
| [VRN GTFS Sollfahrplandaten](https://opendata.vrn.de/datasets/vrn-und-rnn-gtfs-sollfahrplandaten-aktuell) | Bus stops and lines | DL-DE BY 2.0 |
| [Deutscher Wetterdienst](https://www.dwd.de/warnungen) | Live weather warnings | Quelle: Deutscher Wetterdienst |
| [OpenStreetMap](https://www.openstreetmap.org/copyright) | Base map, optional extra layers | ODbL |

The GTFS zip (166 MB) is not in this repo. [Download it directly](https://geoportal.vrn.de/services/sharing/rest/content/items/4ec4b1d131eb46a6bb8e216ce9b90eff/data) (feed valid 19.11.–31.12.2026) and save it as `data/jadwal/vrn-rnn-gtfs-20261119.zip`. The technical build steps are in [`BUILD.md`](BUILD.md).

## Contributing

- Commits follow [Conventional Commits](https://www.conventionalcommits.org), in English, with the task ID from the plan. Example: `feat(web): colour stops by depth class (M4)`.
- One commit per task.
- One owner per file (see BUILD.md section 2): A · Data → `scripts/`, B · Map → `web/`, C · Story → `docs/` checks and `web/sticker.html`, D · Pitch → `web/texts.de.json`, `docs/pitch.md`, `docs/submission.md`. `web/config.json` is shared by A and B.
- Use your GitHub noreply email.

## AI use

Planning and code are written with the help of Claude (Anthropic). AI-assisted commits carry a `Co-Authored-By` trailer.
