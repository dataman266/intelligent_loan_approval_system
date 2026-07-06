#!/bin/bash
# Startup script for Bank Loan API with new structure
cd "$(dirname "$0")"
python -m uvicorn src.api.app:app --host 0.0.0.0 --port 8000 --reload
