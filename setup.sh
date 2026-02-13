python -m pip install -r global_requirements.txt
virtualenv --python python3.14 venv
source venv/bin/activate
python -m pip install -r environment_requirements.txt
python -m pip install --upgrade pip