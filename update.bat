@echo off
setlocal EnableExtensions
title AppHub Updater

echo.
echo  ==========================================
echo              APPHUB UPDATER
echo  ==========================================
echo.

set "APP_DIR=%~dp0"
set "VERSION_FILE=%APP_DIR%version.txt"
set "TEMP_DIR=%TEMP%\AppHub_Update"
set "INFO_FILE=%TEMP%\AppHub_Update_Info.txt"
set "ZIP_FILE=%TEMP_DIR%\AppHub-Windows.zip"
set "REPO_API=https://api.github.com/repos/nikmakno291-oss/AppHub/releases/latest"

if not exist "%VERSION_FILE%" (
    echo [ERROR] version.txt not found.
    echo Place update.bat beside AppHub.exe and version.txt.
    pause
    exit /b 1
)

set /p CURRENT_VERSION=<"%VERSION_FILE%"
echo Installed version: %CURRENT_VERSION%
echo Checking GitHub for updates...

if exist "%TEMP_DIR%" rmdir /s /q "%TEMP_DIR%"
mkdir "%TEMP_DIR%" >nul 2>&1

powershell -NoProfile -ExecutionPolicy Bypass -Command "$ErrorActionPreference='Stop'; try { $r=Invoke-RestMethod -Uri '%REPO_API%' -Headers @{ 'User-Agent'='AppHub-Updater' }; $a=$r.assets | Where-Object { $_.name -eq 'AppHub-Windows.zip' } | Select-Object -First 1; if (-not $a) { throw 'Release archive AppHub-Windows.zip was not found.' }; Set-Content -LiteralPath '%INFO_FILE%' -Value ($r.tag_name + '|' + $a.browser_download_url) -NoNewline -Encoding ASCII } catch { Write-Host ('GitHub check failed: ' + $_.Exception.Message); exit 1 }"
if errorlevel 1 (
    echo.
    echo [ERROR] Could not check updates.
    echo A published GitHub release is required.
    pause
    exit /b 1
)

for /f "tokens=1,2 delims=|" %%A in (%INFO_FILE%) do (
    set "LATEST_TAG=%%A"
    set "UPDATE_URL=%%B"
)
set "LATEST_VERSION=%LATEST_TAG:v=%"

echo Latest version: %LATEST_VERSION%
powershell -NoProfile -ExecutionPolicy Bypass -Command "try { if ([version]'%LATEST_VERSION%' -le [version]'%CURRENT_VERSION%') { exit 2 } else { exit 0 } } catch { exit 3 }"
if errorlevel 3 (
    echo [ERROR] Could not compare version numbers.
    pause
    exit /b 1
)
if errorlevel 2 (
    echo.
    echo AppHub is already up to date.
    pause
    exit /b 0
)

echo.
echo New version found. Downloading...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$ErrorActionPreference='Stop'; Invoke-WebRequest -Uri '%UPDATE_URL%' -OutFile '%ZIP_FILE%'"
if errorlevel 1 (
    echo [ERROR] Download failed.
    pause
    exit /b 1
)

echo Extracting update...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$ErrorActionPreference='Stop'; Expand-Archive -LiteralPath '%ZIP_FILE%' -DestinationPath '%TEMP_DIR%\Extracted' -Force"
if errorlevel 1 (
    echo [ERROR] Could not extract update archive.
    pause
    exit /b 1
)

set "SOURCE_DIR=%TEMP_DIR%\Extracted\AppHub"
if not exist "%SOURCE_DIR%\AppHub.exe" (
    echo [ERROR] AppHub.exe was not found in the release archive.
    echo Existing installation was not changed.
    pause
    exit /b 1
)

echo Closing AppHub if it is running...
taskkill /IM AppHub.exe /T /F >nul 2>&1

echo Copying updated files...
robocopy "%SOURCE_DIR%" "%APP_DIR%" /E /COPY:DAT /R:2 /W:1 /NFL /NDL /NJH /NJS >nul
if errorlevel 8 (
    echo [ERROR] File copy failed. Some files may need to be copied again.
    pause
    exit /b 1
)

echo.
echo ==========================================
echo Update complete: %LATEST_VERSION%
echo ==========================================
echo You can now start AppHub.exe.
rmdir /s /q "%TEMP_DIR%" >nul 2>&1
pause
exit /b 0
