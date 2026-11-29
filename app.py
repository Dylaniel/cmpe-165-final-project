"""Streamlit entry point (docs/SPEC.md section 10).

Placeholder page only. The real UI is task T6.1 in docs/TASKS.md.
Run with: streamlit run app.py
"""

from __future__ import annotations

import streamlit as st

TITLE = "Stock Portfolio Suggestion Engine"
DISCLAIMER = (
    "Educational only. This app does not give financial advice, "
    "execute trades, or guarantee returns."
)


def main() -> None:
    """Render the placeholder page: title, status line and disclaimer."""
    st.title(TITLE)
    st.write("Under construction.")
    st.caption(DISCLAIMER)


# Streamlit runs this file as __main__; importing it (for example in tests) renders nothing.
if __name__ == "__main__":
    main()
