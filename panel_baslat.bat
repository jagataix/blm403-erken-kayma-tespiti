@echo off
REM İzleme panelini başlatır (kod/.venv) ve tarayıcıda açar: http://localhost:8501
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
if not exist ".venv\Scripts\streamlit.exe" (
  echo Streamlit bulunamadi. Once: .venv\Scripts\python.exe -m pip install streamlit==1.68.0
  pause
  exit /b 1
)
.venv\Scripts\streamlit.exe run panel\app.py
