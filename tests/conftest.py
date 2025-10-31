# Fixture compartido para todos los tests
import pytest
import os
from unittest.mock import MagicMock


@pytest.fixture(scope="session")
def test_env_vars():
    """Variables de entorno para tests"""
    return {
        'SKIP_STREAMLIT_TESTS': '1',
        'CI': os.getenv('CI', 'false')
    }


@pytest.fixture
def mock_supabase_client():
    """Cliente Supabase mockeado"""
    mock_client = MagicMock()
    mock_table = MagicMock()
    mock_client.table.return_value = mock_table
    return mock_client


@pytest.fixture
def mock_gemini_model():
    """Modelo Gemini mockeado"""
    mock_model = MagicMock()
    mock_response = MagicMock()
    mock_response.text = "Recomendación de prueba generada por IA"
    mock_model.generate_content.return_value = mock_response
    return mock_model


@pytest.fixture
def sample_mascota_data():
    """Datos de muestra de mascota"""
    return {
        'id': '123e4567-e89b-12d3-a456-426614174000',
        'nombre': 'Max',
        'especie': 'Perro',
        'raza': 'Labrador',
        'edad_años': 3,
        'peso_kg': 28.5,
        'dueño': 'Juan Pérez',
        'total_visitas': 5,
        'recordatorios_pendientes': 2
    }


@pytest.fixture
def sample_cliente_data():
    """Datos de muestra de cliente"""
    return {
        'id': '123e4567-e89b-12d3-a456-426614174001',
        'nombre': 'Juan Pérez',
        'email': 'juan@email.com',
        'telefono': '987654321',
        'direccion': 'Av. Test 123'
    }


@pytest.fixture
def sample_visita_data():
    """Datos de muestra de visita"""
    return {
        'id': '123e4567-e89b-12d3-a456-426614174002',
        'fecha_visita': '2025-10-31',
        'motivo': 'Control de rutina',
        'diagnostico': 'Mascota en buen estado',
        'peso_actual_kg': 28.5,
        'temperatura_c': 38.5,
        'veterinario': 'Dr. Test'
    }
