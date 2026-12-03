"""vehkit: vehicle parameters toolkit."""

from vehkit.loader import load
from vehkit.saver import save
from vehkit.validator import validate_vehicle as validate
from vehkit import geometry
from vehkit import static_loads
from vehkit.models import (
    Vehicle,
    Geometry,
    Axle,
    Wheel,
    LoadConfiguration,
    LoadConfigurations,
    Inertia,
    Tyre,
    Aerodynamics,
)

__version__ = "0.1.0a1"

__all__ = [
    "load",
    "save",
    "validate",
    "geometry",
    "static_loads",
    "Vehicle",
    "Geometry",
    "Axle",
    "Wheel",
    "LoadConfigurations",
    "LoadConfiguration",
    "Inertia",
    "Tyre",
    "Aerodynamics",
]