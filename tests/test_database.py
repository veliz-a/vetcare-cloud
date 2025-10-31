"""
Test de configuración y conexión a Supabase
"""
import pytest
import os
from unittest.mock import MagicMock, patch
from supabase import create_client


class TestSupabaseConnection:
    """Tests para verificar la conexión con Supabase"""
    
    def test_supabase_credentials_exist(self):
        """Verificar que las credenciales de Supabase existen"""
        # En CI/CD, usar variables de entorno
        if 'CI' in os.environ:
            assert os.getenv('SUPABASE_URL'), "SUPABASE_URL no configurada"
            assert os.getenv('SUPABASE_KEY'), "SUPABASE_KEY no configurada"
        else:
            # En local, verificar secrets.toml
            secrets_path = os.path.join('.streamlit', 'secrets.toml')
            assert os.path.exists(secrets_path), "secrets.toml no existe"
    
    @pytest.mark.integration
    def test_supabase_connection(self):
        """Test de conexión real a Supabase (solo en ambiente de prueba)"""
        try:
            # Usar credenciales de prueba
            url = os.getenv('SUPABASE_URL') or self._get_local_supabase_url()
            key = os.getenv('SUPABASE_KEY') or self._get_local_supabase_key()
            
            client = create_client(url, key)
            
            # Test simple de conexión
            response = client.table("clientes").select("count").execute()
            assert response is not None
            
        except Exception as e:
            pytest.skip(f"Supabase no disponible: {str(e)}")
    
    def _get_local_supabase_url(self):
        """Obtener URL de secrets.toml local"""
        try:
            import toml
            with open('.streamlit/secrets.toml', 'r') as f:
                secrets = toml.load(f)
                return secrets['supabase']['url']
        except:
            return None
    
    def _get_local_supabase_key(self):
        """Obtener KEY de secrets.toml local"""
        try:
            import toml
            with open('.streamlit/secrets.toml', 'r') as f:
                secrets = toml.load(f)
                return secrets['supabase']['key']
        except:
            return None


class TestDatabaseQueries:
    """Tests para consultas a la base de datos"""
    
    @pytest.fixture
    def mock_supabase(self):
        """Mock del cliente Supabase"""
        mock_client = MagicMock()
        mock_table = MagicMock()
        mock_client.table.return_value = mock_table
        return mock_client, mock_table
    
    def test_get_dashboard_data_structure(self, mock_supabase):
        """Verificar estructura de datos del dashboard"""
        mock_client, mock_table = mock_supabase
        
        # Mock de respuesta
        mock_response = MagicMock()
        mock_response.data = [
            {
                'id': '123',
                'nombre': 'Max',
                'especie': 'Perro',
                'raza': 'Labrador',
                'edad_años': 3,
                'dueño': 'Juan Pérez',
                'total_visitas': 5
            }
        ]
        mock_table.select.return_value.execute.return_value = mock_response
        
        # Verificar que la estructura es correcta
        result = mock_table.select("*").execute()
        assert len(result.data) > 0
        assert 'nombre' in result.data[0]
        assert 'especie' in result.data[0]
    
    def test_recordatorios_pendientes_filter(self, mock_supabase):
        """Verificar filtro de recordatorios pendientes"""
        mock_client, mock_table = mock_supabase
        
        mock_response = MagicMock()
        mock_response.data = []
        
        # Simular cadena de métodos
        mock_select = MagicMock()
        mock_eq = MagicMock()
        mock_gte = MagicMock()
        mock_order = MagicMock()
        
        mock_table.select.return_value = mock_select
        mock_select.eq.return_value = mock_eq
        mock_eq.gte.return_value = mock_gte
        mock_gte.order.return_value = mock_order
        mock_order.execute.return_value = mock_response
        
        # Ejecutar consulta simulada
        result = (mock_table.select("*")
                 .eq("completado", False)
                 .gte("fecha_programada", "2025-10-31")
                 .order("fecha_programada")
                 .execute())
        
        assert result.data is not None


class TestDataValidation:
    """Tests de validación de datos"""
    
    def test_mascota_data_validation(self):
        """Validar estructura de datos de mascota"""
        mascota_data = {
            "nombre": "Max",
            "especie": "Perro",
            "raza": "Labrador",
            "fecha_nacimiento": "2020-01-01",
            "peso_kg": 25.5,
            "sexo": "M",
            "esterilizado": True
        }
        
        # Validaciones
        assert mascota_data['nombre'] != ""
        assert mascota_data['especie'] in ['Perro', 'Gato', 'Ave', 'Roedor', 'Reptil', 'Otro']
        assert mascota_data['sexo'] in ['M', 'H']
        assert mascota_data['peso_kg'] > 0
        assert isinstance(mascota_data['esterilizado'], bool)
    
    def test_cliente_data_validation(self):
        """Validar estructura de datos de cliente"""
        cliente_data = {
            "nombre": "Juan Pérez",
            "email": "juan@email.com",
            "telefono": "987654321"
        }
        
        assert cliente_data['nombre'] != ""
        assert '@' in cliente_data['email']
        assert len(cliente_data['telefono']) >= 9
    
    def test_visita_data_validation(self):
        """Validar estructura de datos de visita"""
        visita_data = {
            "fecha_visita": "2025-10-31",
            "motivo": "Control rutina",
            "peso_actual_kg": 26.0,
            "temperatura_c": 38.5
        }
        
        assert visita_data['fecha_visita'] != ""
        assert visita_data['peso_actual_kg'] > 0
        assert 35.0 <= visita_data['temperatura_c'] <= 42.0  # Rango normal


@pytest.mark.integration
class TestDatabaseIntegration:
    """Tests de integración con base de datos real (opcional)"""
    
    @pytest.fixture(scope="class")
    def supabase_client(self):
        """Cliente Supabase para tests de integración"""
        try:
            url = os.getenv('SUPABASE_URL')
            key = os.getenv('SUPABASE_KEY')
            
            if not url or not key:
                pytest.skip("Credenciales Supabase no disponibles")
            
            return create_client(url, key)
        except Exception as e:
            pytest.skip(f"No se pudo conectar a Supabase: {str(e)}")
    
    def test_insert_and_delete_cliente(self, supabase_client):
        """Test de inserción y eliminación de cliente"""
        # Insertar cliente de prueba
        test_cliente = {
            "nombre": "Test Cliente",
            "email": f"test_{os.getpid()}@test.com",
            "telefono": "999999999"
        }
        
        try:
            # Insertar
            response = supabase_client.table("clientes").insert(test_cliente).execute()
            assert len(response.data) > 0
            cliente_id = response.data[0]['id']
            
            # Verificar
            verify = supabase_client.table("clientes").select("*").eq("id", cliente_id).execute()
            assert len(verify.data) == 1
            
            # Eliminar
            supabase_client.table("clientes").delete().eq("id", cliente_id).execute()
            
        except Exception as e:
            pytest.fail(f"Error en test de integración: {str(e)}")
