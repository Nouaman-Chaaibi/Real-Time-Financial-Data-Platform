FROM python:3.10-slim

WORKDIR /app

COPY requirements-api.txt .
RUN pip install --no-cache-dir -r requirements-api.txt

COPY src/api ./src/api
COPY src/ml/__init__.py src/ml/features.py ./src/ml/
COPY model_export ./model_export

ENV MODEL_PATH=/app/model_export
ENV MODEL_VERSION=1

EXPOSE 8000
CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]