header:
	@echo "work with doses-drug-imc"
	
.PHONY: install test lint coverage run clean



venv:
	python3 -m venv ~/.drug
	source ~/.drug/bin/activate
install:
	pip install --upgrade pip &&\
	pip install -r requirements.txt
	pip install pytest pytest-cov pylint
# Makefile


test:
	python -m pytest -v --cov=app --cov-report=term-missing test_app.py

lint:
	pylint --disable=R,C,W0613,W0718 app.py

coverage:
	python -m pytest --cov=app --cov-report=html test_app.py
	@echo "Coverage report generated in htmlcov/index.html"

app:
	uvicorn app:app --reload --host 0.0.0.0 --port 8000

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name ".coverage" -delete
	rm -rf htmlcov/
	rm -rf .pytest_cache/

all: install lint test

# Para desarrollo
dev: install
	@echo "Instalando dependencias de desarrollo..."
	pip install black isort
	@echo "Formateando código..."
	black app.py test_app.py
	isort app.py test_app.py

# Para producción
prod: install lint test
	@echo "✅ Sistema listo para producción"
#####
build:
	docker build . -t doses-drug-imc 
# 1. Build database
build_db:
	python3 database.py
# 2 . Check that datatabase work well

check-db:
	python3 test_system.py
# load porcentiles.
load-fixed:
	python3 load_percentiles_fixed.py
load:
	python3 load_percentiles.py
test_s:
	python3 test_system.py




run:
	#docker run -it -p 127.0.0.1:8000:8000 --name doses-drug-imc doses-drug-imc sh 
	docker run -p 127.0.0.1:8000:8000 --name doses-drug-imc doses-drug-imc
	
start:
	docker start doses-drug-imc
app:
	fastapi dev

exe:
	docker exec -it doses-drug-imc sh

right:
	@echo "Hello, All right" 