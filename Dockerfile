# Dockerfile para VetCare Cloud
FROM python:3.11-slim

WORKDIR /app

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copiar archivos de requisitos
COPY requirements.txt .

# Instalar dependencias de Python
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código de la aplicación
COPY vet_app.py .

# Crear directorio para configuración de Streamlit
RUN mkdir -p /root/.streamlit

# Copiar configuración de Streamlit (si existe)
COPY .streamlit /root/.streamlit/

# Exponer puerto de Streamlit
EXPOSE 8501

# Variable de entorno para configuración
ENV STREAMLIT_SERVER_PORT=8501
ENV STREAMLIT_SERVER_ADDRESS=0.0.0.0

# Health check
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

# Comando para ejecutar la aplicación
CMD ["streamlit", "run", "vet_app.py", "--server.port=8501", "--server.address=0.0.0.0"]