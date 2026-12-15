@echo off
echo === Instalando O.R.C.O. (Organizador Rolero de Campanas OSR) ===
echo === Creando entorno virtual ===

python -m venv venv
if errorlevel 1 (
    echo ERROR: No se pudo crear el entorno virtual
    pause
    exit /b 1
)

call venv\Scripts\activate

echo === Actualizando pip ===
python -m pip install --upgrade pip setuptools wheel

echo === Instalando dependencias ===
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Fallo instalando requirements
    pause
    exit /b 1
)

if /I "%1"=="--ia" (
    echo === Instalando el asistente con IA (opcional) ===
    python -m pip install -r requirements-ia.txt
) else (
    echo (El asistente con IA es opcional: install.bat --ia)
)

echo === Instalacion completada. Arranca O.R.C.O. con run.bat ===
echo Sin configurar nada arranca con el ejemplo de Aethelgard; para tus datos, copia .env.ejemplo como .env
pause