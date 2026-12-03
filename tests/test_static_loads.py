"""Tests for static axle load calculations."""

import pytest
from vehkit.loader import load
from vehkit.errors import UnsupportedAxleCountError
from vehkit import static_loads
from pathlib import Path

FIX = Path(__file__).parent / "fixtures"


def test_static_loads_direct():
    """Test static axle loads with direct geometry."""
    vehicle = load(FIX / "minimal_valid.json")
    loads = static_loads.axles(vehicle)
    
    # Fixture: mass=1000 kg, x_front=1.3, x_rear=-1.3
    # W = 1000 * 9.80665 = 9806.65
    # F_front = F_rear = 9806.65 / 2 = 4903.325
    assert loads[0] == pytest.approx(4903.325)
    assert loads[1] == pytest.approx(4903.325)


def test_static_loads_sum_to_weight():
    """Test that axle loads sum to total vehicle weight."""
    vehicle = load(FIX / "minimal_valid.json")
    loads = static_loads.axles(vehicle)
    
    mass = vehicle.load_configurations.reference.mass
    total_weight = mass * 9.80665
    
    assert sum(loads) == pytest.approx(total_weight)


def test_static_loads_wrong_axle_count(tmp_path):
    """Test that vehicles with more than two axles are rejected."""
    f = tmp_path / "three_axles.json"
    f.write_text('''{
        "schema_version": "0.1",
        "geometry": {"method": "direct", "cg_height": 0.5},
        "axles": [
            {"id": "axle_1", "x": 1.5, "wheels": [{"id": "wheel_1", "y": 0.8, "loaded_radius": 0.3}]},
            {"id": "axle_2", "x": 0.0, "wheels": [{"id": "wheel_2", "y": 0.8, "loaded_radius": 0.3}]},
            {"id": "axle_3", "x": -1.5, "wheels": [{"id": "wheel_3", "y": 0.8, "loaded_radius": 0.3}]}
        ],
        "load_configurations": {"reference": {"mass": 1500, "inertia": {}}}
    }''')
    vehicle = load(f)
    
    with pytest.raises(UnsupportedAxleCountError, match="exactly 2 axles"):
        static_loads.axles(vehicle)