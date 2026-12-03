# vehkit


[![CI](https://github.com/RobCut/vehkit/actions/workflows/ci.yml/badge.svg)](https://github.com/RobCut/vehkit/actions/workflows/ci.yml)

A Python toolbox for vehicle data management: a JSON schema for vehicle
definitions, a strict validator with identifiable error identifiers, and
derived geometric properties.

![Top and side views of the two reference vehicles with static axle loads](results/vehicle_layout.png)

## Problem

Vehicle engineering projects — lap time simulation, suspension kinematics,
tyre modelling, control design, machine learning on vehicle states — all
need the same starting point: a consistent, validated description of the
vehicle. Every project that reads vehicle parameters on its own
re-invents the same schema, gets the same conventions wrong, and produces
data that cannot be compared across tools.

vehkit provides that shared foundation: a JSON contract, a validator that
enforces it, and derived properties that every downstream project can
rely on.

## What it does

vehkit reads a vehicle definition from a JSON file, validates it against
the schema, and returns a canonical Python dataclass. From that object, it
calculates geometric properties that downstream projects need:

- `vehkit.load("data/road_car.json")` — read a JSON file into a Vehicle dataclass.
- `vehkit.validate(vehicle)` — check structural and physical constraints
  and return the vehicle.
- `vehkit.save(vehicle, "output.json")` — validate and write back to JSON,
  with pretty printing and UTF-8 without BOM.
- `vehkit.geometry.wheelbase(vehicle)` — distance between the first and
  last axle.
- `vehkit.geometry.track_widths(vehicle)` — track width of each axle.
- `vehkit.geometry.cg_to_axles(vehicle)` — signed longitudinal distance
  from CG to each axle.
- `vehkit.geometry.wheel_centres(vehicle)` — list of wheel centre
  coordinates in the global frame, propagating None where CG height or
  loaded radius are explicitly unknown.
- `vehkit.geometry.wheel_centres_strict(vehicle)` — same as `wheel_centres`
  but raises `vehkit:missingData` when any required component is unknown.
- `vehkit.static_loads.axles(vehicle)` — static vertical loads on each
  axle for two-axle vehicles; raises `vehkit:invalidParameter` if the CG
  is outside the wheelbase.

## What it is not

vehkit does not simulate vehicle dynamics, does not fit tyre models, and
does not import CAD. It is the data contract that other tools build on.
Simulation, tyre fitting and CAD extraction are separate projects in the
same portfolio.

## Method

The JSON schema is versioned (`schema_version: "0.1"`) and documented in
`docs/SCHEMA.md`. It covers geometry (axles, wheels, CG), mass and
inertia, load configurations (reference and alternative), the tyre block
(structural and finiteness constraints; no model-specific interpretation)
and the aerodynamics block (field names only; values are not yet
validated). Static axle loads are derived quantities and are never stored.

Validation is strict and produces identifiable error identifiers
(`vehkit:invalidJSONStructure`, `vehkit:invalidParameter`,
`vehkit:invalidInertia`, `vehkit:axleOrderMismatch`,
`vehkit:wheelOrderMismatch`, `vehkit:conflictingGeometryDefinition`,
`vehkit:unsupportedAxleCount`, `vehkit:unsupportedSchemaVersion`,
`vehkit:missingData`; the complete list is in `docs/DESIGN.md` §1.5).
Every failure has a code that downstream code can catch and react to,
not a free-form message.

Inertia validation checks diagonal non-negativity, the triangle
inequalities, and positive semidefiniteness within tolerances defined in
`docs/DESIGN.md` §1.7. Geometry validation enforces axle ordering (front
to rear), wheel ordering (left to right with canonical id tie-breaking),
and mutual exclusivity between geometry definition methods.

## Results

- Automated test suite passing locally and on GitHub Actions
  (see CI badge above).
- Two reference vehicles in `data/`: a generic segment C road car
  (1385 kg, 2.65 m wheelbase) and a Formula SAE-style single-seater
  (280 kg, 1.55 m wheelbase).
- Round-trip preservation of assigned data (`load` → `save` → `load`).
- Distinction between absent, unknown (null) and zero-valued data is
  preserved through the round-trip.
- Geometry and static loads agree with the legacy MATLAB implementation
(`tests/reference/`) with a relative tolerance of 1e-8.

## Limitations

This is the **alpha** scope. The following are deliberately deferred to
the v0.1.0 release:

- Aerodynamic calculations and validation of aerodynamic values
  (unrecognized keys in the block are already rejected).
- Individual wheel load distribution within an axle.
- Semantic validation of tyre parameters (model-specific interpretation
  of PCX1, PDY1, etc.; structural and finiteness validation is done).

Road surface is assumed to be flat and horizontal. Loaded radii are the
values specified in the reference configuration; variations due to static
load changes between load configurations are not modelled.

## Reproducibility

Requirements:
- Miniconda (or Anaconda)
- Git

To reproduce:

1. Create the conda environment:

   ```conda env create -f environment.yml```
   
   ```conda activate vehkit```

2. Run the test suite:

   ```pytest```

3. Regenerate the figure:

   ```python examples/plot_vehicle.py```

## Documentation

- `docs/CONVENTIONS.md` — reference frame, units, coordinate origin.
- `docs/DESIGN.md` — scope, alpha vs release split, error identifiers,
numerical tolerances.
- `docs/SCHEMA.md` — JSON data contract, field reference, serialization
rules.
- `DATA.md` — sources and notes for the canonical vehicle parameters.

## License

MIT. See `LICENSE`.

---

[GitHub profile](https://github.com/RobCut)
