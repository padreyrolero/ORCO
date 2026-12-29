#!/bin/bash
set -e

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
if ! python -c "import segno, zeroconf" >/dev/null 2>&1; then
    echo "Instalando librerías nuevas..."
    python -m pip install -q -r requirements.txt || echo "⚠️ No se pudieron instalar (¿sin internet?). Los QR y el nombre orco.local no saldrán hasta entonces."
fi

# Arranca el servidor; O.R.C.O. abre el navegador en /intro cuando ya está escuchando (ORCO_ABRIR)
echo "Iniciando O.R.C.O. (para detenerlo: Ctrl+C)..."
echo ""
export ORCO_ABRIR="/intro"
exec python app.py
