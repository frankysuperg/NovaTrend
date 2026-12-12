@echo off
setlocal
 title NovaTrend
pushd "%~dp0"
if errorlevel 1 goto folder_error
set "UV_PROJECT_ENVIRONMENT=%CD%\.venv"
set "NOVATREND_UV=uv"
where uv >nul 2>&1
if not errorlevel 1 goto uv_ready
if exist "%USERPROFILE%\.local\bin\uv.exe" (
    set "NOVATREND_UV=%USERPROFILE%\.local\bin\uv.exe"
    goto uv_ready
)
echo No se encontro uv. Instala uv y vuelve a abrir este archivo.
goto failed
:uv_ready
if not exist "pyproject.toml" (
    echo No se encontro pyproject.toml. Conserva este archivo en la carpeta del proyecto.
    goto failed
)
if not exist "glazedco\api\app.py" (
    echo No se encontro la aplicacion de NovaTrend.
    goto failed
)
if /i "%~1"=="--check" goto check
 echo.
 echo Iniciando NovaTrend...
 echo Abre http://127.0.0.1:8000 en tu navegador cuando el servidor este listo.
 echo La primera ejecucion puede tardar mientras se preparan las dependencias.
 echo Deja esta ventana abierta. Para detener NovaTrend, pulsa Ctrl+C.
 echo.
"%NOVATREND_UV%" run --project "%CD%" uvicorn glazedco.api.app:app --host 127.0.0.1 --port 8000
set "NOVATREND_EXIT=%ERRORLEVEL%"
echo.
if not "%NOVATREND_EXIT%"=="0" echo No se pudo iniciar NovaTrend o el servidor se interrumpio. Revisa el mensaje anterior.
popd
pause
exit /b %NOVATREND_EXIT%
:check
"%NOVATREND_UV%" --version
if errorlevel 1 goto failed
echo Lanzador NovaTrend: rutas y uv disponibles. No se inicio el servidor.
popd
exit /b 0
:failed
popd
if /i "%~1"=="--check" exit /b 1
pause
exit /b 1
:folder_error
echo No se pudo abrir la carpeta de NovaTrend.
if /i "%~1"=="--check" exit /b 1
pause
exit /b 1