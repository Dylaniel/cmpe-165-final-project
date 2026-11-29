"""Core modules for the Stock Portfolio Suggestion Engine.

The modules are pure Python: no Streamlit, no network calls, no AI API calls.
Design and interfaces: docs/SPEC.md section 10.

Modules:
    models       Shared types (enum, dataclasses, exception).
    validation   Parse and validate user input.
    data_loader  Load and check the committed CSV snapshot.
    analytics    Stock and portfolio calculations.
    allocation   Weights to integer cents and basis points.
    strategies   Strategy pattern for the three risk profiles.
"""
