@echo off
call venv\Scripts\activate
python -c "import segno, zeroconf" >nul 2>&1 || python -m pip install -q -r requirements.txt
if not defined PORT set PORT=5001
rem O.R.C.O. abre el navegador en /intro cuando ya esta escuchando (ORCO_ABRIR)
set ORCO_ABRIR=/intro
echo Iniciando O.R.C.O. (para detenerlo: Ctrl+C)...
python app.py
