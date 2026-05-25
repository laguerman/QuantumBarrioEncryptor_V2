#!/bin/bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
echo "Venv creado y dependencias instaladas. Activa con: source .venv/bin/activate"