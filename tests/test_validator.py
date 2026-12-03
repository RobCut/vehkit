"""Tests for semantic validation."""

import pytest
from vehkit.loader import load
from vehkit.errors import (
    ConflictingGeometryDefinitionError,
    UnsupportedAxleCountError,
    AxleOrderMismatchError,
    WheelOrderMismatchError,
)
from vehkit.errors import InvalidInertiaError
from vehkit.models import Vehicle, Geometry, LoadConfigurations, LoadConfiguration, Inertia


def test_conflicting_geometry_direct(tmp_path):
    """Test that direct geometry rejects wheelbase."""
    f = tmp_path / "conflict.json"
    f.write_text('''{
        "schema_version": "0.1",
        "geometry": {"method": "direct", "cg_height": 0.5, "wheelbase": 2.0},
        "axles": [{"id": "axle_1", "x": 1.0, "wheels": [{"id": "wheel_1", "y": 0.8, "loaded_radius": 0.3}]}],
        "load_configurations": {"reference": {"mass": 1000, "inertia": {}}}
    }''')
    with pytest.raises(ConflictingGeometryDefinitionError, match="geometry.wheelbase"):
        load(f)


def test_unsupported_axle_count(tmp_path):
    """Test that static_load_based rejects 3 axles."""
    f = tmp_path / "axles.json"
    f.write_text('''{
        "schema_version": "0.1",
        "geometry": {"method": "static_load_based", "cg_height": 0.5, "wheelbase": 2.5, "front_weight_distribution": 0.6},
        "axles": [
            {"id": "axle_1", "wheels": [{"id": "wheel_1", "y": 0.8, "loaded_radius": 0.3}]},
            {"id": "axle_2", "wheels": [{"id": "wheel_2", "y": 0.8, "loaded_radius": 0.3}]},
            {"id": "axle_3", "wheels": [{"id": "wheel_3", "y": 0.8, "loaded_radius": 0.3}]}
        ],
        "load_configurations": {"reference": {"mass": 1000, "inertia": {}}}
    }''')
    with pytest.raises(UnsupportedAxleCountError):
        load(f)


def test_axle_order_mismatch(tmp_path):
    """Test that axles out of order are rejected."""
    f = tmp_path / "order.json"
    f.write_text('''{
        "schema_version": "0.1",
        "geometry": {"method": "direct", "cg_height": 0.5},
        "axles": [
            {"id": "axle_1", "x": -1.0, "wheels": [{"id": "wheel_1", "y": 0.8, "loaded_radius": 0.3}]},
            {"id": "axle_2", "x": 1.0, "wheels": [{"id": "wheel_2", "y": 0.8, "loaded_radius": 0.3}]}
        ],
        "load_configurations": {"reference": {"mass": 1000, "inertia": {}}}
    }''')
    with pytest.raises(AxleOrderMismatchError):
        load(f)


def test_wheel_order_mismatch(tmp_path):
    """Test that wheels out of order are rejected."""
    f = tmp_path / "wheels.json"
    f.write_text('''{
        "schema_version": "0.1",
        "geometry": {"method": "direct", "cg_height": 0.5},
        "axles": [
            {"id": "axle_1", "x": 1.0, "wheels": [
                {"id": "wheel_1", "y": -0.8, "loaded_radius": 0.3},
                {"id": "wheel_2", "y": 0.8, "loaded_radius": 0.3}
            ]}
        ],
        "load_configurations": {"reference": {"mass": 1000, "inertia": {}}}
    }''')
    with pytest.raises(WheelOrderMismatchError):
        load(f)


def test_negative_inertia():
    """Test that a negative diagonal is rejected."""
    vehicle = Vehicle(
        schema_version="0.1",
        geometry=Geometry(method="direct", cg_height=0.5),
        axles=(),
        load_configurations=LoadConfigurations(
            reference=LoadConfiguration(mass=1000, inertia=Inertia(ixx=-10.0))
        )
    )
    with pytest.raises(InvalidInertiaError, match="cannot be negative"):
        from vehkit.validator import validate_inertia
        validate_inertia(vehicle.load_configurations.reference.inertia)

def test_triangle_inequality():
    """Test that triangle inequality violations are rejected."""
    # ixx + iyy < izz (e.g., 1 + 1 < 10)
    vehicle = Vehicle(
        schema_version="0.1",
        geometry=Geometry(method="direct", cg_height=0.5),
        axles=(),
        load_configurations=LoadConfigurations(
            reference=LoadConfiguration(mass=1000, inertia=Inertia(ixx=1.0, iyy=1.0, izz=10.0))
        )
    )
    with pytest.raises(InvalidInertiaError, match="Triangle inequality violated"):
        from vehkit.validator import validate_inertia
        validate_inertia(vehicle.load_configurations.reference.inertia)

def test_non_positive_semidefinite():
    """Test that non-PSD matrices are rejected."""
    # This matrix has eigenvalues 1, 1, -1 (not PSD)
    vehicle = Vehicle(
        schema_version="0.1",
        geometry=Geometry(method="direct", cg_height=0.5),
        axles=(),
        load_configurations=LoadConfigurations(
            reference=LoadConfiguration(
                mass=1000, 
                inertia=Inertia(ixx=1.0, iyy=1.0, izz=1.0, ixy=0.0, ixz=0.0, iyz=2.0)
            )
        )
    )
    with pytest.raises(InvalidInertiaError, match="not positive semidefinite"):
        from vehkit.validator import validate_inertia
        validate_inertia(vehicle.load_configurations.reference.inertia)