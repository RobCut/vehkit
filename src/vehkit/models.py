"""Data models for vehkit.

This module defines the core immutable data structures (dataclasses)
used to represent a vehicle, its geometry, mass properties, and subsystems.
"""

from dataclasses import dataclass
from typing import Dict, Any
from enum import Enum

class Absent(Enum):
    """Sentinel value to distinguish an absent field from a JSON null (None)."""
    ABSENT = 'absent'


@dataclass(frozen=True)
class Wheel:
    """Represents a single wheel.

    Attributes:
        id: Unique identifier for the wheel (e.g., "wheel_1").
        y: Lateral coordinate in meters (positive to the left).
        loaded_radius: Vertical distance from wheel center to road surface
            under static load, in meters. None if unknown.
    """
    id: str
    y: float
    loaded_radius: float | None


@dataclass(frozen=True)
class Axle:
    """Represents an axle with its wheels.

    Attributes:
        id: Unique identifier for the axle (e.g., "axle_1").
        wheels: List of wheels attached to this axle.
        x: Longitudinal coordinate in meters (positive towards the front).
            Required for 'direct' geometry, absent (None) for 'static_load_based'.
    """
    id: str
    wheels: tuple[Wheel, ...]
    x: float | None = None


@dataclass(frozen=True)
class Inertia:
    """Moment of inertia tensor components in kg·m².

    Attributes:
        ixx: Diagonal component around x-axis.
        iyy: Diagonal component around y-axis.
        izz: Diagonal component around z-axis.
        ixy: Off-diagonal component.
        ixz: Off-diagonal component.
        iyz: Off-diagonal component.
    """
    ixx: float | None | Absent  = Absent.ABSENT
    iyy: float | None | Absent  = Absent.ABSENT
    izz: float | None | Absent  = Absent.ABSENT
    ixy: float | None | Absent  = Absent.ABSENT
    ixz: float | None | Absent  = Absent.ABSENT
    iyz: float | None | Absent  = Absent.ABSENT


@dataclass(frozen=True)
class LoadConfiguration:
    """Mass properties for a specific loading condition.

    Attributes:
        mass: Total mass in kg.
        inertia: Moment of inertia tensor referred to the CG.
        cg_offset: CG displacement from reference in meters (x, y, z).
            Only used for the 'alternative' configuration.
    """
    mass: float
    inertia: Inertia
    cg_offset: tuple[float, float, float] | None = None


@dataclass(frozen=True)
class Geometry:
    """Vehicle geometry and reference frame properties.

    Attributes:
        method: Either 'direct' or 'static_load_based'.
        cg_height: Height of the CG above the road in meters. None if unknown.
        wheelbase: Distance between first and last axle in meters.
            Required for 'static_load_based', derived for 'direct'.
        front_weight_distribution: Fraction of weight on front axle (0 < λ < 1).
            Required for 'static_load_based'.
    """
    method: str
    cg_height: float | None = None
    wheelbase: float | None = None
    front_weight_distribution: float | None = None


@dataclass(frozen=True)
class Aerodynamics:
    """Constant-coefficient aerodynamic properties.

    Attributes:
        cd: Drag coefficient.
        cl: Lift coefficient (negative for downforce).
        reference_area: Reference area in m².
    """
    cd: float | None | Absent  = Absent.ABSENT
    cl: float | None | Absent  = Absent.ABSENT
    reference_area: float | None | Absent  = Absent.ABSENT


@dataclass(frozen=True)
class Tyre:
    """Tyre model and parameters.

    Attributes:
        model: Non-empty string identifying the tyre model (e.g., "MF61").
        parameters: Dictionary of uninterpreted model-specific parameters.
    """
    model: str
    parameters: Dict[str, Any]


@dataclass(frozen=True)
class LoadConfigurations:
    """Container for reference and alternative load configurations.

    Attributes:
        reference: The primary load configuration.
        alternative: Optional alternative load configuration.
    """
    reference: LoadConfiguration
    alternative: LoadConfiguration | None = None


@dataclass(frozen=True)
class Vehicle:
    """Root vehicle definition.

    Attributes:
        schema_version: Version of the JSON schema (e.g., "0.1").
        geometry: Geometry definition and methods.
        axles: List of axles, ordered from front to rear.
        load_configurations: Mass and inertia properties.
        tyre: Optional tyre model and parameters.
        aerodynamics: Optional aerodynamic properties.
    """
    schema_version: str
    geometry: Geometry
    axles: tuple[Axle, ...]
    load_configurations: LoadConfigurations
    tyre: Tyre | None = None
    aerodynamics: Aerodynamics | None = None