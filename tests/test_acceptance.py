"""Alpha criteria: canonical files, MATLAB reference, errors, round-trip."""

import copy
import json
import math
from pathlib import Path

import pytest

import vehkit
from vehkit import geometry, static_loads
from vehkit.errors import VehkitError

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures"
REF = json.loads((ROOT / "tests/reference/matlab_reference.json").read_text())
FUNCS = {
    "wheelbase": geometry.wheelbase,
    "cg_to_axles": geometry.cg_to_axles,
    "track_widths": geometry.track_widths,
    "wheel_centres": geometry.wheel_centres,
    "wheel_centres_strict": geometry.wheel_centres_strict,
    "static_axle_loads": static_loads.axles,
}


def approx(value):
    return pytest.approx(value, rel=1e-8, abs=1e-10)


def flat(value):
    if isinstance(value, (list, tuple)):
        return [x for item in value for x in flat(item)]
    return [value]


def write(tmp_path, data):
    path = tmp_path / "v.json"
    path.write_text(json.dumps(data))
    return path


def base(name="minimal_valid"):
    return json.loads((FIX / f"{name}.json").read_text())


@pytest.mark.parametrize("case", REF["cases"], ids=lambda c: c["input"])
def test_matlab_reference(case):
    path = ROOT / case["input"]
    if case["status"] != "ok":
        with pytest.raises(VehkitError) as err:
            vehkit.load(path)
        assert err.value.code == case["status"]
        return
    vehicle = vehkit.load(path)
    for name, func in FUNCS.items():
        expected = case[name]
        if expected["status"] == "ok":
            assert flat(func(vehicle)) == approx(flat(expected["value"])), name
        else:
            with pytest.raises(VehkitError) as err:
                func(vehicle)
            assert err.value.code == expected["status"], name


REFERENCE = ("load_configurations", "reference")
WHEEL = ("axles", 0, "wheels", 0)
DEL = object()
JS = "vehkit:invalidJSONStructure"
IP = "vehkit:invalidParameter"


@pytest.mark.parametrize("path, value, code", [
    ((*REFERENCE, "mass"), -5, IP),
    ((*REFERENCE, "mass"), None, IP),
    ((*REFERENCE, "mass"), "a", JS),
    ((*REFERENCE, "mass"), True, JS),
    ((*WHEEL, "loaded_radius"), DEL, JS),
    ((*WHEEL, "y"), None, IP),
    ((*WHEEL, "id"), "wheel_01", IP),
    (("axles", 1, "wheels", 0, "id"), "wheel_1", IP),
    (("axles", 0, "x"), DEL, JS),
    (("axles",), [], JS),
    (("geometry", "method"), "foo", IP),
    (("geometry", "cg_height"), -1, IP),
    (("geometry", "wheelbase"), None, "vehkit:conflictingGeometryDefinition"),
    (("foo",), 1, JS),
    (("schema_version",), DEL, JS),
    (("schema_version",), "abc", JS),
    (("schema_version",), "0.2", "vehkit:unsupportedSchemaVersion"),
    (("tyre",), {"model": "", "parameters": {}}, IP),
])
def test_invalid_input(tmp_path, path, value, code):
    data = base()
    node = data
    for key in path[:-1]:
        node = node[key]
    if value is DEL:
        del node[path[-1]]
    else:
        node[path[-1]] = value
    with pytest.raises(VehkitError) as err:
        vehkit.load(write(tmp_path, data))
    assert err.value.code == code


@pytest.mark.parametrize("key, value, code", [
    ("wheelbase", DEL, JS),
    ("front_weight_distribution", DEL, JS),
    ("front_weight_distribution", 0, IP),
    ("front_weight_distribution", 1, IP),
    ("front_weight_distribution", 60, IP),
])
def test_invalid_static_load_based(tmp_path, key, value, code):
    data = base("minimal_static_load")
    if value is DEL:
        del data["geometry"][key]
    else:
        data["geometry"][key] = value
    with pytest.raises(VehkitError) as err:
        vehkit.load(write(tmp_path, data))
    assert err.value.code == code


def test_methods_agree(tmp_path):
    direct = vehkit.load(ROOT / "data/road_car.json")
    data = json.loads((ROOT / "data/road_car.json").read_text())
    data["geometry"].update(method="static_load_based", wheelbase=2.65,
                            front_weight_distribution=1.59 / 2.65)
    for axle in data["axles"]:
        del axle["x"]
    derived = vehkit.load(write(tmp_path, data))
    for func in FUNCS.values():
        assert flat(func(derived)) == approx(flat(func(direct)))


@pytest.mark.parametrize("alternative, code", [
    ({"mass": 900, "cg_offset": [0, 0], "inertia": {}}, JS),
    ({"mass": 900, "cg_offset": [0, None, 0], "inertia": {}}, IP),
    ({"mass": -1, "cg_offset": [0, 0, 0], "inertia": {}}, IP),
    ({"mass": 900, "inertia": {}}, JS),
    ({"mass": 900, "cg_offset": [0, 0, -5], "inertia": {}}, IP),
    ({"mass": 900, "cg_offset": [0, 0, 0],
      "inertia": {"ixx": 1, "iyy": 1, "izz": 10}}, "vehkit:invalidInertia"),
])
def test_invalid_alternative(tmp_path, alternative, code):
    data = base()
    data["load_configurations"]["alternative"] = alternative
    with pytest.raises(VehkitError) as err:
        vehkit.load(write(tmp_path, data))
    assert err.value.code == code


def test_round_trip_keeps_absent_null_zero(tmp_path):
    data = base()
    data["geometry"]["cg_height"] = None
    data["load_configurations"]["reference"]["inertia"] = {"ixy": 0, "ixz": None}
    data["load_configurations"]["alternative"] = {
        "mass": 900, "cg_offset": [0.1, 0, 0], "inertia": {}}
    data["tyre"] = {"model": "MF61", "parameters": {"PCX1": 1.5, "x": [0, 1]}}
    data["aerodynamics"] = {"cd": 0.3, "cl": None}
    out = tmp_path / "out.json"
    vehkit.save(vehkit.load(write(tmp_path, data)), out)
    assert json.loads(out.read_text()) == data


def test_wheel_tie_break(tmp_path):
    data = base()
    wheels = data["axles"][0]["wheels"]
    wheels[0].update(id="wheel_10", y=0.75)
    wheels[1].update(id="wheel_9", y=0.75)
    with pytest.raises(VehkitError) as err:
        vehkit.load(write(tmp_path, data))
    assert err.value.code == "vehkit:wheelOrderMismatch"
    wheels.reverse()  # wheel_9, wheel_10: numeric order, not text order
    vehkit.load(write(tmp_path, data))


@pytest.mark.parametrize("name, path", [
    ("minimal_valid", ("geometry", "front_weight_distribution")),
    ("minimal_static_load", ("axles", 0, "x")),
])
def test_conflicting_fields(tmp_path, name, path):
    data = base(name)
    node = data
    for key in path[:-1]:
        node = node[key]
    node[path[-1]] = 0.5
    with pytest.raises(VehkitError) as err:
        vehkit.load(write(tmp_path, data))
    assert err.value.code == "vehkit:conflictingGeometryDefinition"


@pytest.mark.parametrize("saved", sorted((ROOT / "tests/reference/saved").glob("*.json")),
                         ids=lambda p: p.name)
def test_matlab_saved_files(saved):
    folder = ROOT / ("data" if saved.name.endswith("_car.json") else "tests/fixtures")
    assert vehkit.load(saved) == vehkit.load(folder / saved.name)