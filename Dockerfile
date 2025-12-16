FROM python:3.11-alpine

WORKDIR /app

# Dependencias necesarias
RUN pip install --no-cache-dir requests websocket-client

# Copiamos el script y lo renombramos a app.py
COPY Websocket_evolution.py /app/app.py

# Comando por defecto
CMD ["python", "app.py"]
