FROM python:3.12-slim

WORKDIR /app

# libgl1/libglib2.0-0: runtime deps for opencv-python-headless / mediapipe
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml ./
COPY apps/api ./apps/api
COPY services ./services
COPY workers ./workers

RUN pip install --no-cache-dir -e ".[dev]"

EXPOSE 8000

CMD ["uvicorn", "apps.api.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
