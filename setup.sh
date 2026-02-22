python -m pip install -r requirements_global.txt
virtualenv --python python3.14 venv
source venv/bin/activate
python -m pip install -r requirements_environment.txt
python -m pip install --upgrade pip