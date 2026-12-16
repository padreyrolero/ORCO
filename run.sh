#!/bin/bash
set -e

URL="http://127.0.0.1:${PORT:-5001}/intro"

echo "--- Iniciando O.R.C.O. ---"

# Comprobate venv exists
if [ ! -d "venv" ]; then
    echo "❌ Error: entorno virtual no encontrado."
    echo "👉 Ejecuta primero: ./install.sh"
    exit 1
fi

# Activate venv
source venv/bin/activate

echo "✔ Entorno virtual activado"

# Librerías añadidas en versiones nuevas (tras un git pull): se instalan si faltan; sin internet se sigue igual
if ! python -c "import segno" >/dev/null 2>&1; then
    echo "Instalando librerías nuevas..."
    python -m pip install -q -r requirements.txt || echo "⚠️ No se pudieron instalar (¿sin internet?). Los QR para jugadores no saldrán hasta entonces."
fi

# Start Flask server in background
echo "Iniciando servidor Flask..."
python app.py &
FLASK_PID=$!

# Kill Flask on Ctrl+C
trap "kill $FLASK_PID 2>/dev/null; exit" INT TERM

# Wait to Flask
sleep 2

echo "Abriendo navegador en $URL..."

# Opem URL in default browser
if [[ "$OSTYPE" == "darwin"* ]]; then
    open "$URL"
elif command -v xdg-open >/dev/null 2>&1; then
    xdg-open "$URL" >/dev/null 2>&1 &
else
    echo "⚠️ No se pudo abrir el navegador automáticamente."
    echo "👉 Abre manualmente: $URL"
fi

echo ""
echo "Servidor en ejecución (PID $FLASK_PID)"
echo "Para detenerlo: Ctrl+C"

# Wait for Flask to finish
wait $FLASK_PID
