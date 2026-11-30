FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ /app/
COPY dataset/ /dataset/
ENV GEO_DIR=/dataset/geo DEMO_DATASET_PATH=/dataset/raw/synthetic_grievances.csv EVAL_DATASET_PATH=/dataset/evaluation/labeled_test_data.csv
EXPOSE 8000
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
