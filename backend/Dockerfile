FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/app:/app/backend:/app/backend/app

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt /tmp/requirements.txt
RUN pip install --upgrade pip && pip install -r /tmp/requirements.txt

COPY backend /app/backend
COPY scripts /app/scripts
COPY infra/scripts /app/infra/scripts
COPY data.yaml /app/data.yaml
COPY datasets/active_dataset.json /app/datasets/active_dataset.json
COPY datasets/mappings /app/datasets/mappings

RUN mkdir -p /app/storage /app/datasets/processed/ecovida-material-v1

WORKDIR /app/backend/app

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
