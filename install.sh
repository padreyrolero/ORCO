#!/bin/bash
set -e

echo "--- Instalando O.R.C.O. (Organizador Rolero de Campañas OSR) ---"

# Check if python3 is installed
if ! command -v python3 >/dev/null 2>&1; then
    echo "❌ Error: Python 3 no encontrado. Por favor instálalo antes de continuar."
    exit 1
fi

# Create env if it does not exist or reuse it if it does
if [ ! -d "venv" ]; then
    echo "1. Creando entorno virtual (venv)..."
    python3 -m venv venv
else
    echo "1. El entorno virtual ya existe. Se reutiliza."
fi

echo "2. Activando entorno..."
source venv/bin/activate

echo "3. Actualizando pip e instalando librerías..."
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements.txt

if [ "$1" = "--ia" ]; then                                    # asistente con IA: opcional (necesita Ollama aparte)
    echo "4. Instalando el asistente con IA (requirements-ia.txt)..."
    python -m pip install -r requirements-ia.txt
else
    echo "   (El asistente con IA es opcional: ./install.sh --ia)"
fi

echo ""
echo "--- ✅ Instalación completada ---"
echo "Para iniciar O.R.C.O., ejecuta: ./run.sh"
echo "Sin configurar nada arranca con el ejemplo de Aethelgard; para usar tus datos, copia .env.ejemplo como .env."
