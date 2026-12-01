"""Smoke test: package imports and version is defined."""

import vehkit


def test_package_imports():
    assert vehkit.__version__ == "0.1.0a1"