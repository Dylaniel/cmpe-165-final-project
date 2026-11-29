"""Smoke tests: every module imports, and the shared enum has the right shape.

These tests run in the skeleton and must pass.
"""

import importlib

import pytest

MODULES = [
    "portfolio",
    "portfolio.models",
    "portfolio.validation",
    "portfolio.data_loader",
    "portfolio.analytics",
    "portfolio.allocation",
    "portfolio.strategies",
    "app",
]


@pytest.mark.parametrize("module_name", MODULES)
def test_module_imports(module_name):
    """Each portfolio module and the Streamlit app import without error."""
    importlib.import_module(module_name)


def test_risk_profile_has_exactly_three_members():
    """RiskProfile has exactly Conservative, Balanced and Growth (FR-2)."""
    from portfolio.models import RiskProfile

    assert len(RiskProfile) == 3
    assert {member.name for member in RiskProfile} == {"CONSERVATIVE", "BALANCED", "GROWTH"}
