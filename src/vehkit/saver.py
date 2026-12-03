"""JSON saver for vehkit vehicle models."""

import json
from pathlib import Path

from vehkit.models import Vehicle, to_dict
from vehkit.validator import validate_vehicle


def save(vehicle: Vehicle, filepath: str | Path) -> None:
    """Validate and save a Vehicle object to a JSON file."""
    validate_vehicle(vehicle)
    # Encode before opening: a failure must not leave a truncated file
    text = json.dumps(to_dict(vehicle), indent=2, allow_nan=False) + "\n"
    Path(filepath).write_text(text, encoding="utf-8")
