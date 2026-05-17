from fastapi import FastAPI, Response
from prometheus_client import Histogram, generate_latest, CONTENT_TYPE_LATEST
from prometheus_client import Counter
import time
import random

app = FastAPI()

# Задаем метрии для Prometeus
LATENCY_HISTOGRAM = Histogram(
    'request_latency_seconds', 
    'Request latency',
    buckets=(0.1, 0.3, 0.5, 0.8, 1.0, 1.5, 2.0, 5.0)
)
ERROR_COUNTER = Counter('request_errors_total', 'Total number of errors')

# Имитация предсказания
def predict(input_data: dict):
    # Зададим случайне время обабокти
    time.sleep(random.uniform(0.3, 0.8))
    # Сулчайным образом сгерерим ошибку
    if random.random() < 0.02:
        raise ValueError("Model inference failed")
    return {"prediction": random.random()}

@app.get("/metrics")
async def get_metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.post("/predict")
async def predict_endpoint(input_data: dict):
    start = time.time()
    try:
        result = predict(input_data)
        LATENCY_HISTOGRAM.observe(time.time() - start)
        return result
    except Exception as e:
        ERROR_COUNTER.inc()
        raise HTTPException(status_code=500, detail=str(e))