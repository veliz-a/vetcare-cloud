.PHONY: help install test coverage lint docker-build docker-run docker-test clean

help:
	@echo "VetCare Cloud - Comandos disponibles:"
	@echo ""
	@echo "  make install       - Instalar dependencias de producción"
	@echo "  make install-dev   - Instalar dependencias de desarrollo"
	@echo "  make test          - Ejecutar tests unitarios"
	@echo "  make test-all      - Ejecutar todos los tests"
	@echo "  make coverage      - Ejecutar tests con cobertura"
	@echo "  make lint          - Verificar calidad de código"
	@echo "  make format        - Formatear código con black"
	@echo "  make run           - Ejecutar aplicación localmente"
	@echo "  make docker-build  - Construir imagen Docker"
	@echo "  make docker-run    - Ejecutar contenedor Docker"
	@echo "  make docker-test   - Ejecutar tests en Docker"
	@echo "  make clean         - Limpiar archivos temporales"
	@echo ""

install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements.txt
	pip install -r requirements-dev.txt

test:
	pytest tests/ -v -m "not integration" --tb=short

test-all:
	pytest tests/ -v

coverage:
	pytest tests/ --cov=. --cov-report=html --cov-report=term-missing -m "not integration"
	@echo "Reporte de cobertura: htmlcov/index.html"

lint:
	flake8 vet_app.py --max-line-length=127 --extend-ignore=E501
	@echo "✅ Código verificado"

format:
	black vet_app.py tests/

run:
	.venv/Scripts/python.exe -m streamlit run vet_app.py

docker-build:
	docker build -t vetcare-cloud:latest .

docker-run:
	docker-compose up -d

docker-test:
	docker build -t vetcare-test .
	docker run --rm vetcare-test pytest tests/ -v

docker-stop:
	docker-compose down

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .pytest_cache
	rm -rf htmlcov
	rm -rf .coverage
	@echo "✅ Archivos temporales eliminados"
