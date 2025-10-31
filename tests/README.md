# 🧪 Tests - VetCare Cloud

Suite completa de tests para la aplicación VetCare Cloud.

## 📋 Estructura de Tests

```
tests/
├── __init__.py          # Inicialización del paquete
├── conftest.py          # Fixtures compartidos
├── test_app.py          # Tests de la aplicación
├── test_database.py     # Tests de base de datos
└── test_ai.py           # Tests de IA (Gemini)
```

## 🚀 Ejecutar Tests

### Instalación de Dependencias

```bash
# Dependencias principales
pip install -r requirements.txt

# Dependencias de desarrollo/testing
pip install -r requirements-dev.txt
```

### Ejecutar Todos los Tests

```bash
pytest
```

### Ejecutar Tests Específicos

```bash
# Solo tests unitarios
pytest -m "not integration"

# Solo tests de integración
pytest -m integration

# Test específico
pytest tests/test_app.py::TestDataProcessing::test_dashboard_data_processing

# Tests de un archivo
pytest tests/test_database.py -v
```

### Con Cobertura

```bash
# Generar reporte de cobertura
pytest --cov=. --cov-report=html

# Ver reporte
# Abrir: htmlcov/index.html
```

## 🐳 Tests con Docker

### Build y Test

```bash
# Construir imagen
docker build -t vetcare-cloud:test .

# Ejecutar tests en Docker
docker run --rm vetcare-cloud:test pytest tests/

# Con Docker Compose
docker-compose run --rm streamlit pytest tests/
```

## 🔄 CI/CD (GitHub Actions)

Los tests se ejecutan automáticamente en GitHub Actions cuando:
- Se hace push a `main` o `develop`
- Se crea un Pull Request
- Manualmente desde la pestaña Actions

### Configurar Secrets en GitHub

1. Ve a: `Settings` → `Secrets and variables` → `Actions`
2. Agrega los siguientes secrets:
   - `SUPABASE_URL`
   - `SUPABASE_KEY`
   - `GEMINI_API_KEY`

## 📊 Tipos de Tests

### Tests Unitarios (`test_app.py`)
- ✅ Configuración de la aplicación
- ✅ Procesamiento de datos
- ✅ Lógica de negocio
- ✅ Operaciones con DataFrames
- ✅ Manejo de errores

### Tests de Base de Datos (`test_database.py`)
- ✅ Conexión a Supabase
- ✅ Consultas SQL
- ✅ Validación de datos
- ✅ Tests de integración (opcional)

### Tests de IA (`test_ai.py`)
- ✅ Configuración de Gemini
- ✅ Generación de recomendaciones
- ✅ Manejo de errores de API
- ✅ Procesamiento de respuestas

## 🎯 Marcadores de Tests

```bash
# Tests rápidos (unitarios)
pytest -m "not slow"

# Tests de integración
pytest -m integration

# Tests que requieren servicios externos
pytest -m integration --run-integration
```

## 🔧 Configuración

### pytest.ini / pyproject.toml

La configuración de pytest está en `pyproject.toml`:
- Cobertura mínima: 60%
- Formato de reportes
- Marcadores personalizados

### Variables de Entorno

Para tests locales, crea un archivo `.env.test`:

```env
SKIP_STREAMLIT_TESTS=1
SUPABASE_URL=your_url
SUPABASE_KEY=your_key
GEMINI_API_KEY=your_key
```

## 📈 Cobertura de Tests

Objetivo: **≥ 60%** de cobertura de código

Ver cobertura actual:
```bash
pytest --cov=. --cov-report=term-missing
```

## 🐛 Debugging Tests

```bash
# Modo verbose
pytest -vv

# Mostrar print statements
pytest -s

# Parar en el primer fallo
pytest -x

# Ejecutar último test fallido
pytest --lf

# Modo debug con pdb
pytest --pdb
```

## ✅ Checklist Pre-Commit

Antes de hacer commit, ejecuta:

```bash
# 1. Tests
pytest

# 2. Linting
flake8 vet_app.py

# 3. Formato (opcional)
black --check vet_app.py

# 4. Type checking (opcional)
# mypy vet_app.py
```

## 🔐 Tests en Producción

**IMPORTANTE:** Los tests de integración NO se ejecutan por defecto.

Para ejecutar tests de integración:
```bash
# Local
pytest -m integration

# CI/CD
# Se ejecutan solo en push a main
```

## 📝 Escribir Nuevos Tests

### Template Básico

```python
import pytest

class TestNewFeature:
    """Tests para nueva funcionalidad"""
    
    @pytest.fixture
    def setup_data(self):
        """Datos de prueba"""
        return {"key": "value"}
    
    def test_feature(self, setup_data):
        """Test de la funcionalidad"""
        assert setup_data["key"] == "value"
```

### Buenas Prácticas

1. ✅ Un test = Una responsabilidad
2. ✅ Nombres descriptivos
3. ✅ Usar fixtures para datos compartidos
4. ✅ Tests independientes (no dependen de orden)
5. ✅ Mock servicios externos
6. ✅ Documentar tests complejos

## 🆘 Troubleshooting

### Error: "Import pytest could not be resolved"

```bash
pip install pytest pytest-cov pytest-mock
```

### Tests de integración fallan

```bash
# Verificar que las variables de entorno estén configuradas
echo $SUPABASE_URL
echo $GEMINI_API_KEY

# O saltar tests de integración
pytest -m "not integration"
```

### Docker tests fallan

```bash
# Verificar que Docker esté corriendo
docker ps

# Limpiar contenedores antiguos
docker system prune -f
```

## 📚 Recursos

- [Pytest Documentation](https://docs.pytest.org/)
- [Coverage.py](https://coverage.readthedocs.io/)
- [GitHub Actions](https://docs.github.com/en/actions)
