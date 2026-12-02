"""JSON saver for vehkit vehicle models."""

import json
from pathlib import Path
from typing import Union
from dataclasses import asdict

from vehkit.models import Vehicle, Absent
from vehkit.validator import validate_vehicle


def _clean_dict(data: dict) -> dict:
    """Recursively remove Absent.ABSENT values and omit None for non-nullable fields."""
    # Keys that must be omitted from the JSON if their value is None
    OMIT_NONE_KEYS = {"wheelbase", "front_weight_distribution", "x", "tyre", "aerodynamics", "alternative"}
    
    cleaned = {}
    for key, value in data.items():
        if isinstance(value, Absent):
            continue
        if value is None and key in OMIT_NONE_KEYS:
            continue
        elif isinstance(value, dict):
            cleaned[key] = _clean_dict(value)
        elif isinstance(value, list):
            cleaned[key] = [
                _clean_dict(item) if isinstance(item, dict) else item 
                for item in value
            ]
        else:
            cleaned[key] = value
    return cleaned


def save(vehicle: Vehicle, filepath: Union[str, Path]) -> None:
    """Validate and save a Vehicle object to a JSON file.
    
    Args:
        vehicle: The Vehicle dataclass to save.
        filepath: Path where the JSON file will be written.
    """
    # 1. Validate before saving (never save invalid data)
    validate_vehicle(vehicle)

    # 2. Convert dataclass to dictionary
    data = asdict(vehicle)

    # 3. Remove absent fields
    # Note: asdict converts Enum Absent.ABSENT into the Enum object itself.
    data = _clean_dict(data)

    # 4. Serialize to JSON
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, allow_nan=False)
        f.write("\n")  # Add final newline as per SCHEMA §9.7