
# ⚡ INICIO RÁPIDO - Convertidor Profesional 2.0

## 🎯 YouTube + Documentos en 5 minutos

---

## 📋 INSTALACIÓN AUTOMÁTICA

### Windows
1. Ejecuta: `install.bat`
2. Ejecuta: `start.bat`
3. Abre: http://localhost:5000

### macOS/Linux
```bash
chmod +x install.sh start.sh
./install.sh
./start.sh
```
Abre: http://localhost:5000

---

## 🔧 INSTALACIÓN MANUAL

### 1️⃣ Instalar FFmpeg (Solo para YouTube)

**Windows:**
```bash
choco install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

**Linux:**
```bash
sudo apt install ffmpeg
```

### 2️⃣ Crear entorno virtual

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3️⃣ Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4️⃣ Iniciar servidor

```bash
python app.py
```

### 5️⃣ Abrir aplicación

Navegador: **http://localhost:5000**

---

## 🎨 CÓMO USAR

### Tab YouTube 🎥

1. **Pega la URL** del video de YouTube
2. **Selecciona el formato**:
   - 🎵 MP3 (solo audio)
   - 🎥 MP4 (video)
   - 🎧 M4A (audio AAC)
   - 📹 WebM (video web)
3. **Elige la calidad** (si es video)
4. **Haz clic en Descargar**
5. **Espera** a que se procese
6. **Descarga** tu archivo

### Tab Documentos 📄

1. **Sube tu archivo** (clic o drag & drop)
   - Formatos: PDF, Word, TXT, Imágenes
2. **Selecciona formato de salida**:
   - 📕 PDF
   - 📘 Word (.docx)
   - 📝 TXT
3. **Haz clic en Convertir Documento**
4. **Descarga** tu archivo convertido

---

## ✨ CONVERSIONES DISPONIBLES

- 📄 Word → PDF
- 📄 PDF → Word
- 📄 Word → TXT
- 📄 PDF → TXT
- 📄 TXT → PDF
- 📄 TXT → Word
- 🖼️ Imagen → PDF

---

## ⚠️ SOLUCIÓN RÁPIDA

### "FFmpeg not found"
→ Instala FFmpeg y reinicia terminal

### "Error al procesar el video"
→ Verifica la URL
→ Algunos videos están restringidos

### "Error al convertir documento"
→ Verifica que el archivo no esté protegido
→ Intenta con archivos más simples

### El servidor no inicia
→ Puerto 5000 ocupado (cámbialo en app.py)
→ Verifica que instalaste las dependencias

### La página no carga
→ Verifica que el servidor esté corriendo
→ Prueba: http://127.0.0.1:5000
→ Limpia caché: Ctrl+F5

---

## 📱 ACCESO MÓVIL

1. Conecta móvil y PC a la misma WiFi
2. Obtén IP de tu PC:
   - Windows: `ipconfig`
   - Mac/Linux: `ifconfig`
3. Abre en móvil: `http://TU_IP:5000`

Ejemplo: `http://192.168.1.15:5000`

---

## 💡 COMANDOS ÚTILES

**Detener servidor:**
```
Ctrl + C
```

**Actualizar dependencias:**
```bash
pip install -r requirements.txt --upgrade
```

**Verificar FFmpeg:**
```bash
ffmpeg -version
```

**Limpiar archivos:**
```bash
# Windows
rmdir /s downloads uploads

# Mac/Linux
rm -rf downloads uploads
```

---

## 🎯 URLs DE PRUEBA

- https://www.youtube.com/watch?v=dQw4w9WgXcQ
- https://youtu.be/dQw4w9WgXcQ
- https://www.youtube.com/shorts/dQw4w9WgXcQ

---

## 📝 NOTAS

⚠️ **Respeta los derechos de autor**  
Solo descarga contenido que tengas permiso de usar.

🕐 **Limpieza automática**  
Los archivos se eliminan después de 2 horas.

🔒 **Privacidad total**  
Todo se procesa localmente, sin servidores externos.

🌐 **Internet**  
- YouTube: Requiere conexión
- Documentos: Funciona offline

---

## 🎓 TIPS PROFESIONALES

💡 Arrastra archivos en el convertidor de documentos  
💡 Videos cortos se procesan más rápido  
💡 MP3 pesa menos que MP4  
💡 Ctrl+F5 recarga sin caché  
💡 PDF a Word mantiene el formato original

---

## 📚 MÁS AYUDA

- **Guía completa:** `PASOS-EJECUCION.md`
- **Documentación:** `README.md`

---

**¡Disfruta del Convertidor Profesional! 🎉**

```
╔══════════════════════════════════╗
║  🎥 YouTube  │  📄 Documentos   ║
║─────────────────────────────────║
║                                 ║
║    Convertidor Profesional      ║
║         Versión 2.0             ║
║                                 ║
╚══════════════════════════════════╝
```
