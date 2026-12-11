@echo off
rem =====================================================================
rem  Launch this Ren'Py project directly (skips the Ren'Py launcher).
rem
rem  This file contains NO machine-specific path, so the project folder can
rem  be moved, renamed, or cloned onto another PC without editing it.
rem
rem  SDK lookup order:
rem    1) env var RENPY_SDK  = folder containing renpy.exe
rem    2) env var RENPY      = full path to renpy.exe
rem    3) sdk_path.txt next to this file (one line: SDK folder or renpy.exe)
rem    4) auto-probe common folders for renpy*-sdk
rem    5) ask you to paste the path, then remember it in sdk_path.txt
rem
rem  Usage:  double-click            -> run the game
rem          start_game --check      -> only print the resolved paths
rem =====================================================================
setlocal enabledelayedexpansion
set "PROJ=%~dp0."
set "RENPY_EXE="

rem ---- 1) / 2) environment variables ----
if defined RENPY_SDK if exist "%RENPY_SDK%\renpy.exe" set "RENPY_EXE=%RENPY_SDK%\renpy.exe"
if not defined RENPY_EXE if defined RENPY if exist "%RENPY%" set "RENPY_EXE=%RENPY%"

rem ---- 3) sdk_path.txt saved by a previous run ----
if not defined RENPY_EXE if exist "%~dp0sdk_path.txt" call :from_file

rem ---- 4) auto probe ----
if not defined RENPY_EXE call :probe "%USERPROFILE%"
if not defined RENPY_EXE call :probe "%USERPROFILE%\Downloads"
if not defined RENPY_EXE call :probe "%USERPROFILE%\Desktop"
if not defined RENPY_EXE call :probe "%USERPROFILE%\Documents"
if not defined RENPY_EXE call :probe "C:"
if not defined RENPY_EXE call :probe "D:"
if not defined RENPY_EXE call :probe "E:"
if not defined RENPY_EXE call :probe "C:\Game"
if not defined RENPY_EXE call :probe "D:\Game"
if not defined RENPY_EXE call :probe "E:\Game"
if not defined RENPY_EXE call :probe "C:\Tools"
if not defined RENPY_EXE call :probe "D:\Tools"
if not defined RENPY_EXE call :probe "%LOCALAPPDATA%\Programs"
if not defined RENPY_EXE call :probe "%PROGRAMFILES%"

rem ---- 5) ask the user ----
if not defined RENPY_EXE call :ask

if not defined RENPY_EXE (
    echo.
    echo [ERROR] Ren'Py SDK not found.
    echo Download it from https://www.renpy.org/latest.html
    echo Unzip it anywhere, then run this file again.
    echo.
    pause
    exit /b 1
)

if /i "%~1"=="--check" (
    echo SDK  : !RENPY_EXE!
    echo PROJ : %PROJ%
    exit /b 0
)

echo Ren'Py SDK : !RENPY_EXE!
start "" "!RENPY_EXE!" "%PROJ%"
exit /b 0


rem ===================== subroutines =====================

:from_file
set "CAND="
set /p CAND=<"%~dp0sdk_path.txt"
if not defined CAND exit /b
set CAND=!CAND:"=!
if exist "!CAND!\renpy.exe" (
    set "RENPY_EXE=!CAND!\renpy.exe"
    exit /b
)
if /i "!CAND:~-9!"=="renpy.exe" if exist "!CAND!" (
    set "RENPY_EXE=!CAND!"
)
exit /b


:probe
rem %1 = a folder to scan for renpy*-sdk subfolders
if defined RENPY_EXE exit /b
if not exist "%~1" exit /b
for /d %%D in ("%~1\renpy*-sdk") do (
    if not defined RENPY_EXE if exist "%%~fD\renpy.exe" set "RENPY_EXE=%%~fD\renpy.exe"
)
if not defined RENPY_EXE if exist "%~1\renpy.exe" set "RENPY_EXE=%~1\renpy.exe"
exit /b


:ask
echo.
echo Ren'Py SDK not found automatically.
echo Paste the folder that contains renpy.exe (or the full path to renpy.exe)
echo and press Enter. Leave it blank to cancel.
set "CAND="
set /p "CAND=SDK path: "
if not defined CAND exit /b
set CAND=!CAND:"=!
if exist "!CAND!\renpy.exe" (
    set "RENPY_EXE=!CAND!\renpy.exe"
    >"%~dp0sdk_path.txt" echo !CAND!
) else if exist "!CAND!" (
    set "RENPY_EXE=!CAND!"
    >"%~dp0sdk_path.txt" echo !CAND!
)
exit /b
