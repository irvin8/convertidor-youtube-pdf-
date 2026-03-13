# 🚀 Convertidor Profesional - Despliegue en vtxhub

## 📋 Requisitos Previos

- Cuenta activa en vtxhub
- Python 3.8+
- Acceso SSH al servidor vtxhub

## 📦 Instalación

### 1. Subir archivos al servidor
```bash
# Conectar por SSH a tu servidor vtxhub
ssh usuario@vtxhub-servidor

# Crear directorio del proyecto
mkdir convertidor-profesional
cd convertidor-profesional

# Subir archivos (usa scp, rsync, o el método que prefieras)
# Ejemplo con scp desde tu máquina local:
# scp -r /ruta/local/convertidor-profesional-2.0/* usuario@vtxhub-servidor:~/convertidor-profesional/
```

### 2. Instalar dependencias
```bash
# Instalar Python y pip si no están instalados
sudo apt update
sudo apt install python3 python3-pip python3-venv

# Crear entorno virtual
python3 -m venv venv
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

### 3. Configurar variables de entorno
```bash
# Copiar archivo de configuración
cp .env.example .env

# Editar configuración
nano .env
# Configurar SECRET_KEY y otras variables necesarias
```

## 🔧 Configuración del Servidor

### Instalar dependencias del sistema
```bash
# Para conversiones de documentos
sudo apt install libreoffice ffmpeg

# Para Python COM (si es necesario)
sudo apt install python3-comtypes
```

### Configurar Nginx (si usas reverse proxy)
```nginx
server {
    listen 80;
    server_name tu-dominio-vtxhub;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /downloads {
        alias /ruta/a/tu/proyecto/downloads;
        autoindex off;
    }
}
```

## 🚀 Despliegue

### Opción 1: Ejecutar directamente
```bash
# Activar entorno virtual
source venv/bin/activate

# Ejecutar aplicación
python app.py
```

### Opción 2: Usar Gunicorn (Recomendado para producción)
```bash
# Instalar gunicorn
pip install gunicorn

# Ejecutar con gunicorn
gunicorn --bind 0.0.0.0:5000 --workers 4 app:app
```

### Opción 3: Usar systemd (Servicio automático)
```bash
# Crear archivo de servicio
sudo nano /etc/systemd/system/convertidor.service
```

Contenido del archivo de servicio:
```ini
[Unit]
Description=Convertidor Profesional
After=network.target

[Service]
User=tu-usuario
WorkingDirectory=/ruta/a/tu/proyecto
Environment="PATH=/ruta/a/tu/proyecto/venv/bin"
ExecStart=/ruta/a/tu/proyecto/venv/bin/gunicorn --bind 0.0.0.0:5000 --workers 4 app:app
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
# Recargar systemd y iniciar servicio
sudo systemctl daemon-reload
sudo systemctl start convertidor
sudo systemctl enable convertidor
```

## 🔒 Seguridad

### 1. Configurar firewall
```bash
# Solo permitir puerto 80/443 y SSH
sudo ufw allow 80
sudo ufw allow 443
sudo ufw allow 22
sudo ufw --force enable
```

### 2. Configurar SSL (Let's Encrypt)
```bash
# Instalar certbot
sudo apt install certbot python3-certbot-nginx

# Obtener certificado
sudo certbot --nginx -d tu-dominio-vtxhub
```

### 3. Configurar límites de recursos
```bash
# Editar limits.conf
sudo nano /etc/security/limits.conf
# Agregar:
# * soft nofile 65536
# * hard nofile 65536
```

## 📊 Monitoreo

### Ver logs de la aplicación
```bash
# Si usas systemd
sudo journalctl -u convertidor -f

# Si ejecutas directamente
tail -f /ruta/a/logs/app.log
```

### Verificar estado del servicio
```bash
sudo systemctl status convertidor
```

## 🔄 Actualizaciones

### Actualizar código
```bash
# Detener servicio
sudo systemctl stop convertidor

# Actualizar archivos
git pull  # o subir nuevos archivos

# Actualizar dependencias
source venv/bin/activate
pip install -r requirements.txt

# Reiniciar servicio
sudo systemctl start convertidor
```

## 🌐 Acceso

Una vez desplegado, tu aplicación estará disponible en:
- **URL local:** `http://tu-servidor-vtxhub:5000`
- **Con Nginx:** `http://tu-dominio-vtxhub`
- **Con SSL:** `https://tu-dominio-vtxhub`

## 🆘 Solución de Problemas

### Error: "Address already in use"
```bash
# Ver qué proceso usa el puerto 5000
sudo lsof -i :5000
sudo kill -9 PID_DEL_PROCESO
```

### Error: "Permission denied"
```bash
# Ajustar permisos
sudo chown -R tu-usuario:tu-usuario /ruta/a/tu/proyecto
chmod -R 755 /ruta/a/tu/proyecto
```

### Error: "Module not found"
```bash
# Reinstalar dependencias
source venv/bin/activate
pip install --force-reinstall -r requirements.txt
```

## 📞 Soporte

Si tienes problemas con el despliegue en vtxhub:
1. Verifica los logs: `sudo journalctl -u convertidor -f`
2. Revisa la configuración de Nginx
3. Confirma que todas las dependencias estén instaladas
4. Verifica permisos de archivos y directorios

¡Tu aplicación estará disponible 24/7 en vtxhub! 🎉