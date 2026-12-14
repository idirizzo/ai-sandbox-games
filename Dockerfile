FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HEADLESS=1
RUN useradd -m -u 10001 appuser
WORKDIR /app
COPY generated_code/ ./generated_code/
USER appuser