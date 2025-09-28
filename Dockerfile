## Parent image
# Usa una imagen base oficial de Python 3.10 sobre Debian "slim" (más ligera).
FROM python:3.10-slim

## Essential environment variables
# No escribir archivos .pyc y enviar logs sin buffer para verlos al instante.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

## Work directory inside the docker container
# Define /app como directorio de trabajo dentro del contenedor.
WORKDIR /app

## Installing system dependancies
# Actualiza índices de APT, instala dependencias de compilación y curl, y limpia cachés para reducir la imagen.
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

## Copying ur all contents from local to app
# Copia todo el contenido del contexto de build (tu carpeta local) a /app en la imagen.
COPY . .

## Run setup.py
# Instala tu paquete en modo editable (-e) usando setup.py/pyproject; sin caché de pip para achicar la imagen.
RUN pip install --no-cache-dir -e .

# Used PORTS
# Expone el puerto 5000 (p. ej., apps Flask). Es informativo para orquestadores como Docker/Compose/K8s.
EXPOSE 5000

# Run the app 
# Comando por defecto al iniciar el contenedor: ejecutar app.py con Python.
CMD ["python", "app.py"]
