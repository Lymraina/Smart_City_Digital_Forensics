# Backend

FastAPI backend for privacy-preserving cyberattack detection with federated learning across four simulated smart city IoT clients.

## Features

- CICIoT2023-compatible data loading from `dataset/`
- Automatic fallback dataset generation for runnable local demos
- Logistic Regression local models with FedAvg aggregation
- Communication privacy logging with no raw data exchange
- Attack log, metrics export, and visualization image generation

## Run

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

The API starts on `http://127.0.0.1:8000`.
