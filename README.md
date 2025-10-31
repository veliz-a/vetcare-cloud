# 🐾 VetCare Cloud - Sistema de Monitoreo Veterinario

## 📋 Descripción del Proyecto

**VetCare Cloud** es un sistema integral de gestión veterinaria basado en cloud computing que permite el monitoreo completo de la salud animal mediante:

- 📊 Dashboard analítico en tiempo real
- 💉 Gestión de historiales clínicos completos
- 📅 Sistema de recordatorios automatizados
- 🤖 Asistente con Inteligencia Artificial (Gemini AI)
- 🔐 Arquitectura segura y escalable en la nube

---

## 🏗️ Arquitectura Cloud

### Componentes Tecnológicos

```
┌─────────────────────────────────────────────────────────┐
│                   CAPA DE APLICACIÓN                    │
│        Streamlit Dashboard (Puerto 8501)                │
│  - Interfaz web responsiva                              │
│  - Multi-página (Dashboard, Gestión, IA, Reportes)     │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│                  CAPA DE INTELIGENCIA                   │
│          Google Gemini AI (API REST)                    │
│  - Generación de recomendaciones personalizadas         │
│  - Análisis predictivo de salud animal                  │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│                    CAPA DE DATOS                        │
│         Supabase PostgreSQL (Cloud Database)            │
│  - 5 tablas relacionales                                │
│  - Vistas materializadas para reporting                 │
│  - RLS (Row Level Security) habilitado                  │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│                 CAPA DE DESPLIEGUE                      │
│           Docker + Docker Compose                       │
│  - Contenedorización completa                           │
│  - Orquestación multi-servicio                          │
│  - Healthchecks y auto-restart                          │
└─────────────────────────────────────────────────────────┘
```

### Servicios Cloud Utilizados

| Servicio | Propósito | Justificación |
|----------|-----------|---------------|
| **Supabase** | Base de datos PostgreSQL + Auth | Escalable, API REST automática, free tier generoso |
| **Streamlit Cloud** | Hosting de aplicación web | Deploy automático desde GitHub, SSL incluido |
| **Gemini AI** | Inteligencia Artificial | Modelo generativo avanzado, API gratuita |
| **Docker Hub** | Registry de imágenes | Distribución de contenedores, CI/CD |
| **GitHub** | Control de versiones + CI/CD | Actions para automatización, gratis para públicos |

---

## 🚀 Instalación y Configuración

### Prerrequisitos

- Python 3.11+
- Docker Desktop (opcional)
- Cuenta de Supabase (gratuita)
- API Key de Google Gemini (gratuita)
- Git

### Opción 1: Instalación Local

```bash
# 1. Clonar repositorio
git clone https://github.com/tu-usuario/vetcare-cloud.git
cd vetcare-cloud

# 2. Crear entorno virtual
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar secretos
# Crear archivo .streamlit/secrets.toml con:
[supabase]
url = "https://tu-proyecto.supabase.co"
key = "tu-anon-key"

[gemini]
api_key = "tu-gemini-api-key"

# 5. Ejecutar aplicación
streamlit run vet_app.py
```

### Opción 2: Docker Compose (Recomendado)

```bash
# 1. Clonar repositorio
git clone https://github.com/tu-usuario/vetcare-cloud.git
cd vetcare-cloud

# 2. Configurar variables de entorno
cp .env.example .env
# Editar .env con tus credenciales

# 3. Levantar todos los servicios
docker-compose up -d

# 4. Verificar servicios
docker-compose ps

# Acceder a:
# - Streamlit: http://localhost:8501
# - pgAdmin: http://localhost:5050
```

---

## �️ Scripts de Utilidad

El proyecto incluye múltiples scripts para facilitar el desarrollo y testing:

### PowerShell (Windows) - `scripts.ps1`

```powershell
# Ver todos los comandos disponibles
.\scripts.ps1 help

# Instalación
.\scripts.ps1 install        # Dependencias de producción
.\scripts.ps1 install-dev    # Dependencias de desarrollo
.\scripts.ps1 env            # Crear/activar virtual environment

# Testing
.\scripts.ps1 test           # Tests unitarios
.\scripts.ps1 test-all       # Todos los tests
.\scripts.ps1 coverage       # Tests con cobertura (abre reporte HTML)
.\scripts.ps1 integration    # Tests de integración

# Calidad de Código
.\scripts.ps1 lint           # Verificar con flake8
.\scripts.ps1 format         # Formatear con black

# Ejecución
.\scripts.ps1 run            # Ejecutar aplicación Streamlit

# Docker
.\scripts.ps1 docker-build   # Construir imagen
.\scripts.ps1 docker-run     # Ejecutar con docker-compose
.\scripts.ps1 docker-test    # Tests en Docker

# Utilidades
.\scripts.ps1 clean          # Limpiar archivos temporales
```

### Python - `run_tests.py`

```bash
# Ver ayuda
python run_tests.py help

# Ejecutar tests
python run_tests.py unit         # Tests unitarios
python run_tests.py integration  # Tests de integración
python run_tests.py coverage     # Con cobertura
python run_tests.py lint         # Linting
python run_tests.py docker       # En Docker
```

### Makefile (Linux/Mac)

```bash
# Ver comandos disponibles
make help

# Instalación
make install       # Dependencias de producción
make install-dev   # Dependencias de desarrollo

# Testing
make test          # Tests unitarios
make test-all      # Todos los tests
make coverage      # Con cobertura

# Calidad
make lint          # Verificar código
make format        # Formatear código

# Ejecución
make run           # Ejecutar app
make docker-build  # Build Docker
make docker-run    # Ejecutar Docker Compose

# Limpieza
make clean         # Limpiar archivos temporales
```

### Características de los Scripts

✅ **Instalación automática de dependencias**
✅ **Ejecución de tests con reportes**
✅ **Apertura automática de reportes HTML**
✅ **Validación de ambiente de trabajo**
✅ **Integración con Docker**
✅ **Mensajes de ayuda descriptivos**
✅ **Códigos de salida apropiados para CI/CD**

---

### Esquema de Base de Datos

```sql
clientes (dueños de mascotas)
├── id: UUID PRIMARY KEY
├── nombre: VARCHAR(100)
├── email: VARCHAR(100) UNIQUE
├── telefono: VARCHAR(20)
└── direccion: TEXT

mascotas
├── id: UUID PRIMARY KEY
├── cliente_id: UUID → clientes(id)
├── nombre: VARCHAR(50)
├── especie: ENUM('Perro','Gato','Ave',...)
├── raza: VARCHAR(50)
├── fecha_nacimiento: DATE
└── [otros campos de identificación]

visitas (historial médico)
├── id: UUID PRIMARY KEY
├── mascota_id: UUID → mascotas(id)
├── fecha_visita: TIMESTAMP
├── diagnostico: TEXT
├── tratamiento: TEXT
└── [métricas vitales]

vacunas
├── id: UUID PRIMARY KEY
├── mascota_id: UUID → mascotas(id)
├── nombre_vacuna: VARCHAR(100)
├── fecha_aplicacion: DATE
└── fecha_proxima_dosis: DATE

recordatorios
├── id: UUID PRIMARY KEY
├── mascota_id: UUID → mascotas(id)
├── tipo: ENUM('Vacuna','Control',...)
├── fecha_programada: DATE
└── completado: BOOLEAN
```

---

## 🎯 Funcionalidades Principales

### 1. Dashboard General 📊
- KPIs en tiempo real (total mascotas, recordatorios pendientes)
- Gráficos de distribución por especie
- Top razas más comunes
- Sistema de alertas prioritarias
- Tabla interactiva con filtros

### 2. Gestión de Mascotas 🐕
- Registro de nuevas mascotas con validación
- Búsqueda avanzada por nombre/especie
- Historial clínico completo
- Visualización de evolución de peso
- Timeline de visitas y vacunas

### 3. Recordatorios 📅
- Visualización de próximos eventos
- Clasificación por prioridad (Alta/Media/Baja)
- Notificaciones para próximos 7 días
- Sistema de marcado como completado
- Exportación de listados

### 4. Consulta Avanzada 🔍
- Editor SQL integrado
- Consultas predefinidas (ejemplos)
- Exportación de resultados a CSV
- Ejecución segura con límites

### 5. Asistente IA 🤖
- Análisis personalizado por mascota
- Recomendaciones basadas en historial
- Sugerencias de cuidado preventivo
- Frecuencia de controles recomendada

---

## 🔒 Seguridad Implementada

### Capa de Aplicación
- ✅ Secrets management con `st.secrets` (no se exponen en código)
- ✅ Validación de inputs en formularios
- ✅ Sanitización de consultas SQL

### Capa de Base de Datos
- ✅ Row Level Security (RLS) en Supabase
- ✅ Políticas de acceso por rol
- ✅ Encriptación en tránsito (HTTPS/TLS)
- ✅ Backups automáticos diarios

### Capa de Infraestructura
- ✅ Variables de entorno para credenciales
- ✅ `.gitignore` para archivos sensibles
- ✅ Healthchecks en contenedores
- ✅ Network isolation en Docker

---

## 📈 Escalabilidad y Performance

### Optimizaciones Implementadas

1. **Caché de Datos**
   ```python
   @st.cache_data(ttl=300)  # Cache por 5 minutos
   def get_dashboard_data():
       # Evita queries repetitivas
   ```

2. **Índices de Base de Datos**
   - Índice en `mascotas.cliente_id`
   - Índice en `visitas.fecha_visita DESC`
   - Índice compuesto en `recordatorios(completado, fecha_programada)`

3. **Vistas Materializadas**
   ```sql
   CREATE VIEW dashboard_mascotas AS
   -- Pre-calcula agregaciones complejas
   ```

4. **Conexión Pooling**
   - Supabase maneja automáticamente el connection pooling
   - Límite de 60 conexiones concurrentes en free tier

### Métricas de Rendimiento

| Métrica | Valor | Notas |
|---------|-------|-------|
| Tiempo de carga dashboard | < 2s | Con 1000 registros |
| Consultas concurrentes | 60 | Límite Supabase free |
| Tamaño de imagen Docker | 450 MB | Optimizable a ~200 MB |
| Memoria RAM requerida | 512 MB | Mínimo recomendado |

---

## 🧪 Testing

### Suite Completa de Tests

El proyecto incluye una suite profesional de tests con **900+ líneas de código** cubriendo:

#### Tests Implementados

1. **Tests de Base de Datos** (`tests/test_database.py`)
   - Conexión a Supabase
   - Validación de queries
   - Integridad de datos
   - Tests de integración con BD real

2. **Tests de Aplicación** (`tests/test_app.py`)
   - Configuración de app
   - Procesamiento de datos con Pandas
   - Lógica de negocio
   - Operaciones de DataFrames
   - Manejo de errores
   - Componentes de Streamlit

3. **Tests de IA** (`tests/test_ai.py`)
   - Configuración de Gemini
   - Generación de recomendaciones
   - Modelos de IA
   - Parsing de respuestas
   - Manejo de errores de API

### Ejecutar Tests

**Opción 1: Script PowerShell (Recomendado para Windows)**
```powershell
# Instalar dependencias de testing
.\scripts.ps1 install-dev

# Tests unitarios
.\scripts.ps1 test

# Tests con cobertura
.\scripts.ps1 coverage

# Tests de integración (requiere credenciales)
.\scripts.ps1 integration

# Tests en Docker
.\scripts.ps1 docker-test
```

**Opción 2: pytest directamente**
```bash
# Instalar dependencias
pip install -r requirements-dev.txt

# Ejecutar todos los tests
pytest tests/ -v

# Solo tests unitarios
pytest tests/ -v -m "not integration"

# Con cobertura
pytest tests/ --cov=. --cov-report=html --cov-report=term-missing

# Test específico
pytest tests/test_database.py::TestSupabaseConnection -v
```

**Opción 3: Script Python**
```bash
python run_tests.py unit         # Tests unitarios
python run_tests.py coverage     # Con cobertura
python run_tests.py integration  # Tests de integración
python run_tests.py docker       # En Docker
```

### Ver Reporte de Cobertura

```powershell
.\scripts.ps1 coverage
# Abre automáticamente htmlcov/index.html en el navegador
```

### Configuración de Tests

**pyproject.toml**:
- Cobertura mínima: 60%
- Markers: `integration`, `unit`, `slow`
- Generación de reportes HTML
- Paths de tests configurados

**conftest.py**:
- Fixtures compartidos
- Mock de Supabase client
- Mock de Gemini model
- Datos de ejemplo (mascotas, clientes, visitas)

### CI/CD con GitHub Actions

El proyecto incluye pipeline completo en `.github/workflows/tests.yml`:

**Jobs**:
1. **test**: Matrix de Python 3.11, 3.12, 3.13
2. **integration-test**: Tests de integración (solo main branch)
3. **docker-test**: Validación de build Docker

**Features**:
- ✅ Ejecución automática en push/PR
- ✅ Codecov integration para cobertura
- ✅ Linting con flake8
- ✅ Health checks de servicios
- ✅ Caché de dependencias

### Métricas de Testing

| Métrica | Valor | Estado |
|---------|-------|--------|
| **Cobertura Total** | 60%+ | ✅ Objetivo |
| **Tests Totales** | 50+ | ✅ |
| **Líneas de Código de Tests** | 900+ | ✅ |
| **Tiempo Ejecución** | < 30s | ⚡ |
| **Tests de Integración** | 10+ | ✅ |

### Documentación Completa

Ver `tests/README.md` para:
- Instrucciones detalladas de setup
- Comandos de ejecución
- Integración con Docker
- Debugging de tests
- Best practices
- Troubleshooting

---

## 📦 Estructura del Proyecto

```
vetcare-cloud/
│
├── vet_app.py                 # Aplicación principal Streamlit (657 líneas)
├── veterinaria_schema.sql     # Script de creación de DB
├── requirements.txt           # Dependencias Python de producción
├── requirements-dev.txt       # Dependencias de desarrollo y testing
├── Dockerfile                 # Imagen Docker optimizada
├── docker-compose.yml         # Orquestación multi-servicio
├── .gitignore                 # Archivos ignorados por Git
├── README.md                  # Este archivo (documentación principal)
│
├── .streamlit/
│   ├── config.toml            # Configuración de Streamlit
│   └── secrets.toml           # Secretos (NO SUBIR A GIT)
│
├── .github/
│   └── workflows/
│       └── tests.yml          # CI/CD Pipeline (GitHub Actions)
│
├── tests/                     # Suite completa de tests (900+ líneas)
│   ├── __init__.py
│   ├── conftest.py            # Fixtures compartidos
│   ├── test_database.py       # Tests de base de datos (200+ líneas)
│   ├── test_app.py            # Tests de aplicación (400+ líneas)
│   ├── test_ai.py             # Tests de IA (300+ líneas)
│   └── README.md              # Documentación detallada de testing
│
├── scripts/                   # Scripts de utilidad
│   ├── scripts.ps1            # PowerShell para Windows
│   ├── run_tests.py           # Python script para tests
│   └── Makefile               # Make para Linux/Mac
│
├── pyproject.toml             # Configuración de pytest
│
└── docs/                      # Documentación adicional
    ├── arquitectura.md        # Diagrama detallado
    ├── manual_usuario.pdf     # Manual de uso
    └── presentacion.pptx      # Slides de exposición
```

### Desglose por Tamaño

| Tipo de Archivo | Cantidad | Líneas Totales |
|-----------------|----------|----------------|
| **Python (.py)** | 5+ | 1,600+ |
| **Tests** | 4 | 900+ |
| **SQL** | 1 | 200+ |
| **YAML/TOML** | 3 | 150+ |
| **Markdown** | 3 | 800+ |
| **Docker** | 2 | 100+ |
| **Scripts** | 3 | 400+ |

---

## 🎓 Caso de Transformación Digital

### Contexto del Problema

**Sector**: Veterinarias pequeñas y refugios de animales en Perú

**Problemática Actual**:
- 📝 Uso de Excel o papel para historiales
- ❌ Sin sistema de recordatorios automatizados
- 📉 Pérdida de información en cambios de personal
- ⏰ Citas olvidadas → pérdida de ingresos
- 🔍 Imposibilidad de análisis de tendencias

### Nivel de Madurez Digital (Antes)

**Nivel 1: Inicial/Manual**
- Procesos completamente manuales
- Datos fragmentados y no centralizados
- Sin capacidad analítica
- Dependencia de memoria humana

### Solución Propuesta (VetCare Cloud)

**Nivel 4: Optimizado con IA**
- ✅ Digitalización completa de procesos
- ✅ Base de datos centralizada en la nube
- ✅ Dashboards analíticos en tiempo real
- ✅ Recomendaciones con Inteligencia Artificial
- ✅ Accesible desde cualquier dispositivo

### Componentes de Transformación Digital

#### 1️⃣ **Experiencia del Cliente**
- **Antes**: Llamadas manuales para recordatorios
- **Después**: Sistema automatizado de alertas, portal web para dueños

#### 2️⃣ **Procesos Operativos**
- **Antes**: Búsqueda manual en carpetas físicas
- **Después**: Búsqueda instantánea, historial completo en 1 clic

#### 3️⃣ **Modelo de Negocio**
- **Antes**: Reactivo (solo cuando cliente llama)
- **Después**: Proactivo (identificación temprana de necesidades)

#### 4️⃣ **Tecnología**
- **Antes**: Excel local, sin respaldos
- **Después**: Cloud computing, AI, backups automáticos

---

## 📊 Resultados Esperados

### KPIs de Impacto

| Métrica | Antes | Después | Mejora |
|---------|-------|---------|--------|
| Tiempo de búsqueda de historial | 5-10 min | < 10 seg | 🚀 98% |
| Citas perdidas por olvido | 15% | < 2% | 📉 87% |
| Tiempo de registro de consulta | 10 min | 3 min | ⚡ 70% |
| Capacidad de análisis | ❌ Nula | ✅ Total | ♾️ N/A |

---

## 👥 Equipo y Roles

| Integrante | Rol | Responsabilidades |
|------------|-----|-------------------|
| **[Tu Nombre]** | Arquitecto Cloud + Backend | Diseño de arquitectura, base de datos, APIs |
| **[Compañero 2]** | Frontend + UX | Interfaz Streamlit, visualizaciones |
| **[Compañero 3]** | IA/ML + DevOps | Integración Gemini, Docker, CI/CD |
| **[Compañero 4]** | Testing + Documentación | Suite de tests, manuales, presentación |

---

## 📅 Roadmap Futuro

### Fase 2 (Corto Plazo - 3 meses)
- [ ] App móvil para dueños de mascotas
- [ ] Notificaciones push/email automatizadas
- [ ] Integración con sistemas de pago
- [ ] Generación automática de recetas médicas

### Fase 3 (Mediano Plazo - 6 meses)
- [ ] Modelo ML predictivo de enfermedades
- [ ] Telemedicina veterinaria integrada
- [ ] Marketplace de productos/servicios
- [ ] Sistema de agendamiento online

### Fase 4 (Largo Plazo - 12 meses)
- [ ] Expansión a red nacional de veterinarias
- [ ] Análisis epidemiológico a gran escala
- [ ] Integración con registros municipales
- [ ] API pública para terceros

---

## 📞 Contacto y Soporte

**Desarrollado por**: Grupo 4 - Cloud Computing USIL 2025-02

**Email**: vetcare.cloud@usil.edu.pe  
**GitHub**: https://github.com/grupo4-usil/vetcare-cloud  
**Demo Online**: https://vetcare-cloud.streamlit.app

---

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver archivo `LICENSE` para más detalles.

---

## 🙏 Agradecimientos

- Profesor Juan Carlos Tovar por la guía en Cloud Computing
- Comunidad de Streamlit por los componentes open-source
- Supabase por la infraestructura de base de datos
- Google por Gemini AI

---

**⭐ Si este proyecto te fue útil, considera dar una estrella en GitHub!**