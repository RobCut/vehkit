"""JSON loader for vehkit vehicle models."""

import json
import math
import re
from pathlib import Path
from typing import Union, Any

from vehkit.errors import (
    InvalidJSONStructureError,
    UnsupportedSchemaVersionError,
)
from vehkit.models import (
    Vehicle,
    Geometry,
    Axle,
    Wheel,
    LoadConfigurations,
    LoadConfiguration,
    Inertia,
    Tyre,
    Aerodynamics,
    Absent,
)
from vehkit import schema
from vehkit.validator import validate_vehicle

SUPPORTED_SCHEMA_VERSION = "0.1"
VERSION_PATTERN = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")

# Regex for standard keys (lowercase, digits, underscores)
STANDARD_KEY_PATTERN = re.compile(r"^[a-z][a-z0-9_]*$")
# Regex for tyre parameter keys (allows uppercase)
TYRE_KEY_PATTERN = re.compile(r"^[A-Za-z][A-Za-z0-9_]*$")


def _reject_duplicates(pairs: list[tuple[str, Any]]) -> dict:
    """Hook to detect and reject duplicate keys during JSON parsing."""
    d = {}
    for k, v in pairs:
        if k in d:
            raise InvalidJSONStructureError(f"Duplicate key detected: '{k}'")
        d[k] = v
    return d


def _reject_non_finite(s: str) -> None:
    """Hook to reject NaN, Infinity, and -Infinity during JSON parsing."""
    raise InvalidJSONStructureError(f"Forbidden non-finite token: '{s}'")


def _validate_keys(data: Any, current_path: str = "") -> None:
    """Recursively validate key names according to the schema rules."""
    if isinstance(data, dict):
        for key, value in data.items():
            new_path = f"{current_path}.{key}" if current_path else key
            
            if f"{current_path}.".startswith("tyre.parameters."):
                if not TYRE_KEY_PATTERN.match(key):
                    raise InvalidJSONStructureError(
                        f"Invalid tyre parameter key: '{key}'. Must match {TYRE_KEY_PATTERN.pattern}"
                    )
            else:
                if not STANDARD_KEY_PATTERN.match(key):
                    raise InvalidJSONStructureError(
                        f"Invalid key name: '{key}'. Must match {STANDARD_KEY_PATTERN.pattern}"
                    )
            
            _validate_keys(value, new_path)
            
    elif isinstance(data, list):
        for item in data:
            _validate_keys(item, current_path)


def _build_vehicle(data: dict) -> Vehicle:
    """Convert the raw dictionary into dataclasses."""
    
    # 1. Geometry
    geom_data = data["geometry"]
    geometry = Geometry(
        method=geom_data["method"],
        cg_height=geom_data.get("cg_height"),
        wheelbase=geom_data.get("wheelbase"),
        front_weight_distribution=geom_data.get("front_weight_distribution"),
    )

    # 2. Axles
    axles_list = []
    for ax_data in data["axles"]:
        wheels_list = []
        for w_data in ax_data["wheels"]:
            wheels_list.append(Wheel(
                id=w_data["id"],
                y=w_data["y"],
                loaded_radius=w_data.get("loaded_radius")
            ))
        axles_list.append(Axle(
            id=ax_data["id"],
            wheels=tuple(wheels_list),
            x=ax_data.get("x")
        ))

    # 3. Load Configurations
    def _build_load_config(cfg_data: dict) -> LoadConfiguration:
        inert_data = cfg_data["inertia"]
        inertia = Inertia(
            ixx=inert_data.get("ixx", Absent.ABSENT),
            iyy=inert_data.get("iyy", Absent.ABSENT),
            izz=inert_data.get("izz", Absent.ABSENT),
            ixy=inert_data.get("ixy", Absent.ABSENT),
            ixz=inert_data.get("ixz", Absent.ABSENT),
            iyz=inert_data.get("iyz", Absent.ABSENT),
        )
        
        cg_off = cfg_data.get("cg_offset")
        cg_offset_tuple = tuple(cg_off) if cg_off is not None else None
        
        return LoadConfiguration(
            mass=cfg_data["mass"],
            inertia=inertia,
            cg_offset=cg_offset_tuple
        )

    lc_data = data["load_configurations"]
    alt_data = lc_data.get("alternative")
    load_configurations = LoadConfigurations(
        reference=_build_load_config(lc_data["reference"]),
        alternative=_build_load_config(alt_data) if alt_data is not None else None
    )

    # 4. Tyre
    tyre = None
    tyre_data = data.get("tyre")
    if tyre_data is not None:
        tyre = Tyre(
            model=tyre_data["model"],
            parameters=tyre_data["parameters"]
        )

    # 5. Aerodynamics
    aero = None
    aero_data = data.get("aerodynamics")
    if aero_data is not None:
        aero = Aerodynamics(
            cd=aero_data.get("cd", Absent.ABSENT),
            cl=aero_data.get("cl", Absent.ABSENT),
            reference_area=aero_data.get("reference_area", Absent.ABSENT),
        )

    return Vehicle(
        schema_version=data["schema_version"],
        geometry=geometry,
        axles=tuple(axles_list),
        load_configurations=load_configurations,
        tyre=tyre,
        aerodynamics=aero
    )


def _normalize_collections(data: dict) -> None:
    """Wrap a single axle or wheel object into a list (SCHEMA §4.3)."""
    if isinstance(data.get("axles"), dict):
        data["axles"] = [data["axles"]]
    axles = data.get("axles")
    for axle in axles if isinstance(axles, list) else []:
        if isinstance(axle, dict) and isinstance(axle.get("wheels"), dict):
            axle["wheels"] = [axle["wheels"]]


def load(filepath: Union[str, Path]) -> Vehicle:
    """Load a vehicle JSON file, validate structure, and return a Vehicle object."""
    # 1. Read the file with strict JSON parsing rules
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            text = f.read()
            
        stripped = text.lstrip('\ufeff \t\n\r')
        if not stripped.startswith("{"):
            raise InvalidJSONStructureError("JSON root must start with an object '{'.")
            
        data = json.loads(
            text,
            object_pairs_hook=_reject_duplicates,
            parse_constant=_reject_non_finite
        )
        
    except json.JSONDecodeError as e:
        raise InvalidJSONStructureError(f"Invalid JSON syntax: {e}") from e
    except UnicodeDecodeError as e:
        raise InvalidJSONStructureError(f"File is not valid UTF-8: {e}") from e

    # 2. Validate root
    if not isinstance(data, dict):
        raise InvalidJSONStructureError("JSON root must be an object.")

    # 3. Validate keys
    _validate_keys(data)

    # 4. Validate schema_version
    if "schema_version" not in data:
        raise InvalidJSONStructureError("Missing mandatory field: 'schema_version'.")
    
    version = data["schema_version"]
    if not isinstance(version, str) or not VERSION_PATTERN.fullmatch(version):
        raise InvalidJSONStructureError("'schema_version' must be a 'MAJOR.MINOR' string.")

    if version != SUPPORTED_SCHEMA_VERSION:
        raise UnsupportedSchemaVersionError(
            f"Schema version '{version}' is not supported. Expected '{SUPPORTED_SCHEMA_VERSION}'."
        )

    # 5. Normalize single-object collections, check the contract, build
    _normalize_collections(data)
    schema.check(data, from_json=True)
    vehicle = _build_vehicle(data)

    # 6. Semantic validation
    validate_vehicle(vehicle)

    return vehicle