@echo off
setlocal
title Openscape
rem Gets the newest Openscape from GitHub and starts it. Keep this file anywhere, such as on the desktop.
rem The game lives in a folder of its own, %LOCALAPPDATA%\Openscape. Saved games are kept elsewhere and are never touched.
set "HOME_=%LOCALAPPDATA%\Openscape"
set "REPO=%HOME_%\repo"
set "URL=https://github.com/mefforts/openscape.git"
set "BRANCH=claude/optimistic-goodall-juxxge"
set "VER=4.8-stable"
set "EXE=%HOME_%\godot\Godot_v%VER%_win64.exe"
set "CON=%HOME_%\godot\Godot_v%VER%_win64_console.exe"
if not exist "%HOME_%" mkdir "%HOME_%"

where git >nul 2>nul
if errorlevel 1 (
  echo Git is not installed. Install it once with this command, then start this file again:
  echo.
  echo    winget install --id Git.Git -e
  echo.
  pause & exit /b 1
)

if not exist "%EXE%" (
  echo The game runs on Godot %VER%, which is not here yet.
  choice /m "Download it from Godot's own page on GitHub (about 80 MB)"
  if errorlevel 2 exit /b 1
  curl -L --fail -o "%HOME_%\godot.zip" "https://github.com/godotengine/godot/releases/download/%VER%/Godot_v%VER%_win64.exe.zip" || goto :nogodot
  if not exist "%HOME_%\godot" mkdir "%HOME_%\godot"
  tar -xf "%HOME_%\godot.zip" -C "%HOME_%\godot" || goto :nogodot
  del "%HOME_%\godot.zip"
)
if not exist "%EXE%" goto :nogodot

if not exist "%REPO%\.git" (
  echo Getting the game for the first time. This is a big download...
  git clone --depth 1 --single-branch --branch "%BRANCH%" "%URL%" "%REPO%" || goto :nogame
) else (
  echo Looking for something newer...
  git -C "%REPO%" fetch --depth 1 origin "%BRANCH%" && git -C "%REPO%" reset --hard --quiet FETCH_HEAD || echo Could not reach GitHub: starting the version that is already here.
)

set "NOW="
set "HAD="
for /f %%i in ('git -C "%REPO%" rev-parse HEAD') do set "NOW=%%i"
if exist "%HOME_%\ready.txt" set /p HAD=<"%HOME_%\ready.txt"
if not "%NOW%"=="%HAD%" (
  echo Preparing what is new. The first time takes several minutes; please leave this window open...
  "%CON%" --headless --path "%REPO%\game" --import >"%HOME_%\import.log" 2>&1
  >"%HOME_%\ready.txt" echo %NOW%
)
for /f "delims=" %%i in ('git -C "%REPO%" log -1 --format^=%%cd --date^=format:%%d.%%m.%%Y') do echo Starting the version of %%i
start "" "%EXE%" --path "%REPO%\game" %*
timeout /t 4 >nul
exit /b 0

:nogodot
echo Godot could not be fetched. Check the internet connection and try again.
pause & exit /b 1
:nogame
echo The game could not be fetched. Check the internet connection and try again.
pause & exit /b 1
