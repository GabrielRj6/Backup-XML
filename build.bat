@echo off
chcp 65001 >nul
echo ═══════════════════════════════════════════════════
echo         GERANDO EXECUTÁVEL - Backup XML
echo ═══════════════════════════════════════════════════
echo.

REM Verifica se o PyInstaller está instalado
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo Instalando PyInstaller...
    pip install pyinstaller
    echo.
)

REM Verifica se o Pillow está instalado (necessário para gerar ícone)
pip show Pillow >nul 2>&1
if errorlevel 1 (
    echo Instalando Pillow...
    pip install Pillow
    echo.
)

REM Gera o ícone se não existir
if not exist "backup_xml.ico" (
    echo Gerando ícone...
    python gerar_icone.py
    echo.
)

echo Gerando executável...
echo.

pyinstaller --noconfirm ^
    --onefile ^
    --windowed ^
    --name "Backup XML" ^
    --icon "backup_xml.ico" ^
    --add-data "backup_xml.ico;." ^
    --version-file "version_info.txt" ^
    backup_xml.py

echo.
if errorlevel 1 (
    echo ✗ ERRO ao gerar o executável!
    pause
    exit /b 1
)

echo ═══════════════════════════════════════════════════
echo  ✓ Executável gerado com sucesso!
echo  Localização: dist\Backup XML.exe
echo ═══════════════════════════════════════════════════
echo.
pause
