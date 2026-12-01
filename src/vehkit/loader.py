"""JSON loader for vehkit vehicle models."""

import json
import math
import re
from pathlib import Path
from typing import Union, Any

from vehkit.errors import InvalidJSONStructureError, UnsupportedSchemaVersionError

SUPPORTED_SCHEMA_VERSION = "0.1"

# Regex for standard keys (lowercase, digits, underscores)
STANDARD_KEY_PATTERN = re.compile(r"^[a-z][a-z0-9_]*$")
# Regex for tyre parameter keys (allows uppercase)
TYRE_KEY_PATTERN = re.compile(r"^[A-Za-z][A-Za-z0-9_]*$")


def _reject_duplicates(pairs: list[tuple[str, Any]]) -> dict:
    """Hook to detect and reject duplicate keys during JSON parsing."""
    d = {}
    for k, v in pairs:
        if k in d:
            raise InvalidJSONStructureError(f"Duplicate key detected: '{k}'")
        d[k] = v
    return d


def _reject_non_finite(s: str) -> None:
    """Hook to reject NaN, Infinity, and -Infinity during JSON parsing."""
    raise InvalidJSONStructureError(f"Forbidden non-finite token: '{s}'")


def _validate_keys(data: Any, current_path: str = "") -> None:
    """Recursively validate key names according to the schema rules."""
    if isinstance(data, dict):
        for key, value in data.items():
            new_path = f"{current_path}.{key}" if current_path else key
            
            # Determine if we are inside the special tyre.parameters block
            if current_path == "tyre.parameters":
                if not TYRE_KEY_PATTERN.match(key):
                    raise InvalidJSONStructureError(
                        f"Invalid tyre parameter key: '{key}'. Must match {TYRE_KEY_PATTERN.pattern}"
                    )
            else:
                if not STANDARD_KEY_PATTERN.match(key):
                    raise InvalidJSONStructureError(
                        f"Invalid key name: '{key}'. Must match {STANDARD_KEY_PATTERN.pattern}"
                    )
            
            # Recurse
            _validate_keys(value, new_path)
            
    elif isinstance(data, list):
        for item in data:
            _validate_keys(item, current_path)


def load(filepath: Union[str, Path]) -> dict:
    """Load a vehicle JSON file, validate basic structure, and return the dictionary.
    
    Args:
        filepath: Path to the JSON file.
        
    Returns:
        The parsed JSON dictionary.
        
    Raises:
        InvalidJSONStructureError: If the file cannot be read, JSON is invalid, 
            keys are invalid, or duplicates are found.
        UnsupportedSchemaVersionError: If schema_version is valid but not supported.
    """
    # 1. Read the file with strict JSON parsing rules
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            text = f.read()
            
        # Check first significant character
        stripped = text.lstrip('\ufeff \t\n\r')
        if not stripped.startswith("{"):
            raise InvalidJSONStructureError("JSON root must start with an object '{'.")
            
        # Parse with hooks
        data = json.loads(
            text,
            object_pairs_hook=_reject_duplicates,
            parse_constant=_reject_non_finite
        )
        
    except json.JSONDecodeError as e:
        raise InvalidJSONStructureError(f"Invalid JSON syntax: {e}") from e
    except FileNotFoundError as e:
        raise InvalidJSONStructureError(f"File not found: {filepath}") from e

    # 2. Validate root is a dictionary
    if not isinstance(data, dict):
        raise InvalidJSONStructureError("JSON root must be an object.")

    # 3. Validate keys recursively
    _validate_keys(data)

    # 4. Validate schema_version
    if "schema_version" not in data:
        raise InvalidJSONStructureError("Missing mandatory field: 'schema_version'.")
    
    version = data["schema_version"]
    if not isinstance(version, str):
        raise InvalidJSONStructureError("'schema_version' must be a string.")

    if version != SUPPORTED_SCHEMA_VERSION:
        raise UnsupportedSchemaVersionError(
            f"Schema version '{version}' is not supported. Expected '{SUPPORTED_SCHEMA_VERSION}'."
        )

    # TODO: Check tyre.parameters for None values and non-finite floats.
    # TODO: Convert dictionary to dataclasses.

    return data