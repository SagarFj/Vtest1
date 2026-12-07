@echo off
cd /d "%~dp0"
py -3.12 -m venv .venv || exit /b 1
call .venv\Scripts\activate.bat
python -m pip install -r requirements.txt || exit /b 1
python -m unittest discover -s tests || exit /b 1
python -m PyInstaller --noconfirm --clean --onefile --windowed --name TechbizHR --icon assets\app.ico --add-data "assets;assets" app.py || exit /b 1
where ISCC >nul 2>nul && ISCC installer.iss
 echo Portable EXE: dist\TechbizHR.exe
