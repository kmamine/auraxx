FROM python:3.12-slim

WORKDIR /app

# libgl1/libglib2.0-0: runtime deps for opencv-python-headless / mediapipe.
# libegl1/libgles2/libsm6/libxext6/libxrender1: mediapipe's Tasks API
# (FaceLandmarker/FaceDetector, see services/pipeline/landmarks/extractor.py)
# dlopen's a chain of GL/EGL shared libs from its native bindings even for
# CPU-only inference. Confirmed by real-container testing — libgl1 alone
# produced "OSError: libEGL.so.1: cannot open shared object file"; adding
# only libegl1 then surfaced "libGLESv2.so.2: cannot open shared object
# file" next. Installing the full common set here up front rather than
# continuing to discover these one at a time.
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libgl1 libglib2.0-0 libegl1 libgles2 libsm6 libxext6 libxrender1 \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml ./
COPY apps/api ./apps/api
COPY services ./services
COPY workers ./workers

RUN pip install --no-cache-dir -e ".[dev]"

EXPOSE 8000

CMD ["uvicorn", "apps.api.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
