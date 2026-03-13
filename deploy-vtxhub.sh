#!/bin/bash

# 🚀 Script de despliegue para vtxhub
# Ejecutar como: bash deploy-vtxhub.sh

echo "🚀 Iniciando despliegue en vtxhub..."

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Función para imprimir mensajes
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Verificar si estamos en el directorio correcto
if [ ! -f "app.py" ]; then
    print_error "Ejecuta este script desde el directorio raíz del proyecto"
    exit 1
fi

print_status "Verificando requisitos del sistema..."

# Verificar Python
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 no está instalado"
    exit 1
fi

# Verificar pip
if ! command -v pip3 &> /dev/null; then
    print_error "pip3 no está instalado"
    exit 1
fi

print_status "Instalando dependencias del sistema..."

# Actualizar sistema
sudo apt update

# Instalar dependencias
sudo apt install -y python3-venv python3-pip ffmpeg libreoffice

print_status "Configurando entorno virtual..."

# Crear entorno virtual
python3 -m venv venv
source venv/bin/activate

print_status "Instalando dependencias de Python..."

# Instalar dependencias
pip install -r requirements.txt

print_status "Configurando directorios..."

# Crear directorios necesarios
mkdir -p downloads uploads logs

# Configurar permisos
chmod 755 downloads uploads logs

print_status "Configurando variables de entorno..."

# Copiar archivo de configuración si no existe
if [ ! -f ".env" ]; then
    cp .env.example .env
    print_warning "Revisa y configura el archivo .env con tus valores"
fi

print_status "Instalando Gunicorn..."

# Instalar gunicorn para producción
pip install gunicorn

print_status "Creando archivo de servicio systemd..."

# Crear archivo de servicio
sudo tee /etc/systemd/system/convertidor.service > /dev/null <<EOF
[Unit]
Description=Convertidor Profesional
After=network.target

[Service]
User=$USER
WorkingDirectory=$(pwd)
Environment="PATH=$(pwd)/venv/bin"
ExecStart=$(pwd)/venv/bin/gunicorn --bind 0.0.0.0:5000 --workers 4 app:app
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

print_status "Configurando Nginx (opcional)..."

# Instalar y configurar Nginx si no existe
if ! command -v nginx &> /dev/null; then
    sudo apt install -y nginx
fi

# Crear configuración de Nginx
sudo tee /etc/nginx/sites-available/convertidor > /dev/null <<EOF
server {
    listen 80;
    server_name _;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }

    location /downloads {
        alias $(pwd)/downloads;
        autoindex off;
    }

    location /uploads {
        alias $(pwd)/uploads;
        client_max_body_size 100M;
    }
}
EOF

# Habilitar sitio
sudo ln -sf /etc/nginx/sites-available/convertidor /etc/nginx/sites-enabled/

# Remover configuración por defecto
sudo rm -f /etc/nginx/sites-enabled/default

# Probar configuración de Nginx
sudo nginx -t

print_status "Iniciando servicios..."

# Recargar systemd
sudo systemctl daemon-reload

# Iniciar servicio
sudo systemctl start convertidor
sudo systemctl enable convertidor

# Reiniciar Nginx
sudo systemctl restart nginx

print_status "Verificando despliegue..."

# Esperar un momento
sleep 5

# Verificar que el servicio esté corriendo
if sudo systemctl is-active --quiet convertidor; then
    print_status "✅ Servicio iniciado correctamente"
else
    print_error "❌ Error al iniciar el servicio"
    print_status "Revisa los logs: sudo journalctl -u convertidor -f"
fi

# Verificar Nginx
if sudo systemctl is-active --quiet nginx; then
    print_status "✅ Nginx configurado correctamente"
else
    print_warning "⚠️  Nginx no está activo (puedes ignorar si no lo necesitas)"
fi

print_status "🎉 Despliegue completado!"
print_status ""
print_status "📋 Información importante:"
print_status "   - URL de la aplicación: http://tu-servidor-vtxhub"
print_status "   - Puerto: 5000"
print_status "   - Directorio de descargas: $(pwd)/downloads"
print_status "   - Directorio de uploads: $(pwd)/uploads"
print_status ""
print_status "🔧 Comandos útiles:"
print_status "   - Ver logs: sudo journalctl -u convertidor -f"
print_status "   - Reiniciar: sudo systemctl restart convertidor"
print_status "   - Detener: sudo systemctl stop convertidor"
print_status ""
print_status "🔒 Considera configurar SSL con Let's Encrypt:"
print_status "   sudo apt install certbot python3-certbot-nginx"
print_status "   sudo certbot --nginx -d tu-dominio"

print_status ""
print_status "¡Tu aplicación está lista en vtxhub! 🚀"