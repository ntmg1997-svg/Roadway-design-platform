# Roadway Design Platform

An AI-assisted roadway design platform ("ORD lite with AI prompts"): trace existing conditions from aerial, GIS and survey data, draw alignments, design to state DOT standards (NCDOT first, then GDOT and SCDOT), and hand the result to OpenRoads Designer.

This repository currently holds the **core engine** (`roadway_engine`), a tested Python package for alignment geometry and geometric design checks. An AI assistant may *propose* geometry; only this deterministic engine decides pass/fail, and every number it uses is tied to a cited source.

## What the engine does

| Area | Capability |
|---|---|
| Horizontal alignment | PI-based alignments with tangents, circular curves (arc definition) and clothoid spirals, symmetric or asymmetric. Stationing, curve tables (PC/PT or TS/SC/CS/ST, T, L, E, M, D), point at station and offset, station/offset of any point. |
| Vertical alignment | PVIs with symmetric parabolic vertical curves. Grades, A, K, VPC/VPT, elevation and grade at any station, high and low points. |
| Design checks | Minimum radius (Rmin = V²/15(e+f)), superelevation by AASHTO Method 5 with runoff and runout, spiral length limits, horizontal sightline offset for SSD, crest curves for SSD, sag curves for headlight sight distance, minimum curve length (3V), max/min grade from project criteria. |
| Report | Markdown and JSON reports. Each check shows the equation, inputs, required vs provided values and the source of every input. Unverified and placeholder sources are listed at the top. |
| ORD interop | LandXML 1.2 export of the horizontal and vertical alignment (Line / Curve / Spiral, PVI / ParaCurve), which ORD imports as civil geometry. |

## Quick start

```bash
pip install -e ".[dev]"
pytest -q
roadway-check examples/sample_project.yaml --out report.md --json report.json --landxml alignment.xml
```

Or from Python:

```python
from roadway_engine import PI, PVI, HorizontalAlignment, VerticalAlignment, DesignCriteria, run_checks

h = HorizontalAlignment([PI(0, 0), PI(1500, 600, radius=1200), PI(2800, 300)], start_station=1000)
v = VerticalAlignment([PVI(1000, 300), PVI(2000, 308, length=500), PVI(3000, 301)])
report = run_checks(DesignCriteria(design_speed_mph=50, standard="ncdot"), h, v)
print(report.to_markdown())
```

## Conventions

* US customary units: feet, mph, percent grade. Stations are 100 ft (`12+34.56`).
* Coordinates are (x, y) = (easting, northing). Azimuths are clockwise from north.
* Offsets are positive to the right of the alignment looking up-station.
* LandXML defaults to US survey feet (`linear_unit="foot"` for international feet).

## Design standards data

Standards live in `src/roadway_engine/standards/data/` as YAML and are swappable:

* `aashto_2018.yaml` is the base (Green Book, 7th edition).
* `ncdot.yaml`, `gdot.yaml`, `scdot.yaml` inherit from it and override only what the state changes.
* A project can point `standards_dirs` at its own folder to supply verified agency tables ahead of the bundled ones.

Every value carries `source`, `ref` (section, table or equation), `status` (`published`, `computed` or `placeholder`) and `verified`.

**Current status**

* **NCDOT** values were read directly from the NCDOT Roadway Design Manual (revised November 2026) and are marked `verified: true`:
  * SSD on grades (Table 3-1)
  * emax by facility type (Table 3-5) and the bridge limits
  * spiral policy and "runoff equals spiral length" (Section 3.3.2)
  * curb and gutter only up to 50 mph design speed (Section 2.2)
  * 0.5% minimum grade (Section 3.5.3)
  * hydraulics review when K > 167 (Section 3.5.4)
* **AASHTO** base values the RDM points to rather than reprints (fmax, K tables, spiral limits, relative gradients) were transcribed without a licensed Green Book copy, so they stay `verified: false`. Tests confirm they agree with the Green Book equations, and RDM Table 3-1 grade columns match Eq. 3-3 within 1.5 ft. Method 5 superelevation reproduces a published AASHTO-based table (TxDOT RDM Tables 4-6 and 4-7, 50 mph) within 0.1%.
* **GDOT and SCDOT** overlays still hold placeholders only.

## Layout

```
src/roadway_engine/
  stationing.py          station formatting / parsing
  geometry/horizontal.py PI alignments, curves, spirals, station/offset
  geometry/spiral.py     clothoid math
  geometry/vertical.py   profiles and vertical curves
  standards/             YAML tables + loader with inheritance and citations
  checks/formulas.py     Green Book equations as pure functions
  checks/runner.py       deterministic checks -> CheckResult list
  checks/report.py       Markdown report
  export/landxml.py      LandXML 1.2 for ORD
  project.py, cli.py     project YAML and `roadway-check` command
```

## Next steps

* Verify the AASHTO base tables against the Green Book, then transcribe GDOT, then SCDOT.
* Unsymmetrical vertical curves, compound and reverse curves, passing and decision sight distance.
* Graphical sightline checks against obstructions from GIS or survey data.
* Best-fit alignment from traced centerline or ROW points.
* Web app front end, IFC 4.3 export and an ORD add-in.
