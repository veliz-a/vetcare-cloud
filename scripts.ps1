# VetCare Cloud - Script de Utilidades para PowerShell
# Uso: .\scripts.ps1 [comando]

param(
    [string]$Command = "help"
)

function Show-Help {
    Write-Host "`n🏥 VetCare Cloud - Comandos Disponibles`n" -ForegroundColor Cyan
    Write-Host "Instalación:" -ForegroundColor Yellow
    Write-Host "  .\scripts.ps1 install        - Instalar dependencias de producción"
    Write-Host "  .\scripts.ps1 install-dev    - Instalar dependencias de desarrollo"
    Write-Host ""
    Write-Host "Testing:" -ForegroundColor Yellow
    Write-Host "  .\scripts.ps1 test           - Ejecutar tests unitarios"
    Write-Host "  .\scripts.ps1 test-all       - Ejecutar todos los tests"
    Write-Host "  .\scripts.ps1 coverage       - Tests con cobertura"
    Write-Host "  .\scripts.ps1 integration    - Tests de integración"
    Write-Host ""
    Write-Host "Calidad de Código:" -ForegroundColor Yellow
    Write-Host "  .\scripts.ps1 lint           - Verificar calidad de código"
    Write-Host "  .\scripts.ps1 format         - Formatear código con black"
    Write-Host ""
    Write-Host "Ejecución:" -ForegroundColor Yellow
    Write-Host "  .\scripts.ps1 run            - Ejecutar aplicación localmente"
    Write-Host "  .\scripts.ps1 docker-build   - Construir imagen Docker"
    Write-Host "  .\scripts.ps1 docker-run     - Ejecutar con docker-compose"
    Write-Host "  .\scripts.ps1 docker-test    - Tests en Docker"
    Write-Host ""
    Write-Host "Utilidades:" -ForegroundColor Yellow
    Write-Host "  .\scripts.ps1 clean          - Limpiar archivos temporales"
    Write-Host "  .\scripts.ps1 env            - Crear/activar virtual environment"
    Write-Host ""
}

function Install-Dependencies {
    Write-Host "`n📦 Instalando dependencias de producción...`n" -ForegroundColor Cyan
    pip install -r requirements.txt
    Write-Host "`n✅ Dependencias instaladas" -ForegroundColor Green
}

function Install-DevDependencies {
    Write-Host "`n📦 Instalando dependencias de desarrollo...`n" -ForegroundColor Cyan
    pip install -r requirements.txt
    pip install -r requirements-dev.txt
    Write-Host "`n✅ Dependencias de desarrollo instaladas" -ForegroundColor Green
}

function Run-Tests {
    Write-Host "`n🧪 Ejecutando tests unitarios...`n" -ForegroundColor Cyan
    pytest tests/ -v -m "not integration" --tb=short
}

function Run-AllTests {
    Write-Host "`n🧪 Ejecutando todos los tests...`n" -ForegroundColor Cyan
    pytest tests/ -v
}

function Run-Coverage {
    Write-Host "`n📊 Ejecutando tests con cobertura...`n" -ForegroundColor Cyan
    pytest tests/ --cov=. --cov-report=html --cov-report=term-missing -m "not integration"
    Write-Host "`n📊 Reporte generado en: htmlcov\index.html" -ForegroundColor Green
    
    $openReport = Read-Host "`n¿Abrir reporte en navegador? (s/n)"
    if ($openReport -eq "s") {
        Start-Process "htmlcov\index.html"
    }
}

function Run-IntegrationTests {
    Write-Host "`n⚠️  Tests de integración requieren credenciales válidas" -ForegroundColor Yellow
    $confirm = Read-Host "¿Continuar? (s/n)"
    if ($confirm -eq "s") {
        pytest tests/ -v -m integration
    }
}

function Run-Lint {
    Write-Host "`n🔍 Verificando calidad de código...`n" -ForegroundColor Cyan
    flake8 vet_app.py --max-line-length=127 --extend-ignore=E501
    Write-Host "`n✅ Verificación completada" -ForegroundColor Green
}

function Run-Format {
    Write-Host "`n✨ Formateando código...`n" -ForegroundColor Cyan
    black vet_app.py tests/
    Write-Host "`n✅ Código formateado" -ForegroundColor Green
}

function Run-App {
    Write-Host "`n🚀 Iniciando aplicación Streamlit...`n" -ForegroundColor Cyan
    & .\.venv\Scripts\python.exe -m streamlit run vet_app.py
}

function Build-Docker {
    Write-Host "`n🐳 Construyendo imagen Docker...`n" -ForegroundColor Cyan
    docker build -t vetcare-cloud:latest .
    Write-Host "`n✅ Imagen construida: vetcare-cloud:latest" -ForegroundColor Green
}

function Run-DockerCompose {
    Write-Host "`n🐳 Iniciando servicios con docker-compose...`n" -ForegroundColor Cyan
    docker-compose up -d
    Write-Host "`n✅ Servicios iniciados" -ForegroundColor Green
    Write-Host "   Streamlit: http://localhost:8502"
    Write-Host "   pgAdmin: http://localhost:5050"
}

function Test-Docker {
    Write-Host "`n🐳 Ejecutando tests en Docker...`n" -ForegroundColor Cyan
    docker build -t vetcare-test .
    docker run --rm vetcare-test pytest tests/ -v
}

function Clean-Files {
    Write-Host "`n🧹 Limpiando archivos temporales...`n" -ForegroundColor Cyan
    
    Get-ChildItem -Path . -Include __pycache__ -Recurse -Force | Remove-Item -Recurse -Force
    Get-ChildItem -Path . -Include *.pyc -Recurse -Force | Remove-Item -Force
    Get-ChildItem -Path . -Include *.pyo -Recurse -Force | Remove-Item -Force
    Get-ChildItem -Path . -Include *.egg-info -Recurse -Force | Remove-Item -Recurse -Force
    
    if (Test-Path .pytest_cache) { Remove-Item .pytest_cache -Recurse -Force }
    if (Test-Path htmlcov) { Remove-Item htmlcov -Recurse -Force }
    if (Test-Path .coverage) { Remove-Item .coverage -Force }
    
    Write-Host "`n✅ Archivos temporales eliminados" -ForegroundColor Green
}

function Setup-VirtualEnv {
    Write-Host "`n🐍 Configurando virtual environment...`n" -ForegroundColor Cyan
    
    if (!(Test-Path .venv)) {
        Write-Host "Creando virtual environment..."
        python -m venv .venv
    }
    
    Write-Host "`n✅ Virtual environment listo" -ForegroundColor Green
    Write-Host "Para activar: .\.venv\Scripts\Activate.ps1" -ForegroundColor Yellow
}

# Ejecutar comando
switch ($Command) {
    "help" { Show-Help }
    "install" { Install-Dependencies }
    "install-dev" { Install-DevDependencies }
    "test" { Run-Tests }
    "test-all" { Run-AllTests }
    "coverage" { Run-Coverage }
    "integration" { Run-IntegrationTests }
    "lint" { Run-Lint }
    "format" { Run-Format }
    "run" { Run-App }
    "docker-build" { Build-Docker }
    "docker-run" { Run-DockerCompose }
    "docker-test" { Test-Docker }
    "clean" { Clean-Files }
    "env" { Setup-VirtualEnv }
    default {
        Write-Host "`n❌ Comando no reconocido: $Command" -ForegroundColor Red
        Show-Help
    }
}
