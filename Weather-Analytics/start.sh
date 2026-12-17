#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
python3 -m pip install -r requirements.txt
cd backend
python3 -m uvicorn app:app --host 127.0.0.1 --port 8000
