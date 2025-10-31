import google.generativeai as genai

# Configurar API key
genai.configure(api_key='AIzaSyANTdLmtIKWUKSRK0ELjkIIzFjmV6sG8TI')

print("=" * 60)
print("MODELOS GEMINI DISPONIBLES")
print("=" * 60)

# Listar todos los modelos
models = genai.list_models()

print("\nModelos que soportan generateContent:")
print("-" * 60)
for m in models:
    if 'generateContent' in m.supported_generation_methods:
        print(f"✓ {m.name}")
        print(f"  Display Name: {m.display_name}")
        print(f"  Métodos: {', '.join(m.supported_generation_methods)}")
        print()

print("=" * 60)
