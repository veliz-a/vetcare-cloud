#!/usr/bin/env python3
"""
Script para ejecutar tests de VetCare Cloud
Uso: python run_tests.py [opciones]
"""

import sys
import os
import subprocess
from pathlib import Path


def run_command(cmd, description=""):
    """Ejecutar comando y mostrar resultado"""
    print(f"\n{'='*60}")
    print(f"🔄 {description or cmd}")
    print(f"{'='*60}\n")
    
    result = subprocess.run(cmd, shell=True)
    
    if result.returncode != 0:
        print(f"\n❌ Error ejecutando: {description or cmd}")
        return False
    else:
        print(f"\n✅ {description or cmd} completado exitosamente")
        return True


def main():
    """Función principal"""
    # Verificar que estamos en el directorio correcto
    if not Path("vet_app.py").exists():
        print("❌ Error: Ejecuta este script desde el directorio raíz del proyecto")
        sys.exit(1)
    
    # Verificar dependencias
    print("📦 Verificando dependencias de testing...")
    run_command(
        "pip install -q pytest pytest-cov pytest-mock toml",
        "Instalando dependencias de testing"
    )
    
    # Determinar qué tests ejecutar
    if len(sys.argv) > 1:
        test_type = sys.argv[1]
    else:
        test_type = "all"
    
    success = True
    
    if test_type == "all" or test_type == "unit":
        # Tests unitarios
        success = success and run_command(
            'pytest tests/ -v -m "not integration" --tb=short',
            "Ejecutando tests unitarios"
        )
    
    if test_type == "all" or test_type == "coverage":
        # Tests con cobertura
        success = success and run_command(
            'pytest tests/ --cov=. --cov-report=html --cov-report=term-missing -m "not integration"',
            "Ejecutando tests con cobertura"
        )
        
        if success:
            print("\n📊 Reporte de cobertura generado en: htmlcov/index.html")
    
    if test_type == "integration":
        # Tests de integración
        print("\n⚠️  Los tests de integración requieren credenciales válidas")
        confirm = input("¿Continuar? (s/n): ")
        if confirm.lower() == 's':
            success = success and run_command(
                'pytest tests/ -v -m integration',
                "Ejecutando tests de integración"
            )
    
    if test_type == "lint":
        # Linting
        success = success and run_command(
            'flake8 vet_app.py --max-line-length=127 --extend-ignore=E501',
            "Verificando calidad de código"
        )
    
    if test_type == "docker":
        # Tests en Docker
        print("\n🐳 Ejecutando tests en Docker...")
        success = success and run_command(
            'docker build -t vetcare-test .',
            "Construyendo imagen Docker"
        )
        
        if success:
            success = success and run_command(
                'docker run --rm vetcare-test pytest tests/ -v',
                "Ejecutando tests en contenedor"
            )
    
    # Resumen
    print(f"\n{'='*60}")
    if success:
        print("✅ Todos los tests pasaron exitosamente")
        print(f"{'='*60}\n")
        sys.exit(0)
    else:
        print("❌ Algunos tests fallaron")
        print(f"{'='*60}\n")
        sys.exit(1)


def show_help():
    """Mostrar ayuda"""
    help_text = """
🧪 VetCare Cloud - Test Runner

Uso:
    python run_tests.py [opción]

Opciones:
    all         - Ejecutar todos los tests (por defecto)
    unit        - Solo tests unitarios
    integration - Tests de integración (requiere credenciales)
    coverage    - Tests con reporte de cobertura
    lint        - Verificar calidad de código
    docker      - Ejecutar tests en Docker
    help        - Mostrar esta ayuda

Ejemplos:
    python run_tests.py
    python run_tests.py unit
    python run_tests.py coverage
    python run_tests.py docker

Para más información, ver: tests/README.md
"""
    print(help_text)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ["help", "-h", "--help"]:
        show_help()
    else:
        main()
