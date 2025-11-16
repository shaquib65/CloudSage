FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Work from backend root
WORKDIR /app/Backend

# Copy backend source
COPY Backend/ ./

# Install backend dependencies (from pyproject.toml)
RUN pip install --no-cache-dir .

# Make sure Python can see "shared" and "services"
ENV PYTHONPATH=/app/Backend

# Default CMD (overridden per-service in docker-compose)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
