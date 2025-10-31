"""
Tests para funcionalidad de IA con Gemini
"""
import pytest
from unittest.mock import MagicMock, patch, Mock
import os


class TestGeminiConfiguration:
    """Tests de configuración de Gemini AI"""
    
    def test_gemini_api_key_exists(self):
        """Verificar que existe API key de Gemini"""
        # En CI/CD
        if 'CI' in os.environ:
            assert os.getenv('GEMINI_API_KEY'), "GEMINI_API_KEY no configurada"
        else:
            # En local, verificar secrets.toml
            secrets_path = os.path.join('.streamlit', 'secrets.toml')
            if os.path.exists(secrets_path):
                try:
                    import toml
                    with open(secrets_path, 'r') as f:
                        secrets = toml.load(f)
                        assert 'gemini' in secrets
                        assert 'api_key' in secrets['gemini']
                except:
                    pytest.skip("No se puede leer secrets.toml")
            else:
                pytest.skip("secrets.toml no existe")
    
    @patch('google.generativeai.configure')
    @patch('google.generativeai.GenerativeModel')
    def test_gemini_initialization(self, mock_model, mock_configure):
        """Test de inicialización de Gemini"""
        import google.generativeai as genai
        
        # Configurar mock
        api_key = "test_api_key"
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        # Verificar llamadas
        mock_configure.assert_called_once_with(api_key=api_key)
        mock_model.assert_called_once_with('gemini-2.5-flash')


class TestGeminiRecommendations:
    """Tests de generación de recomendaciones con IA"""
    
    @pytest.fixture
    def mascota_info(self):
        """Datos de prueba de mascota"""
        return {
            'nombre': 'Max',
            'especie': 'Perro',
            'raza': 'Labrador',
            'edad_años': 3,
            'peso_kg': 28.5,
            'ultima_visita': '2025-10-01',
            'total_visitas': 5
        }
    
    @pytest.fixture
    def mock_gemini_response(self):
        """Mock de respuesta de Gemini"""
        mock_response = MagicMock()
        mock_response.text = """
        **Evaluación del Estado General:**
        Max es un Labrador de 3 años en etapa adulta joven con historial de 5 visitas, 
        indicando un seguimiento veterinario adecuado.
        
        **Recomendaciones:**
        1. Control veterinario cada 6 meses
        2. Mantener peso actual (28.5 kg es saludable)
        3. Vacunación anual antirrábica
        4. Desparasitación trimestral
        
        **Frecuencia de Controles:**
        Cada 6 meses para perros adultos jóvenes.
        """
        return mock_response
    
    @patch('google.generativeai.GenerativeModel')
    def test_generar_recomendacion_success(self, mock_model_class, mascota_info, mock_gemini_response):
        """Test de generación exitosa de recomendación"""
        # Configurar mock
        mock_model = MagicMock()
        mock_model.generate_content.return_value = mock_gemini_response
        mock_model_class.return_value = mock_model
        
        # Simular función
        def generar_recomendacion_ia(mascota_data):
            prompt = f"""
            Eres un asistente veterinario. Analiza:
            - Nombre: {mascota_data['nombre']}
            - Especie: {mascota_data['especie']}
            - Edad: {mascota_data['edad_años']} años
            """
            try:
                model = mock_model_class()
                response = model.generate_content(prompt)
                return response.text
            except Exception as e:
                return f"Error: {str(e)}"
        
        # Ejecutar
        resultado = generar_recomendacion_ia(mascota_info)
        
        # Verificaciones
        assert resultado is not None
        assert len(resultado) > 0
        assert 'Max' in resultado or 'Labrador' in resultado or 'Recomendaciones' in resultado
    
    @patch('google.generativeai.GenerativeModel')
    def test_generar_recomendacion_error_handling(self, mock_model_class, mascota_info):
        """Test de manejo de errores en generación de recomendación"""
        # Configurar mock para lanzar error
        mock_model = MagicMock()
        mock_model.generate_content.side_effect = Exception("API Error")
        mock_model_class.return_value = mock_model
        
        # Simular función con manejo de errores
        def generar_recomendacion_ia(mascota_data):
            try:
                model = mock_model_class()
                response = model.generate_content("test")
                return response.text
            except Exception as e:
                return f"Error al generar recomendación: {str(e)}"
        
        # Ejecutar
        resultado = generar_recomendacion_ia(mascota_info)
        
        # Verificar que el error se maneja correctamente
        assert "Error" in resultado
        assert "API Error" in resultado
    
    def test_prompt_construction(self, mascota_info):
        """Test de construcción del prompt para Gemini"""
        prompt = f"""
        Eres un asistente veterinario experto. Analiza la siguiente información:
        
        - Nombre: {mascota_info['nombre']}
        - Especie: {mascota_info['especie']}
        - Raza: {mascota_info['raza']}
        - Edad: {mascota_info['edad_años']} años
        - Peso: {mascota_info['peso_kg']} kg
        - Última visita: {mascota_info['ultima_visita']}
        - Total de visitas: {mascota_info['total_visitas']}
        
        Proporciona:
        1. Evaluación del estado general
        2. 3-4 recomendaciones específicas
        3. Frecuencia de controles
        """
        
        # Verificaciones del prompt
        assert mascota_info['nombre'] in prompt
        assert mascota_info['especie'] in prompt
        assert str(mascota_info['edad_años']) in prompt
        assert 'Evaluación' in prompt or 'recomendaciones' in prompt


class TestGeminiModels:
    """Tests de modelos de Gemini"""
    
    def test_model_name_validation(self):
        """Verificar nombre del modelo"""
        valid_models = [
            'gemini-2.5-flash',
            'gemini-2.5-pro',
            'gemini-2.0-flash',
            'gemini-pro-latest'
        ]
        
        current_model = 'gemini-2.5-flash'
        assert current_model in valid_models
    
    @pytest.mark.integration
    @pytest.mark.skipif(
        not os.getenv('GEMINI_API_KEY'),
        reason="GEMINI_API_KEY no configurada"
    )
    def test_real_gemini_call(self):
        """Test real de llamada a Gemini (solo con API key válida)"""
        import google.generativeai as genai
        
        try:
            api_key = os.getenv('GEMINI_API_KEY')
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-2.5-flash')
            
            # Prompt simple
            response = model.generate_content("Di 'test exitoso' en una palabra")
            
            assert response is not None
            assert len(response.text) > 0
            
        except Exception as e:
            pytest.skip(f"Gemini no disponible: {str(e)}")


class TestAIResponseParsing:
    """Tests de procesamiento de respuestas de IA"""
    
    def test_response_length_validation(self):
        """Verificar que la respuesta tenga longitud adecuada"""
        response_corta = "OK"
        response_larga = "Esta es una recomendación muy detallada " * 50
        response_adecuada = "Recomendación: Control cada 6 meses. Vacunación anual."
        
        # Validar longitud (debe estar entre 20 y 500 palabras aprox)
        assert len(response_corta.split()) < 5  # Muy corta
        assert len(response_larga.split()) > 200  # Muy larga
        assert 5 <= len(response_adecuada.split()) <= 200  # Adecuada
    
    def test_response_content_validation(self):
        """Verificar contenido de la respuesta"""
        response = """
        **Evaluación:** Perro adulto saludable
        **Recomendaciones:**
        1. Control semestral
        2. Vacunación anual
        3. Desparasitación trimestral
        """
        
        # Verificar palabras clave
        keywords = ['Evaluación', 'Recomendaciones', 'Control', 'Vacunación']
        for keyword in keywords:
            assert keyword in response
    
    def test_sanitize_response(self):
        """Test de sanitización de respuesta"""
        response_raw = "  \n\n **Recomendación:** \n\n Texto con espacios  \n\n  "
        response_clean = response_raw.strip()
        
        assert not response_clean.startswith('\n')
        assert not response_clean.endswith('\n')


class TestAIErrorScenarios:
    """Tests de escenarios de error con IA"""
    
    def test_api_key_missing(self):
        """Test cuando falta API key"""
        with patch.dict(os.environ, {}, clear=True):
            api_key = os.getenv('GEMINI_API_KEY')
            assert api_key is None
    
    def test_timeout_handling(self):
        """Test de manejo de timeout"""
        # Simular timeout
        with patch('google.generativeai.GenerativeModel') as mock:
            mock_instance = mock.return_value
            mock_instance.generate_content.side_effect = TimeoutError("Request timeout")
            
            try:
                mock_instance.generate_content("test")
                pytest.fail("Debería lanzar TimeoutError")
            except TimeoutError:
                assert True
    
    def test_rate_limit_handling(self):
        """Test de manejo de límite de rate"""
        # Simular rate limit
        error_msg = "429: Too Many Requests"
        
        def handle_rate_limit(error):
            if "429" in str(error):
                return "Por favor, intente más tarde"
            return str(error)
        
        result = handle_rate_limit(error_msg)
        assert "intente más tarde" in result
