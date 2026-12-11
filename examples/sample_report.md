# Geometric design check report

* Standard: **NCDOT (North Carolina) criteria overlay** (resolution order: ncdot -> aashto_2018)
* Design speed: **50 mph**
* emax: **8%** (NCDOT Roadway Design Manual, revised November 2026, Part I Table 3-5, Superelevation Guidelines (p. 3-10); spiral use per Section 3.3.2 (p. 3-4))
* Horizontal alignment: L-Line, 10+00.00 to 67+96.66 (5,796.66 ft)
* Profile: L-Line PGL, 10+00.00 to 55+00.00
* Result: **PASS**: 18 pass, 0 fail, 2 warning, 7 info

> **Source status.** The values below come from sources whose transcription has not been verified, or are placeholders. Confirm each against the governing document before this report is used for design:
> * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Section 3.3.8.2.2, Length of Spiral (Eq. 3-28, minimum lateral shift) [unverified transcription]
> * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Section 3.3.8.2.2, Length of Spiral (Eq. 3-30, maximum lateral shift) [unverified transcription]
> * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Section 3.3.8.2.2, Length of Spiral (Eq. 3-29, rate of increase of lateral acceleration) [unverified transcription]

## Horizontal curve data

| pi | pi_station | delta | radius_ft | degree_of_curve | tangent_in_ft | tangent_out_ft | arc_length_ft | total_length_ft | external_ft | middle_ordinate_ft | pc | pt | ls_in_ft | ls_out_ft | theta_s_in | theta_s_out | ts | sc | cs | st |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PI-1 | 26+15.55 | 34°47'46" RT | 1200.0 | 4°46'29" | 376.01 | 376.01 | 728.77 | 728.77 | 57.53 | 54.9 | 22+39.54 | 29+68.30 |  |  |  |  |  |  |  |  |
| PI-2 | 39+26.46 | 40°53'31" LT | 1500.0 | 3°49'11" | 647.02 | 647.02 | 895.55 | 1245.55 | 101.76 |  |  |  | 175 | 175 | 3°20'32" | 3°20'32" | 32+79.44 | 34+54.44 | 43+49.98 | 45+24.98 |
| PI-3 | 58+01.50 | 22°11'12" RT | 2000.0 | 2°51'53" | 392.14 | 392.14 | 774.46 | 774.46 | 38.08 | 37.37 | 54+09.36 | 61+83.82 |  |  |  |  |  |  |  |  |

## Profile grades

| from | to | grade_percent |
|---|---|---|
| 10+00.00 | 25+00.00 | 0.8 |
| 25+00.00 | 42+00.00 | -1.2941 |
| 42+00.00 | 55+00.00 | 0.9231 |

## Vertical curve data

| pvi | pvi_station | pvi_elevation_ft | type | length_ft | g1_percent | g2_percent | a_percent | k | vpc | vpc_elevation_ft | vpt | vpt_elevation_ft | high/low point |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PVI-1 | 25+00.00 | 312.0 | crest | 600 | 0.8 | -1.2941 | 2.0941 | 286.52 | 22+00.00 | 309.6 | 28+00.00 | 308.118 | 24+29.21 / 310.517 |
| PVI-2 | 42+00.00 | 290.0 | sag | 400 | -1.2941 | 0.9231 | 2.2172 | 180.41 | 40+00.00 | 292.588 | 44+00.00 | 291.846 | 42+33.47 / 291.078 |

## Check summary

| # | Check | Element | Location | Required | Provided | Status |
|---|---|---|---|---|---|---|
| 1 | Maximum superelevation rate for facility | Rural Arterials, Rural Collectors | All | in 0.08  | 0.08 | **INFO** |
| 2 | Stopping sight distance (design value) | Project | All | 425 ft | - | **INFO** |
| 3 | Minimum radius | PI-1 | 22+39.54 to 29+68.30 | 757.58 ft | 1,200 ft | **PASS** |
| 4 | Superelevation rate (AASHTO Method 5) | PI-1 | 22+39.54 to 29+68.30 | 7 % | - | **INFO** |
| 5 | Horizontal sightline offset (SSD) | PI-1 | 22+39.54 to 29+68.30 | 19.15 ft | 30 ft | **PASS** |
| 6 | Minimum radius | PI-2 | 32+79.44 to 45+24.98 | 757.58 ft | 1,500 ft | **PASS** |
| 7 | Superelevation rate (AASHTO Method 5) | PI-2 | 32+79.44 to 45+24.98 | 6.2 % | - | **INFO** |
| 8 | Spiral length (entry) | PI-2 | 32+79.44 to 45+24.98 | between 154.1 and 344.7 ft | 175 ft | **PASS** |
| 9 | Spiral length (exit) | PI-2 | 32+79.44 to 45+24.98 | between 154.1 and 344.7 ft | 175 ft | **PASS** |
| 10 | Spiral length vs superelevation runoff (entry) | PI-2 | 32+79.44 to 45+24.98 | 148.8 ft | 175 ft | **PASS** |
| 11 | Spiral length vs superelevation runoff (exit) | PI-2 | 32+79.44 to 45+24.98 | 148.8 ft | 175 ft | **PASS** |
| 12 | Horizontal sightline offset (SSD) | PI-2 | 32+79.44 to 45+24.98 | 15.68 ft | - | **INFO** |
| 13 | Minimum radius | PI-3 | 54+09.36 to 61+83.82 | 757.58 ft | 2,000 ft | **PASS** |
| 14 | Superelevation rate (AASHTO Method 5) | PI-3 | 54+09.36 to 61+83.82 | 5.1 % | - | **INFO** |
| 15 | Horizontal sightline offset (SSD) | PI-3 | 54+09.36 to 61+83.82 | 11.28 ft | - | **INFO** |
| 16 | Maximum grade | Grade 1 | 10+00.00 to 25+00.00 | 6 % | 0.8 % | **PASS** |
| 17 | Minimum grade | Grade 1 | 10+00.00 to 25+00.00 | 0.5 % | 0.8 % | **PASS** |
| 18 | Maximum grade | Grade 2 | 25+00.00 to 42+00.00 | 6 % | 1.29 % | **PASS** |
| 19 | Minimum grade | Grade 2 | 25+00.00 to 42+00.00 | 0.5 % | 1.29 % | **PASS** |
| 20 | Maximum grade | Grade 3 | 42+00.00 to 55+00.00 | 6 % | 0.92 % | **PASS** |
| 21 | Minimum grade | Grade 3 | 42+00.00 to 55+00.00 | 0.5 % | 0.92 % | **PASS** |
| 22 | Crest vertical curve, stopping sight distance | PVI-1 | 22+00.00 to 28+00.00 | 0 ft | 600 ft | **PASS** |
| 23 | Drainage review for flat vertical curve | PVI-1 | 22+00.00 to 28+00.00 | 167 | 286.52 | **WARN** |
| 24 | Minimum vertical curve length (appearance) | PVI-1 | 22+00.00 to 28+00.00 | 150 ft | 600 ft | **PASS** |
| 25 | Sag vertical curve, headlight sight distance | PVI-2 | 40+00.00 to 44+00.00 | 0 ft | 400 ft | **PASS** |
| 26 | Drainage review for flat vertical curve | PVI-2 | 40+00.00 to 44+00.00 | 167 | 180.41 | **WARN** |
| 27 | Minimum vertical curve length (appearance) | PVI-2 | 40+00.00 to 44+00.00 | 150 ft | 400 ft | **PASS** |

## Check details

### 1. Maximum superelevation rate for facility: Rural Arterials, Rural Collectors (INFO)

* Location: All
* Equation: `emax from the agency superelevation guidelines table`
* Inputs: facility_type = rural_arterial_collector, emax = 0.08, allowed = 0.08
* Sources:
  * NCDOT Roadway Design Manual, revised November 2026, Part I Table 3-5, Superelevation Guidelines (p. 3-10); spiral use per Section 3.3.2 (p. 3-4)

### 2. Stopping sight distance (design value): Project (INFO)

* Location: All
* Equation: `SSD = 1.47 V t + 1.075 V^2 / a`
* Inputs: V_mph = 50, t_s = 2.5, a_ft_s2 = 11.2, SSD_equation_ft = 423.71
* Required: 425 ft; provided: -
* Sources:
  * NCDOT Roadway Design Manual, revised November 2026, Part I Table 3-1, Stopping Sight Distance on Grades, level (0%) column (p. 3-2)
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Section 3.2.2.2, Brake Reaction Time; confirmed by NCDOT Roadway Design Manual, rev. November 2026, Part I Table 3-1 and Section 3.2.1
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Section 3.2.2.3, Braking Distance (Eq. 3-2); confirmed by NCDOT Roadway Design Manual, rev. November 2026, Part I Table 3-1 and Section 3.2.1
* Note: Equation gives 423.7 ft; the rounded table value 425 ft governs.

### 3. Minimum radius: PI-1 (PASS)

* Location: 22+39.54 to 29+68.30
* Equation: `Rmin = V^2 / (15 (emax + fmax))`
* Inputs: V_mph = 50, emax = 0.08, fmax = 0.14
* Required (>=): 757.58 ft; provided: 1,200 ft
* Sources:
  * NCDOT Roadway Design Manual, revised November 2026, Part I Table 3-5, Superelevation Guidelines (p. 3-10); spiral use per Section 3.3.2 (p. 3-4)
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Table 3-7, Minimum Radius Using Limiting Values of e and f (maximum side friction factor); confirmed by Iowa DOT Design Manual 2B, Tables 2B.1 and 2B.2, citing GB 2018 Table 3-7 and p. 3-62 (https://iowadot.gov/design-manual/chapter-2-alignments/2b-superelevation); TxDOT Roadway Design Manual Section 4.7.5, Tables 4-6 and 4-7 (https://www.txdot.gov/manuals/des/rdw/chapter-4--basic-design-criteria/4-7-horizontal-alignment/4-7-5-superelevation-rate-on-rural-and-high-speed-.html)

### 4. Superelevation rate (AASHTO Method 5): PI-1 (INFO)

* Location: 22+39.54 to 29+68.30
* Equation: `Method 5 parabolic distribution of f; e = V^2/(15R) - f`
* Inputs: R_ft = 1,200, V_mph = 50, VR_mph = 44, emax = 0.08, fmax = 0.14, e_exact_pct = 6.97, f = 0.07, runoff_Lr_ft = 168, tangent_runout_Lt_ft = 48
* Required: 7 %; provided: -
* Sources:
  * NCDOT Roadway Design Manual, revised November 2026, Part I Table 3-5, Superelevation Guidelines (p. 3-10); spiral use per Section 3.3.2 (p. 3-4)
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Table 3-7, Minimum Radius Using Limiting Values of e and f (maximum side friction factor); confirmed by Iowa DOT Design Manual 2B, Tables 2B.1 and 2B.2, citing GB 2018 Table 3-7 and p. 3-62 (https://iowadot.gov/design-manual/chapter-2-alignments/2b-superelevation); TxDOT Roadway Design Manual Section 4.7.5, Tables 4-6 and 4-7 (https://www.txdot.gov/manuals/des/rdw/chapter-4--basic-design-criteria/4-7-horizontal-alignment/4-7-5-superelevation-rate-on-rural-and-high-speed-.html)
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Section 3.3.5, Method 5 distribution of e and f (average running speed by design speed); design e tables are Tables 3-8 to 3-12; confirmed by TxDOT Roadway Design Manual Section 4.7.5, Tables 4-6 and 4-7 (https://www.txdot.gov/manuals/des/rdw/chapter-4--basic-design-criteria/4-7-horizontal-alignment/4-7-5-superelevation-rate-on-rural-and-high-speed-.html)
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Section 3.3.8, Maximum Relative Gradients (GB 2018 p. 3-62); confirmed by Iowa DOT Design Manual 2B, Tables 2B.1 and 2B.2, citing GB 2018 Table 3-7 and p. 3-62 (https://iowadot.gov/design-manual/chapter-2-alignments/2b-superelevation); TxDOT Roadway Design Manual Section 4.7.6, Tables 4-8 and 4-9 (https://www.txdot.gov/manuals/des/rdw/chapter-4--basic-design-criteria/4-7-horizontal-alignment/4-7-6-superelevation-transition-length.html)
* Note: Design e = 7.0% (rounded up to 0.1%). Runoff Lr = 168 ft and runout Lt = 48 ft for 1 x 12 ft lane(s) rotated, Green Book Eqs. 3-23/3-24.
* Note: Compare to the agency's published superelevation table before design use.

### 5. Horizontal sightline offset (SSD): PI-1 (PASS)

* Location: 22+39.54 to 29+68.30
* Equation: `HSO = R [1 - cos(28.65 S / R)]`
* Inputs: R_ft = 1,200, S_ft = 429.27
* Required (>=): 19.15 ft; provided: 30 ft
* Sources:
  * NCDOT Roadway Design Manual, revised November 2026, Part I Table 3-1, Stopping Sight Distance on Grades (p. 3-2), from GB Tables 3-1 and 3-2
  * roadway_engine, computed from the cited equation
* Note: R is taken as the centreline radius; use the inside-lane centre radius for final checks.
* Note: Grade at mid-curve is 0.61%; SSD 429 ft (downgrade, interpolated) used for a two-way road.

### 6. Minimum radius: PI-2 (PASS)

* Location: 32+79.44 to 45+24.98
* Equation: `Rmin = V^2 / (15 (emax + fmax))`
* Inputs: V_mph = 50, emax = 0.08, fmax = 0.14
* Required (>=): 757.58 ft; provided: 1,500 ft
* Sources:
  * NCDOT Roadway Design Manual, revised November 2026, Part I Table 3-5, Superelevation Guidelines (p. 3-10); spiral use per Section 3.3.2 (p. 3-4)
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Table 3-7, Minimum Radius Using Limiting Values of e and f (maximum side friction factor); confirmed by Iowa DOT Design Manual 2B, Tables 2B.1 and 2B.2, citing GB 2018 Table 3-7 and p. 3-62 (https://iowadot.gov/design-manual/chapter-2-alignments/2b-superelevation); TxDOT Roadway Design Manual Section 4.7.5, Tables 4-6 and 4-7 (https://www.txdot.gov/manuals/des/rdw/chapter-4--basic-design-criteria/4-7-horizontal-alignment/4-7-5-superelevation-rate-on-rural-and-high-speed-.html)

### 7. Superelevation rate (AASHTO Method 5): PI-2 (INFO)

* Location: 32+79.44 to 45+24.98
* Equation: `Method 5 parabolic distribution of f; e = V^2/(15R) - f`
* Inputs: R_ft = 1,500, V_mph = 50, VR_mph = 44, emax = 0.08, fmax = 0.14, e_exact_pct = 6.15, f = 0.05, runoff_Lr_ft = 148.8, tangent_runout_Lt_ft = 48
* Required: 6.2 %; provided: -
* Sources:
  * NCDOT Roadway Design Manual, revised November 2026, Part I Table 3-5, Superelevation Guidelines (p. 3-10); spiral use per Section 3.3.2 (p. 3-4)
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Table 3-7, Minimum Radius Using Limiting Values of e and f (maximum side friction factor); confirmed by Iowa DOT Design Manual 2B, Tables 2B.1 and 2B.2, citing GB 2018 Table 3-7 and p. 3-62 (https://iowadot.gov/design-manual/chapter-2-alignments/2b-superelevation); TxDOT Roadway Design Manual Section 4.7.5, Tables 4-6 and 4-7 (https://www.txdot.gov/manuals/des/rdw/chapter-4--basic-design-criteria/4-7-horizontal-alignment/4-7-5-superelevation-rate-on-rural-and-high-speed-.html)
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Section 3.3.5, Method 5 distribution of e and f (average running speed by design speed); design e tables are Tables 3-8 to 3-12; confirmed by TxDOT Roadway Design Manual Section 4.7.5, Tables 4-6 and 4-7 (https://www.txdot.gov/manuals/des/rdw/chapter-4--basic-design-criteria/4-7-horizontal-alignment/4-7-5-superelevation-rate-on-rural-and-high-speed-.html)
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Section 3.3.8, Maximum Relative Gradients (GB 2018 p. 3-62); confirmed by Iowa DOT Design Manual 2B, Tables 2B.1 and 2B.2, citing GB 2018 Table 3-7 and p. 3-62 (https://iowadot.gov/design-manual/chapter-2-alignments/2b-superelevation); TxDOT Roadway Design Manual Section 4.7.6, Tables 4-8 and 4-9 (https://www.txdot.gov/manuals/des/rdw/chapter-4--basic-design-criteria/4-7-horizontal-alignment/4-7-6-superelevation-transition-length.html)
* Note: Design e = 6.2% (rounded up to 0.1%). Runoff Lr = 149 ft and runout Lt = 48 ft for 1 x 12 ft lane(s) rotated, Green Book Eqs. 3-23/3-24.
* Note: Compare to the agency's published superelevation table before design use.

### 8. Spiral length (entry): PI-2 (PASS)

* Location: 32+79.44 to 45+24.98
* Equation: `Ls_min = max(sqrt(24 p_min R), 3.15 V^3/(R C)); Ls_max = sqrt(24 p_max R)`
* Inputs: R_ft = 1,500, V_mph = 50, p_min = 0.66, p_max = 3.3, C = 4, Ls_max_ft = 344.67
* Required (between 154.1 and 344.7): 154.14 ft; provided: 175 ft
* Sources:
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Section 3.3.8.2.2, Length of Spiral (Eq. 3-28, minimum lateral shift) [unverified transcription]
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Section 3.3.8.2.2, Length of Spiral (Eq. 3-30, maximum lateral shift) [unverified transcription]
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Section 3.3.8.2.2, Length of Spiral (Eq. 3-29, rate of increase of lateral acceleration) [unverified transcription]

### 9. Spiral length (exit): PI-2 (PASS)

* Location: 32+79.44 to 45+24.98
* Equation: `Ls_min = max(sqrt(24 p_min R), 3.15 V^3/(R C)); Ls_max = sqrt(24 p_max R)`
* Inputs: R_ft = 1,500, V_mph = 50, p_min = 0.66, p_max = 3.3, C = 4, Ls_max_ft = 344.67
* Required (between 154.1 and 344.7): 154.14 ft; provided: 175 ft
* Sources:
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Section 3.3.8.2.2, Length of Spiral (Eq. 3-28, minimum lateral shift) [unverified transcription]
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Section 3.3.8.2.2, Length of Spiral (Eq. 3-30, maximum lateral shift) [unverified transcription]
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Section 3.3.8.2.2, Length of Spiral (Eq. 3-29, rate of increase of lateral acceleration) [unverified transcription]

### 10. Spiral length vs superelevation runoff (entry): PI-2 (PASS)

* Location: 32+79.44 to 45+24.98
* Equation: `Lr = (w n1) ed bw / delta; spiral length = runoff length`
* Inputs: e_pct = 6.2, max_relative_gradient_pct = 0.5, w_ft = 12, n1 = 1
* Required (>=): 148.8 ft; provided: 175 ft
* Sources:
  * NCDOT Roadway Design Manual, revised November 2026, Part I Section 3.3.2, Spiral Curves (p. 3-4), runoff length equals spiral length, using GB Eq. 3-23
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Section 3.3.8, Maximum Relative Gradients (GB 2018 p. 3-62); confirmed by Iowa DOT Design Manual 2B, Tables 2B.1 and 2B.2, citing GB 2018 Table 3-7 and p. 3-62 (https://iowadot.gov/design-manual/chapter-2-alignments/2b-superelevation); TxDOT Roadway Design Manual Section 4.7.6, Tables 4-8 and 4-9 (https://www.txdot.gov/manuals/des/rdw/chapter-4--basic-design-criteria/4-7-horizontal-alignment/4-7-6-superelevation-transition-length.html)
  * roadway_engine, computed from the cited equation

### 11. Spiral length vs superelevation runoff (exit): PI-2 (PASS)

* Location: 32+79.44 to 45+24.98
* Equation: `Lr = (w n1) ed bw / delta; spiral length = runoff length`
* Inputs: e_pct = 6.2, max_relative_gradient_pct = 0.5, w_ft = 12, n1 = 1
* Required (>=): 148.8 ft; provided: 175 ft
* Sources:
  * NCDOT Roadway Design Manual, revised November 2026, Part I Section 3.3.2, Spiral Curves (p. 3-4), runoff length equals spiral length, using GB Eq. 3-23
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Section 3.3.8, Maximum Relative Gradients (GB 2018 p. 3-62); confirmed by Iowa DOT Design Manual 2B, Tables 2B.1 and 2B.2, citing GB 2018 Table 3-7 and p. 3-62 (https://iowadot.gov/design-manual/chapter-2-alignments/2b-superelevation); TxDOT Roadway Design Manual Section 4.7.6, Tables 4-8 and 4-9 (https://www.txdot.gov/manuals/des/rdw/chapter-4--basic-design-criteria/4-7-horizontal-alignment/4-7-6-superelevation-transition-length.html)
  * roadway_engine, computed from the cited equation

### 12. Horizontal sightline offset (SSD): PI-2 (INFO)

* Location: 32+79.44 to 45+24.98
* Equation: `HSO = R [1 - cos(28.65 S / R)]`
* Inputs: R_ft = 1,500, S_ft = 434.06
* Required (>=): 15.68 ft; provided: -
* Sources:
  * NCDOT Roadway Design Manual, revised November 2026, Part I Table 3-1, Stopping Sight Distance on Grades (p. 3-2), from GB Tables 3-1 and 3-2
  * roadway_engine, computed from the cited equation
* Note: R is taken as the centreline radius; use the inside-lane centre radius for final checks.
* Note: Grade at mid-curve is 1.29%; SSD 434 ft (downgrade, interpolated) used for a two-way road.
* Note: No obstruction offset supplied; value shown is the clearance required.

### 13. Minimum radius: PI-3 (PASS)

* Location: 54+09.36 to 61+83.82
* Equation: `Rmin = V^2 / (15 (emax + fmax))`
* Inputs: V_mph = 50, emax = 0.08, fmax = 0.14
* Required (>=): 757.58 ft; provided: 2,000 ft
* Sources:
  * NCDOT Roadway Design Manual, revised November 2026, Part I Table 3-5, Superelevation Guidelines (p. 3-10); spiral use per Section 3.3.2 (p. 3-4)
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Table 3-7, Minimum Radius Using Limiting Values of e and f (maximum side friction factor); confirmed by Iowa DOT Design Manual 2B, Tables 2B.1 and 2B.2, citing GB 2018 Table 3-7 and p. 3-62 (https://iowadot.gov/design-manual/chapter-2-alignments/2b-superelevation); TxDOT Roadway Design Manual Section 4.7.5, Tables 4-6 and 4-7 (https://www.txdot.gov/manuals/des/rdw/chapter-4--basic-design-criteria/4-7-horizontal-alignment/4-7-5-superelevation-rate-on-rural-and-high-speed-.html)

### 14. Superelevation rate (AASHTO Method 5): PI-3 (INFO)

* Location: 54+09.36 to 61+83.82
* Equation: `Method 5 parabolic distribution of f; e = V^2/(15R) - f`
* Inputs: R_ft = 2,000, V_mph = 50, VR_mph = 44, emax = 0.08, fmax = 0.14, e_exact_pct = 5.07, f = 0.03, runoff_Lr_ft = 122.4, tangent_runout_Lt_ft = 48
* Required: 5.1 %; provided: -
* Sources:
  * NCDOT Roadway Design Manual, revised November 2026, Part I Table 3-5, Superelevation Guidelines (p. 3-10); spiral use per Section 3.3.2 (p. 3-4)
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Table 3-7, Minimum Radius Using Limiting Values of e and f (maximum side friction factor); confirmed by Iowa DOT Design Manual 2B, Tables 2B.1 and 2B.2, citing GB 2018 Table 3-7 and p. 3-62 (https://iowadot.gov/design-manual/chapter-2-alignments/2b-superelevation); TxDOT Roadway Design Manual Section 4.7.5, Tables 4-6 and 4-7 (https://www.txdot.gov/manuals/des/rdw/chapter-4--basic-design-criteria/4-7-horizontal-alignment/4-7-5-superelevation-rate-on-rural-and-high-speed-.html)
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Section 3.3.5, Method 5 distribution of e and f (average running speed by design speed); design e tables are Tables 3-8 to 3-12; confirmed by TxDOT Roadway Design Manual Section 4.7.5, Tables 4-6 and 4-7 (https://www.txdot.gov/manuals/des/rdw/chapter-4--basic-design-criteria/4-7-horizontal-alignment/4-7-5-superelevation-rate-on-rural-and-high-speed-.html)
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Section 3.3.8, Maximum Relative Gradients (GB 2018 p. 3-62); confirmed by Iowa DOT Design Manual 2B, Tables 2B.1 and 2B.2, citing GB 2018 Table 3-7 and p. 3-62 (https://iowadot.gov/design-manual/chapter-2-alignments/2b-superelevation); TxDOT Roadway Design Manual Section 4.7.6, Tables 4-8 and 4-9 (https://www.txdot.gov/manuals/des/rdw/chapter-4--basic-design-criteria/4-7-horizontal-alignment/4-7-6-superelevation-transition-length.html)
* Note: Design e = 5.1% (rounded up to 0.1%). Runoff Lr = 122 ft and runout Lt = 48 ft for 1 x 12 ft lane(s) rotated, Green Book Eqs. 3-23/3-24.
* Note: Compare to the agency's published superelevation table before design use.

### 15. Horizontal sightline offset (SSD): PI-3 (INFO)

* Location: 54+09.36 to 61+83.82
* Equation: `HSO = R [1 - cos(28.65 S / R)]`
* Inputs: R_ft = 2,000, S_ft = 425
* Required (>=): 11.28 ft; provided: -
* Sources:
  * NCDOT Roadway Design Manual, revised November 2026, Part I Table 3-1, Stopping Sight Distance on Grades, level (0%) column (p. 3-2)
  * roadway_engine, computed from the cited equation
* Note: R is taken as the centreline radius; use the inside-lane centre radius for final checks.
* Note: No obstruction offset supplied; value shown is the clearance required.

### 16. Maximum grade: Grade 1 (PASS)

* Location: 10+00.00 to 25+00.00
* Equation: `|g| <= g_max`
* Inputs: g_pct = 0.8
* Required (<=): 6 %; provided: 0.8 %
* Sources:
  * Project design criteria, user-supplied input

### 17. Minimum grade: Grade 1 (PASS)

* Location: 10+00.00 to 25+00.00
* Equation: `|g| >= g_min (check within vertical curves too)`
* Inputs: g_pct = 0.8
* Required (>=): 0.5 %; provided: 0.8 %
* Sources:
  * NCDOT Roadway Design Manual, revised November 2026, Part I Section 3.5.3, Minimum Grades (p. 3-11)

### 18. Maximum grade: Grade 2 (PASS)

* Location: 25+00.00 to 42+00.00
* Equation: `|g| <= g_max`
* Inputs: g_pct = -1.29
* Required (<=): 6 %; provided: 1.29 %
* Sources:
  * Project design criteria, user-supplied input

### 19. Minimum grade: Grade 2 (PASS)

* Location: 25+00.00 to 42+00.00
* Equation: `|g| >= g_min (check within vertical curves too)`
* Inputs: g_pct = -1.29
* Required (>=): 0.5 %; provided: 1.29 %
* Sources:
  * NCDOT Roadway Design Manual, revised November 2026, Part I Section 3.5.3, Minimum Grades (p. 3-11)

### 20. Maximum grade: Grade 3 (PASS)

* Location: 42+00.00 to 55+00.00
* Equation: `|g| <= g_max`
* Inputs: g_pct = 0.92
* Required (<=): 6 %; provided: 0.92 %
* Sources:
  * Project design criteria, user-supplied input

### 21. Minimum grade: Grade 3 (PASS)

* Location: 42+00.00 to 55+00.00
* Equation: `|g| >= g_min (check within vertical curves too)`
* Inputs: g_pct = 0.92
* Required (>=): 0.5 %; provided: 0.92 %
* Sources:
  * NCDOT Roadway Design Manual, revised November 2026, Part I Section 3.5.3, Minimum Grades (p. 3-11)

### 22. Crest vertical curve, stopping sight distance: PVI-1 (PASS)

* Location: 22+00.00 to 28+00.00
* Equation: `S<L: L = A S^2 / (200 (sqrt h1 + sqrt h2)^2); S>L: L = 2S - 200 (sqrt h1 + sqrt h2)^2 / A`
* Inputs: A_pct = 2.09, S_ft = 425, h1_ft = 3.5, h2_ft = 2, L_ft = 600, K_provided = 286.52, K_table = 84, SSD_available_ft = 815.32
* Required (>=): 0 ft; provided: 600 ft
* Sources:
  * NCDOT Roadway Design Manual, revised November 2026, Part I Table 3-1, Stopping Sight Distance on Grades, level (0%) column (p. 3-2)
  * NCDOT Roadway Design Manual, revised November 2026, Part I Section 3.2.1, Sight Distance General Considerations (p. 3-1)
  * NCDOT Roadway Design Manual, revised November 2026, Part I Section 3.2.1, Sight Distance General Considerations (p. 3-1)
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Table 3-35, Design Controls for Crest Vertical Curves Based on Stopping Sight Distance (7th ed. numbering as cited by NCDOT RDM 3.5.4; Table 3-34 in the 6th ed.); confirmed by TxDOT Roadway Design Manual Section 4.8.2, Table 4-12 (https://www.txdot.gov/manuals/des/rdw/chapter-4--basic-design-criteria/4-8-vertical-alignment/4-8-2-vertical-curves.html)
* Note: K provided = 286.5; tabulated design K = 84 (K is a check on the S<L case only).
* Note: Sight distance available on this curve = 815 ft vs 425 ft required.

### 23. Drainage review for flat vertical curve: PVI-1 (WARN)

* Location: 22+00.00 to 28+00.00
* Equation: `K <= limit, otherwise coordinate with Hydraulics`
* Inputs: K = 286.52
* Required (<=): 167; provided: 286.52
* Sources:
  * NCDOT Roadway Design Manual, revised November 2026, Part I Section 3.5.4, Vertical Curves (p. 3-11), coordinate with Hydraulics when K > 167
* Note: K exceeds the review limit: coordinate with the Hydraulics Unit on hydroplaning and drainage.

### 24. Minimum vertical curve length (appearance): PVI-1 (PASS)

* Location: 22+00.00 to 28+00.00
* Equation: `L >= 3 V`
* Inputs: V_mph = 50
* Required (>=): 150 ft; provided: 600 ft
* Sources:
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Section 3.4.6.2, Crest Vertical Curves (minimum length L = 3V for appearance); confirmed by TxDOT Roadway Design Manual Section 4.8.2, Table 4-12 (https://www.txdot.gov/manuals/des/rdw/chapter-4--basic-design-criteria/4-8-vertical-alignment/4-8-2-vertical-curves.html)

### 25. Sag vertical curve, headlight sight distance: PVI-2 (PASS)

* Location: 40+00.00 to 44+00.00
* Equation: `S<L: L = A S^2 / (200 (h + S tan b)); S>L: L = 2S - 200 (h + S tan b) / A`
* Inputs: A_pct = 2.22, S_ft = 425, h_ft = 2, beta_deg = 1, L_ft = 400, K_provided = 180.41, K_table = 96, SSD_available_ft = 1,377.24
* Required (>=): 0 ft; provided: 400 ft
* Sources:
  * NCDOT Roadway Design Manual, revised November 2026, Part I Table 3-1, Stopping Sight Distance on Grades, level (0%) column (p. 3-2)
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Section 3.4.6.3, Sag Vertical Curves (headlight sight distance); confirmed by Nebraska DOT Roadway Design Manual Chapter 3, p. 3-30, citing GB 2018 Section 3.4.6.3 (https://dot.nebraska.gov/media/w3gdqtbp/f-chap-3-roadway-alignment.pdf)
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Section 3.4.6.3, Sag Vertical Curves (upward divergence of light beam); confirmed by Nebraska DOT Roadway Design Manual Chapter 3, p. 3-30, citing GB 2018 Section 3.4.6.3 (https://dot.nebraska.gov/media/w3gdqtbp/f-chap-3-roadway-alignment.pdf)
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Table 3-37, Design Controls for Sag Vertical Curves (7th ed. numbering as cited by NCDOT RDM 3.5.4; Table 3-36 in the 6th ed.); confirmed by TxDOT Roadway Design Manual Section 4.8.2, Table 4-12 (https://www.txdot.gov/manuals/des/rdw/chapter-4--basic-design-criteria/4-8-vertical-alignment/4-8-2-vertical-curves.html)
* Note: K provided = 180.4; tabulated design K = 96 (K is a check on the S<L case only).
* Note: Sight distance available on this curve = 1377 ft vs 425 ft required.

### 26. Drainage review for flat vertical curve: PVI-2 (WARN)

* Location: 40+00.00 to 44+00.00
* Equation: `K <= limit, otherwise coordinate with Hydraulics`
* Inputs: K = 180.41
* Required (<=): 167; provided: 180.41
* Sources:
  * NCDOT Roadway Design Manual, revised November 2026, Part I Section 3.5.4, Vertical Curves (p. 3-11), coordinate with Hydraulics when K > 167
* Note: K exceeds the review limit: coordinate with the Hydraulics Unit on hydroplaning and drainage.

### 27. Minimum vertical curve length (appearance): PVI-2 (PASS)

* Location: 40+00.00 to 44+00.00
* Equation: `L >= 3 V`
* Inputs: V_mph = 50
* Required (>=): 150 ft; provided: 400 ft
* Sources:
  * A Policy on Geometric Design of Highways and Streets, 7th Edition (2018), Section 3.4.6.2, Crest Vertical Curves (minimum length L = 3V for appearance); confirmed by TxDOT Roadway Design Manual Section 4.8.2, Table 4-12 (https://www.txdot.gov/manuals/des/rdw/chapter-4--basic-design-criteria/4-8-vertical-alignment/4-8-2-vertical-curves.html)
