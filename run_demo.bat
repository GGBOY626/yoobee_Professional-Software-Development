cd /d "%~dp0"

if not exist ".venv\Scripts\activate.bat" (
  py -3.10 -m venv .venv
)

call .venv\Scripts\activate.bat

python -m pip install -U pip
python -m pip install -i https://pypi.org/simple -r requirements.txt

set DEMO_SQLITE=1
python app.py