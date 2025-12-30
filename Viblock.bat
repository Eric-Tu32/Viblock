@echo off
REM Activate the virtual environment
call .\venv\Scripts\activate.bat

REM Run the Python application
python app.py

REM Optional: keep the window open after execution
pause
