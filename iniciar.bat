@echo off
echo ========================================
echo   CONVERTIDOR PROFESIONAL - INICIO
echo ========================================
echo.
echo Iniciando servidor...
echo.
echo Accede a: http://localhost:5000
echo.
echo Presiona Ctrl+C para detener
echo ========================================
echo.

REM Activar entorno virtual
call venv\Scripts\activate.bat

REM Iniciar servidor
python app.py

pause