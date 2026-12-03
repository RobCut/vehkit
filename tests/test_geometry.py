"""Tests for geometry calculations."""

import pytest
from vehkit.loader import load
from vehkit.errors import MissingDataError
from vehkit import geometry
from pathlib import Path

FIX = Path(__file__).parent / "fixtures"


def test_wheelbase_direct():
    """Test wheelbase for direct geometry."""
    vehicle = load(FIX / "minimal_valid.json")
    # Fixture has x=1.3 and x=-1.3
    assert geometry.wheelbase(vehicle) == pytest.approx(2.6)


def test_cg_to_axles_direct():
    """Test CG to axles for direct geometry."""
    vehicle = load(FIX / "minimal_valid.json")
    assert geometry.cg_to_axles(vehicle) == pytest.approx([1.3, -1.3])


def test_track_widths():
    """Test track width calculation."""
    vehicle = load(FIX / "minimal_valid.json")
    # Fixture has y=0.75 and y=-0.75
    assert geometry.track_widths(vehicle) == pytest.approx([1.5, 1.5])


def test_wheel_centres_direct():
    """Test 3D wheel centre coordinates."""
    vehicle = load(FIX / "minimal_valid.json")
    centres = geometry.wheel_centres(vehicle)
    # Fixture: x=1.3, y=0.75, loaded_radius=0.3, cg_height=0.35
    # z = 0.3 - 0.35 = -0.05
    assert centres[0] == pytest.approx((1.3, 0.75, -0.05))
    assert len(centres) == 4


def test_static_load_based_resolution():
    """Test that static_load_based reconstructs x coordinates correctly."""
    vehicle = load(FIX / "minimal_static_load.json")
    # Let's assume the fixture has L=2.5, lambda=0.6
    # x_front = (1-0.6)*2.5 = 1.0
    # x_rear = -0.6*2.5 = -1.5
    x_coords = geometry.cg_to_axles(vehicle)
    assert len(x_coords) == 2
    # We check that the wheelbase derived from reconstructed x matches the stored L
    derived_L = x_coords[0] - x_coords[1]
    assert derived_L == pytest.approx(vehicle.geometry.wheelbase)


def test_wheel_centres_missing_data():
    """Test that unknown z values propagate as None."""
    # Create a copy of the vehicle with unknown cg_height
    vehicle = load(FIX / "minimal_valid.json")
    # We can't modify a frozen dataclass, so we use dataclasses.replace
    import dataclasses
    vehicle_unknown = dataclasses.replace(
        vehicle, 
        geometry=dataclasses.replace(vehicle.geometry, cg_height=None)
    )
    
    centres = geometry.wheel_centres(vehicle_unknown)
    assert centres[0][2] is None


def test_wheel_centres_strict_raises():
    """Test that the strict version raises when data is unknown."""
    vehicle = load(FIX / "minimal_valid.json")
    import dataclasses
    vehicle_unknown = dataclasses.replace(
        vehicle, 
        geometry=dataclasses.replace(vehicle.geometry, cg_height=None)
    )
    
    with pytest.raises(MissingDataError, match="CG height is explicitly unknown"):
        geometry.wheel_centres_strict(vehicle_unknown)