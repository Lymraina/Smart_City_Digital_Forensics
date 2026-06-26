# Blockchain-Enabled Federated Learning Framework for Privacy-Preserving Cyberattack Detection in Smart City IoT Networks

## 1. Project Overview

This project implements a complete full-stack research prototype for smart city cyberattack detection using federated learning. The system simulates four IoT clients, trains a shared intrusion-detection model with logistic regression, and exposes monitoring data through a FastAPI backend and a React dashboard. Blockchain and digital forensics are intentionally excluded so those modules can be integrated later by another team member.

## 2. Research Objectives

### Objective 1: Cyberattack Detection using Federated Learning

- Train a global intrusion-detection model from distributed client updates
- Detect attack classes from CICIoT2023-style network traffic
- Monitor attack events, device participation, and model performance

### Objective 2: Privacy Preservation using Federated Learning

- Keep raw network traffic on the local client
- Exchange only model parameters with the central aggregation server
- Log each communication round in `backend/communication_log.json`

## 3. System Architecture

```text
Frontend (React + Vite)
    |
    v
FastAPI API Layer
    |
    v
Federated Server (FedAvg Aggregation)
    |
    +--> Client 1: Traffic Camera
    +--> Client 2: Smart Meter
    +--> Client 3: Healthcare Sensor
    +--> Client 4: Parking Sensor
```

## 4. Federated Learning Workflow

1. Load and preprocess CICIoT2023 data.
2. Partition local training data across four simulated IoT devices.
3. Initialize a global logistic regression model.
4. Send global weights to every client.
5. Train client models locally without exporting raw data.
6. Collect client model parameters.
7. Aggregate client parameters using FedAvg.
8. Evaluate the updated global model.
9. Repeat for 10 communication rounds.
10. Export logs, metrics, and visualizations.

## 5. Privacy Preservation Strategy

- Raw traffic records never leave the client datasets.
- Only logistic regression parameters are exchanged with the server.
- Every round is written to `backend/communication_log.json` in the required format.
- The frontend privacy dashboard explicitly shows `Raw Data Shared = NO` and `Model Weights Shared = YES`.

## 6. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend stack:

- React.js
- Vite
- Axios
- React Router
- Chart.js

Frontend pages:

- Dashboard
- Attack Monitoring
- Privacy Dashboard
- Model Metrics
- Device View

## 7. Backend Setup

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Backend stack:

- Python
- FastAPI
- pandas
- scikit-learn
- matplotlib

## 8. Dataset Setup

Place CICIoT2023 CSV files inside `backend/dataset/`.

Expected behavior:

- If CICIoT2023 CSV files are present, the backend ingests and preprocesses them.
- If the directory is empty, the backend generates a runnable CICIoT2023-style synthetic dataset so the system remains fully executable for demo and development use.

Preprocessing pipeline:

- Handle missing values with median imputation
- Encode labels with `LabelEncoder`
- Scale features using `StandardScaler`
- Split into train and test subsets

## 9. Running Instructions

1. Start the backend:

```bash
cd backend
uvicorn main:app --reload
```

2. Start the frontend in a second terminal:

```bash
cd frontend
npm install
npm run dev
```

3. Open the Vite URL shown in the terminal, usually `http://127.0.0.1:5173`.

4. Use the `Run Federated Training` button to trigger a full 10-round federated training cycle.

## 10. API Documentation

### `GET /api/dashboard`

Returns:

```json
{
  "total_attacks": 50,
  "active_devices": 4,
  "accuracy": 97.2,
  "round": 10
}
```

### `GET /api/attacks`

Returns attack logs from `backend/attack_log.json`.

### `GET /api/privacy`

Returns communication-round logs from `backend/communication_log.json`.

### `GET /api/metrics`

Returns evaluation metrics and round-by-round history from `backend/metrics.json`.

### `POST /api/train`

Starts federated learning training and refreshes all generated outputs.

## 11. Sample Outputs

Generated backend artifacts:

- `backend/attack_log.json`
- `backend/communication_log.json`
- `backend/metrics.json`
- `backend/results/accuracy_vs_round.png`
- `backend/results/loss_vs_round.png`
- `backend/results/confusion_matrix.png`

Attack log format:

```json
[
  {
    "device_id": "Traffic_Camera_12",
    "attack": "Botnet",
    "confidence": 0.97,
    "timestamp": "2026-06-23 10:05:00"
  }
]
```

Communication log format:

```json
[
  {
    "round": 1,
    "raw_data_shared": false,
    "weights_shared": true
  }
]
```

Metrics format:

```json
{
  "accuracy": 97.2,
  "precision": 96.8,
  "recall": 95.9,
  "f1_score": 96.3
}
```

## 12. Future Blockchain Integration

This codebase intentionally leaves space for a future blockchain layer that can:

- register client participation,
- immutably store model update hashes,
- verify communication-round provenance,
- and coordinate trust across federated participants.

The future blockchain module can attach cleanly to the existing API and communication logging flow without changing the privacy-preserving federated learning design.
