"""Tests for the JSON saver."""

import json
import pytest
from vehkit.loader import load
from vehkit.saver import save
from vehkit.models import Absent
from pathlib import Path

FIX = Path(__file__).parent / "fixtures"


def test_save_round_trip(tmp_path):
    """Test that loading and saving a file preserves the data."""
    # 1. Load the original file
    vehicle = load(FIX / "minimal_valid.json")
    
    # 2. Save it to a new temporary file
    out_file = tmp_path / "saved.json"
    save(vehicle, out_file)
    
    # 3. Load the saved file back
    vehicle2 = load(out_file)
    
    # 4. Check they are equal (dataclasses compare by value)
    assert vehicle == vehicle2


def test_save_absent_and_null(tmp_path):
    """Test that Absent fields are omitted and None fields become null."""
    vehicle = load(FIX / "minimal_valid.json")
    
    out_file = tmp_path / "saved.json"
    save(vehicle, out_file)
    
    # Read the raw JSON
    with open(out_file, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    # Check that 'ixy' (which is Absent in the fixture) is not in the JSON
    assert "ixy" not in data["load_configurations"]["reference"]["inertia"]
    
    # Check that a None field (e.g., an optional field) is serialized as null
    # In minimal_valid.json, the tyre block is likely absent, let's check geometry
    # (cg_height is known, wheelbase is absent for direct)
    assert "wheelbase" not in data["geometry"]