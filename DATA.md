# Data Sources and Notes

This file documents the origin of the vehicle parameters used in the
canonical JSON files under `data/`. It distinguishes between values
anchored to public sources, values estimated from standard engineering
references, and values constructed within plausible ranges.

No proprietary or confidential data from Formula SAE, TTC, university
projects, or team material is used. All values are either public,
published, or constructed from scratch.

## data/road_car.json

A generic segment C passenger car (Golf/Focus class, front-wheel drive).

| Parameter | Value | Origin |
|---|---|---|
| Wheelbase | 2.65 m | Typical segment C value, in the range of published vehicle models |
| Front weight distribution | 0.60 | Typical front-wheel-drive layout |
| Front track | 1.53 m | Typical segment C value |
| Rear track | 1.51 m | Typical segment C value |
| CG height | 0.56 m | Typical for a passenger car; within the 0.29–0.69 m range measured on combustion vehicles by Previati et al. 2024 |
| Reference mass | 1385 kg | Kerb mass (European definition, with 75 kg driver and 90% fuel) ~1375 kg, plus a small fuel top-up to 1385 kg |
| Inertia Ixx | 470 kg·m² | Estimated from typical roll inertia of a 1.4-tonne passenger car |
| Inertia Iyy | 1900 kg·m² | Estimated from typical pitch inertia |
| Inertia Izz | 2200 kg·m² | Estimated from typical yaw inertia |
| Loaded radius | 0.31 m | Typical for a 205/55 R16 tyre under static load |

Diagonal inertia values satisfy the triangle inequalities; off-diagonal
components are not specified. Values are estimated, not measured.

## data/race_car.json

A Formula SAE-style single-seater (rear-wheel drive, 10-inch wheels).

| Parameter | Value | Origin |
|---|---|---|
| Wheelbase | 1.55 m | Typical FSAE wheelbase (1.5-1.6 m range in published designs) |
| Front weight distribution | ≈0.45 (0.452 from the axle positions in the file) | Typical rear-wheel-drive FSAE layout |
| Front track | 1.20 m | Typical FSAE front track |
| Rear track | 1.18 m | Typical FSAE rear track |
| CG height | 0.32 m | Typical FSAE CG height (0.28-0.35 m range in published designs) |
| Reference mass | 280 kg | Approximate car weight 205 kg + 75 kg driver |
| Inertia Ixx | 80 kg·m² | Estimated from typical FSAE roll inertia |
| Inertia Iyy | 120 kg·m² | Estimated from typical FSAE pitch inertia |
| Inertia Izz | 150 kg·m² | Estimated from typical FSAE yaw inertia |
| Loaded radius | 0.20 m | Typical for 10-inch FSAE slick under static load |

Diagonal inertia values satisfy the triangle inequalities; off-diagonal
components are not specified. Values are estimated, not measured.

## General notes

- **Coordinate system**: see `docs/CONVENTIONS.md`. Origin at the CG of
  the reference load configuration, x forward, y left, z up.
- **Reference load configuration**: includes driver and fuel. A vehicle
  without driver or fuel would be represented as an alternative load
  configuration (deferred to the release scope).
- **Loaded radius**: vertical distance from wheel centre to road surface
  under static reference load. Not the unloaded geometric radius.
- **Geometry method**: both reference files use `direct` geometry
  (axle positions assigned directly). `static_load_based` geometry is
  supported and tested with a dedicated fixture under `tests/fixtures/`.
- **Inertia convention**: off-diagonal elements are the matrix elements
  directly, without sign change (see `docs/SCHEMA.md` §8.7).

## References

- CommonRoad Vehicle Models:
  https://pypi.org/project/commonroad-vehicle-models/
  Used as a cross-check for segment C dimensions. BSD license (per
  package index metadata).
- Previati, G., Mastinu, G., Gobbi, M. (2024). "Mass, Centre of Gravity
  Location and Inertia Tensor of Electric Vehicles: Measured Data for
  Accurate Accident Reconstruction." World Electric Vehicle Journal
  15(6), 266. DOI: 10.3390/wevj15060266. CC BY.
  Provides reference ranges for CG height and inertia, covering both
  combustion and electric vehicles.
- FSAE values are plausible choices, not taken from a specific team or publication.

No data from proprietary sources is used.


**Note on tests/reference/**: `matlab_reference.json` contains outputs of
the legacy MATLAB version of vehkit (R2026b), produced by the export
script in commit `ea38a7e` of the `matlab-legacy` branch. The inputs are
the reference vehicles and the test fixtures. The files under `saved/`
are the same vehicles as written by the MATLAB saver. Both are used to
check the Python port.