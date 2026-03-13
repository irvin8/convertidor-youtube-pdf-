#!/bin/bash

echo "========================================"
echo "  CONVERTIDOR DE YOUTUBE - INSTALACION"
echo "========================================"
echo

# Verificar si Python está instalado
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python3 no está instalado"
    echo "Por favor instala Python desde https://www.python.org/"
    exit 1
fi

echo "[1/4] Python encontrado"
echo

# Verificar si FFmpeg está instalado
if ! command -v ffmpeg &> /dev/null; then
    echo "ADVERTENCIA: FFmpeg no está instalado"
    echo "La conversión de formatos no funcionará sin FFmpeg"
    echo
    echo "Instalación:"
    echo "  macOS: brew install ffmpeg"
    echo "  Ubuntu/Debian: sudo apt install ffmpeg"
    echo "  Fedora: sudo dnf install ffmpeg"
    echo
    read -p "Presiona Enter para continuar..."
fi

echo "[2/4] Creando entorno virtual..."
python3 -m venv venv

echo "[3/4] Activando entorno virtual..."
source venv/bin/activate

echo "[4/4] Instalando dependencias..."
pip install -r requirements.txt

echo
echo "========================================"
echo "  INSTALACION COMPLETADA"
echo "========================================"
echo
echo "Para iniciar el servidor, ejecuta: ./start.sh"
echo

# Hacer ejecutable el script de inicio
chmod +x start.sh
