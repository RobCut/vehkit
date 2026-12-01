"""Tests for the JSON loader."""

import pytest
from vehkit.loader import load
from vehkit.errors import InvalidJSONStructureError, UnsupportedSchemaVersionError


def test_load_valid_file():
    """Test loading a structurally valid JSON file."""
    data = load("tests/fixtures/minimal_valid.json")
    assert isinstance(data, dict)
    assert data["schema_version"] == "0.1"


def test_load_missing_file():
    """Test loading a file that does not exist."""
    with pytest.raises(InvalidJSONStructureError, match="File not found"):
        load("tests/fixtures/does_not_exist.json")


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
    # A minimal valid vehicle with an uppercase tyre parameter
    tyre_file.write_text('''{
        "schema_version": "0.1",
        "tyre": {
            "model": "MF61",
            "parameters": {
                "PCX1": 1.5
            }
        }
    }''')
    
    data = load(tyre_file)
    assert data["tyre"]["parameters"]["PCX1"] == 1.5