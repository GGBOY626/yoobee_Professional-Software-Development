@echo off
set DEMO_SQLITE=1
set FLASK_ENV=production
if "%PEAK_FACTOR%"=="" set PEAK_FACTOR=1.2

pip install -r requirements.txt
python app.py
