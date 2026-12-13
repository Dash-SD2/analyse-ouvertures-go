@echo off
title Analyseur de parties de Go
echo ========================================
echo    ANALYSEUR DE PARTIES DE GO
echo ========================================
echo.

REM Chercher Python dans les emplacements possibles
set PYTHON_CMD=

if exist "C:\Users\%USERNAME%\.local\bin\python3.14.exe" set PYTHON_CMD=C:\Users\%USERNAME%\.local\bin\python3.14.exe
if exist "C:\Users\%USERNAME%\.local\bin\python.exe" set PYTHON_CMD=C:\Users\%USERNAME%\.local\bin\python.exe
if exist "C:\Python314\python.exe" set PYTHON_CMD=C:\Python314\python.exe
if exist "C:\Python3\python.exe" set PYTHON_CMD=C:\Python3\python.exe

if "%PYTHON_CMD%"=="" (
    echo ERREUR: Python non trouve!
    echo.
    echo Veuillez installer Python depuis https://python.org
    echo Ou contactez votre administrateur.
    pause
    exit /b 1
)

echo Python utilise : %PYTHON_CMD%
echo.

echo Installation automatique des dependances...
%PYTHON_CMD% -m pip install pandas openpyxl matplotlib

echo.
echo Lancement de l'analyse...
%PYTHON_CMD% main.py

echo.
echo ========================================
echo    ANALYSE TERMINEE
echo ========================================
pause