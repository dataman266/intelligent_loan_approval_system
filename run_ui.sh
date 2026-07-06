#!/bin/bash
# Startup script for Streamlit UI with new structure
cd "$(dirname "$0")"
streamlit run src/ui/streamlit_app.py
