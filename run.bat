@echo off
call venv\Scripts\activate
python -c "import segno" >nul 2>&1 || python -m pip install -q -r requirements.txt
if not defined PORT set PORT=5001
start http://127.0.0.1:%PORT%/intro
python app.py
