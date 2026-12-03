"""Structural and value checks on the plain-dict form of a vehicle (SCHEMA §8)."""
import math
import re

from vehkit.errors import (
    ConflictingGeometryDefinitionError as Conflict,
    InvalidJSONStructureError as Structure,
    InvalidParameterError as Parameter,
)

ID_RE = re.compile(r"[a-z]+(?:_[a-z]+)*_[1-9][0-9]*")
INERTIA = ("ixx", "iyy", "izz", "ixy", "ixz", "iyz")
AERO = ("cd", "cl", "reference_area")


def _obj(value, path, required=(), optional=()):
    if not isinstance(value, dict):
        raise Structure(f"'{path}' must be an object.")
    if missing := set(required) - value.keys():
        raise Structure(f"'{path}': missing {sorted(missing)}.")
    if unknown := value.keys() - set(required) - set(optional):
        raise Structure(f"'{path}': unrecognized {sorted(unknown)}.")


def _num(value, path, nullable=False, positive=False):
    if value is None:
        if nullable:
            return
        raise Parameter(f"'{path}' cannot be null.")
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise Structure(f"'{path}' must be a number.")
    if not math.isfinite(value) or (positive and value <= 0):
        raise Parameter(f"'{path}' has an invalid value: {value}.")


def _str(value, path):
    if not isinstance(value, str):
        raise Structure(f"'{path}' must be a string.")
    if not value:
        raise Parameter(f"'{path}' cannot be empty.")


def _items(value, path):
    if not isinstance(value, (list, tuple)) or not value:
        raise Structure(f"'{path}' must be a non-empty array.")
    return value


def _id(value, seen):
    _str(value, "id")
    if not ID_RE.fullmatch(value) or value in seen:
        raise Parameter(f"Invalid or duplicate id: '{value}'.")
    seen.add(value)


def _tyre_values(value, from_json):
    if isinstance(value, dict):
        for v in value.values():
            _tyre_values(v, from_json)
    elif isinstance(value, (list, tuple)):
        for v in value:
            _tyre_values(v, from_json)
    elif value is None:
        raise (Structure if from_json else Parameter)("Null value inside tyre.parameters is not allowed.")
    elif isinstance(value, float) and not math.isfinite(value):
        raise Parameter("Non-finite value in tyre.parameters.")


def _load_config(cfg, path, alternative=False):
    required = ("mass", "inertia") + (("cg_offset",) if alternative else ())
    _obj(cfg, path, required)
    _num(cfg["mass"], f"{path}.mass", positive=True)
    _obj(cfg["inertia"], f"{path}.inertia", optional=INERTIA)
    for key, value in cfg["inertia"].items():
        _num(value, f"{path}.inertia.{key}", nullable=True)
    if alternative:
        offset = _items(cfg["cg_offset"], f"{path}.cg_offset")
        if len(offset) != 3:
            raise Structure("cg_offset must have 3 components.")
        for value in offset:
            _num(value, f"{path}.cg_offset")


def check(data, from_json=False):
    """Raise on the first violation of the data contract."""
    _obj(data, "root",
         ("schema_version", "geometry", "axles", "load_configurations"),
         ("tyre", "aerodynamics"))

    geom = data["geometry"]
    _obj(geom, "geometry", ("method", "cg_height"),
         ("wheelbase", "front_weight_distribution"))
    method = geom["method"]
    _str(method, "geometry.method")
    if method not in ("direct", "static_load_based"):
        raise Parameter(f"Unknown geometry method: '{method}'.")
    direct = method == "direct"
    _num(geom["cg_height"], "geometry.cg_height", nullable=True, positive=True)
    for key in ("wheelbase", "front_weight_distribution"):
        if direct and key in geom:
            raise Conflict(f"'geometry.{key}' is forbidden with 'direct'.")
        if not direct:
            if key not in geom:
                raise Structure(f"'geometry.{key}' is required.")
            _num(geom[key], f"geometry.{key}", positive=True)
    if not direct and geom["front_weight_distribution"] >= 1:
        raise Parameter("front_weight_distribution must be in (0, 1).")

    axle_ids, wheel_ids = set(), set()
    for axle in _items(data["axles"], "axles"):
        _obj(axle, "axles[]", ("id", "wheels"), ("x",))
        _id(axle["id"], axle_ids)
        if direct:
            if "x" not in axle:
                raise Structure("'axles[].x' is required with 'direct'.")
            _num(axle["x"], "axles[].x")
        elif "x" in axle:
            raise Conflict("'axles[].x' is forbidden with 'static_load_based'.")
        for wheel in _items(axle["wheels"], "wheels"):
            _obj(wheel, "wheels[]", ("id", "y", "loaded_radius"))
            _id(wheel["id"], wheel_ids)
            _num(wheel["y"], "wheels[].y")
            _num(wheel["loaded_radius"], "loaded_radius", nullable=True, positive=True)

    configs = data["load_configurations"]
    _obj(configs, "load_configurations", ("reference",), ("alternative",))
    _load_config(configs["reference"], "reference")
    if "alternative" in configs:
        _load_config(configs["alternative"], "alternative", alternative=True)
        h = geom["cg_height"]
        if h is not None and h + configs["alternative"]["cg_offset"][2] <= 0:
            raise Parameter("Alternative CG height must be positive.")

    if "tyre" in data:
        tyre = data["tyre"]
        _obj(tyre, "tyre", ("model", "parameters"))
        _str(tyre["model"], "tyre.model")
        if not isinstance(tyre["parameters"], dict):
            raise Structure("'tyre.parameters' must be an object.")
        _tyre_values(tyre["parameters"], from_json)

    if "aerodynamics" in data:
        _obj(data["aerodynamics"], "aerodynamics", optional=AERO)
