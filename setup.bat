python -m pip install -r global_requirements.txt
virtualenv --python python3.14 venv
call venv\Scripts\activate.bat
venv\Scripts\python -m pip install -r environment_requirements.txt
python.exe -m pip install --upgrade pip