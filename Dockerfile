# Imagen base oficial y ligera de Python
FROM python:3.12-slim

# Directorio de trabajo dentro del contenedor
WORKDIR /app

# Primero solo las dependencias: así Docker reutiliza esta capa en caché
COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Luego el código de la aplicación
COPY app/ .

# Puerto interno donde escucha Flask (documentativo)
EXPOSE 5000

# Comando que se ejecuta al iniciar el contenedor
CMD ["python", "app.py"]
