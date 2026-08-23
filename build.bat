@echo off
echo ============================================
echo   Building Folder Stacks for Windows
echo ============================================
echo.

REM Step 1: Install dependencies
echo [1/3] Installing dependencies...
python -m pip install -r requirements.txt -r requirements-build.txt
if errorlevel 1 exit /b 1
echo.

REM Step 2: Build exe
echo [2/3] Building exe with PyInstaller...
python -m PyInstaller --noconfirm ^
    --onefile ^
    --windowed ^
    --name "FolderStacks" ^
    --icon "folder_stacks.ico" ^
    --add-data "folder_stacks.ico;." ^
    folder_stacks.py

if not exist "dist\FolderStacks.exe" (
    echo.
    echo   ERROR: PyInstaller build failed!
    pause
    exit /b 1
)

echo.
echo   EXE built: dist\FolderStacks.exe
echo.

REM Step 3: Build installer (optional, needs Inno Setup)
echo [3/3] Building installer with Inno Setup...

REM Try common Inno Setup locations
set ISCC=
if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" set ISCC=C:\Program Files (x86)\Inno Setup 6\ISCC.exe
if exist "C:\Program Files\Inno Setup 6\ISCC.exe" set ISCC=C:\Program Files\Inno Setup 6\ISCC.exe

if "%ISCC%"=="" (
    echo.
    echo   Inno Setup not found. Skipping installer.
    echo   Download from: https://jrsoftware.org/isdl.php
    echo   Then run: "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" installer.iss
    echo.
) else (
    "%ISCC%" installer.iss
    echo.
    if exist "installer_output\FolderStacks_Setup.exe" (
        echo   Installer built: installer_output\FolderStacks_Setup.exe
    ) else (
        echo   Installer build failed.
    )
)

echo.
echo ============================================
echo   BUILD COMPLETE
echo.
if exist "dist\FolderStacks.exe" echo   Portable EXE:  dist\FolderStacks.exe
if exist "installer_output\FolderStacks_Setup.exe" echo   Installer:     installer_output\FolderStacks_Setup.exe
echo ============================================
pause
