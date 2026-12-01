@echo off
REM ==========================================================================
REM  build_script.bat - Projeto Aplicado I (UniSENAI) - Schulz S.A. - AV 04
REM  Gera o executavel Schulz_Calibracao.exe a partir do 07_gerador_certificado.py
REM
REM  Como usar: de dois cliques neste arquivo (ou rode no terminal, dentro da
REM  pasta "Desafio 4"). Requisito: Python 3.10+ instalado e no PATH.
REM  Resultado: pasta dist\ com o .exe, a planilha de exemplo e a pasta resultados\
REM  O log completo do build fica em build_log.txt (evidencia de build).
REM ==========================================================================
cd /d "%~dp0"
echo Gerando o executavel... (pode levar alguns minutos)
call :build > build_log.txt 2>&1
type build_log.txt
if exist "dist\Schulz_Calibracao.exe" (
    echo.
    echo [OK] Executavel gerado: dist\Schulz_Calibracao.exe
) else (
    echo.
    echo [ERRO] O executavel nao foi gerado. Veja o arquivo build_log.txt
)
pause
exit /b

:build
echo ===== BUILD Schulz_Calibracao - %date% %time% =====
python --version
echo.
echo [1/4] Instalando dependencias (requirements.txt)...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
echo.
echo [2/4] Limpando builds anteriores...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist Schulz_Calibracao.spec del /q Schulz_Calibracao.spec
echo.
echo [3/4] Compilando com PyInstaller...
python -m PyInstaller --noconfirm --clean --onefile --windowed --name Schulz_Calibracao 07_gerador_certificado.py
echo.
echo [4/4] Montando a pasta de distribuicao...
copy /Y planilha_schulz.xlsx dist\
if not exist dist\resultados mkdir dist\resultados
echo ===== FIM DO BUILD - %date% %time% =====
exit /b
