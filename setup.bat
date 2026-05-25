@echo off
py -3.13 -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
echo Venv creado y dependencias instaladas. Activa con: .\.venv\Scripts\Activate.ps1