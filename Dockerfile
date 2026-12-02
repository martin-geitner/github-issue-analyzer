FROM python:3.12-slim AS base

WORKDIR /app

# Copy pyproject.toml first for better layer caching
COPY pyproject.toml .

# Install the package with all dependencies
RUN pip install --no-cache-dir .

COPY app/ ./app
COPY tests/ ./tests


FROM base AS test

CMD ["pytest"]


FROM base AS production

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]