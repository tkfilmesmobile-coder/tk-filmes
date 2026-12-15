@echo off
rem Abre a calculadora e o painel neste computador. Feche esta janela pra desligar.
cd /d "%~dp0"
set "PY="
for /d %%P in ("%LOCALAPPDATA%\Programs\Python\Python3*" "%LOCALAPPDATA%\Programs\Python3*") do if exist "%%~P\python.exe" set "PY=%%~P\python.exe"
if not defined PY where py >nul 2>nul && set "PY=py"
if not defined PY where python >nul 2>nul && set "PY=python"
if not defined PY (
  echo Nao achei o Python neste computador. Peca pro Claude abrir a calculadora.
  pause
  exit /b 1
)
start "" http://localhost:8124/painel/
start "" http://localhost:8124/
"%PY%" servidor.py 8124
pause