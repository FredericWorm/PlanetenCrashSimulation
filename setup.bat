python -m pip install -r requirements_global.txt
virtualenv --python python3.14 venv
call venv\Scripts\activate.bat
venv\Scripts\python -m pip install -r requirements_environment.txt
python.exe -m pip install --upgrade pip