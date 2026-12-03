"""Tests for the JSON loader."""

import pytest
from vehkit.loader import load
from vehkit.errors import InvalidJSONStructureError, UnsupportedSchemaVersionError, InvalidParameterError
from vehkit.models import Vehicle
from pathlib import Path

FIX = Path(__file__).parent / "fixtures"


def test_load_valid_file():
    """Test loading a structurally valid JSON file."""
    vehicle = load(FIX / "minimal_valid.json")
    assert isinstance(vehicle, Vehicle)
    assert vehicle.schema_version == "0.1"


def test_load_missing_file():
    """Test loading a file that does not exist."""
    with pytest.raises(FileNotFoundError):
        load(FIX / "does_not_exist.json")


def test_load_invalid_syntax(tmp_path):
    """Test loading a file with invalid JSON syntax."""
    bad_file = tmp_path / "bad.json"
    bad_file.write_text("{ invalid json }")
    
    with pytest.raises(InvalidJSONStructureError, match="Invalid JSON syntax"):
        load(bad_file)


def test_load_duplicate_keys(tmp_path):
    """Test that duplicate keys are rejected."""
    dup_file = tmp_path / "dup.json"
    dup_file.write_text('{"schema_version": "0.1", "schema_version": "0.1"}')
    
    with pytest.raises(InvalidJSONStructureError, match="Duplicate key detected"):
        load(dup_file)


def test_load_forbidden_token(tmp_path):
    """Test that NaN and Infinity are rejected."""
    nan_file = tmp_path / "nan.json"
    nan_file.write_text('{"schema_version": "0.1", "test": NaN}')
    
    with pytest.raises(InvalidJSONStructureError, match="Forbidden non-finite token"):
        load(nan_file)


def test_load_invalid_key_name(tmp_path):
    """Test that invalid key names are rejected."""
    key_file = tmp_path / "key.json"
    key_file.write_text('{"schema_version": "0.1", "Bad-Key": 1}')
    
    with pytest.raises(InvalidJSONStructureError, match="Invalid key name: 'Bad-Key'"):
        load(key_file)


def test_load_valid_tyre_key(tmp_path):
    """Test that uppercase keys inside tyre.parameters are allowed."""
    tyre_file = tmp_path / "tyre.json"
    tyre_file.write_text('''{
        "schema_version": "0.1",
        "geometry": {"method": "direct", "cg_height": 0.5},
        "axles": [{"id": "axle_1", "x": 1.0, "wheels": [{"id": "wheel_1", "y": 0.8, "loaded_radius": 0.3}]}],
        "load_configurations": {"reference": {"mass": 1000, "inertia": {}}},
        "tyre": {
            "model": "MF61",
            "parameters": {"PCX1": 1.5}
        }
    }''')
    
    vehicle = load(tyre_file)
    assert vehicle.tyre is not None
    assert vehicle.tyre.model == "MF61"
    assert vehicle.tyre.parameters["PCX1"] == 1.5


def test_load_tyre_with_null(tmp_path):
    """Test that a null value inside tyre.parameters is rejected."""
    tyre_file = tmp_path / "tyre.json"
    tyre_file.write_text('''{
        "schema_version": "0.1",
        "geometry": {"method": "direct", "cg_height": 0.5},
        "axles": [{"id": "axle_1", "x": 1.0, "wheels": [{"id": "wheel_1", "y": 0.8, "loaded_radius": 0.3}]}],
        "load_configurations": {"reference": {"mass": 1000, "inertia": {}}},
        "tyre": {
            "model": "MF61",
            "parameters": {"PCX1": null}
        }
    }''')
    
    with pytest.raises(InvalidJSONStructureError, match="Null value inside tyre.parameters"):
        load(tyre_file)