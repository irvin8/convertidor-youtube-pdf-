@echo off
echo ========================================
echo   CONVERTIDOR DE YOUTUBE - INSTALACION
echo ========================================
echo.

REM Verificar si Python está instalado
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python no está instalado
    echo Por favor instala Python desde https://www.python.org/
    pause
    exit /b 1
)

echo [1/4] Python encontrado
echo.

REM Verificar si FFmpeg está instalado
ffmpeg -version >nul 2>&1
if %errorlevel% neq 0 (
    echo ADVERTENCIA: FFmpeg no está instalado
    echo La conversión de formatos no funcionará sin FFmpeg
    echo Instala FFmpeg desde: https://ffmpeg.org/download.html
    echo O usa Chocolatey: choco install ffmpeg
    echo.
    pause
)

echo [2/4] Creando entorno virtual...
python -m venv venv
if %errorlevel% neq 0 (
    echo ERROR: No se pudo crear el entorno virtual
    pause
    exit /b 1
)

echo [3/4] Activando entorno virtual...
call venv\Scripts\activate.bat

echo [4/4] Instalando dependencias...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: No se pudieron instalar las dependencias
    pause
    exit /b 1
)

echo.
echo ========================================
echo   INSTALACION COMPLETADA
echo ========================================
echo.
echo Para iniciar el servidor, ejecuta: start.bat
echo.
pause
