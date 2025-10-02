# Iris Classification API - Multi-stage Docker Build
# Bu Dockerfile production-ready bir ML API container'ı oluşturur

# 1️⃣ Build Stage - Dependencies ve model hazırlığı
FROM python:3.11-slim as builder

# Metadata
LABEL maintainer="MLOps Team"
LABEL description="Iris Classification API - CI/CD Demo"
LABEL version="1.0.0"

# Build dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Python dependencies kurulumu
COPY config/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r /tmp/requirements.txt

# 2️⃣ Production Stage - Minimal runtime image
FROM python:3.11-slim as production

# Security: Non-root user oluştur
RUN groupadd --gid 1000 appgroup && \
    useradd --uid 1000 --gid appgroup --shell /bin/bash --create-home appuser

# Runtime dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Python packages'ları builder stage'den kopyala
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Uygulama dizini
WORKDIR /app

# Dosyaları kopyala
COPY src/ ./src/
COPY config/ ./config/

# Permissions
RUN chown -R appuser:appgroup /app
USER appuser

# Environment variables
ENV PYTHONPATH=/app/src
ENV PYTHONUNBUFFERED=1
ENV FLASK_APP=src/app.py
ENV FLASK_ENV=production
ENV PORT=5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:${PORT}/health || exit 1

# Port expose
EXPOSE ${PORT}

# Startup command
CMD ["python", "src/app.py"]