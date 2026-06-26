from __future__ import annotations

import json
from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score

from app.config import (
    ATTACK_LOG_PATH,
    COMMUNICATION_LOG_PATH,
    DEVICE_NAMES,
    METRICS_PATH,
    NUM_ROUNDS,
    RESULTS_DIR,
)
from app.data import preprocess_dataset
from app.schemas import DashboardResponse, MetricsResponse, TrainResponse
from clients.federated_client import FederatedClient
from models.logistic_model import create_model, get_model_parameters, set_model_parameters
from server.fedavg import federated_average


def _json_default(value: Any) -> Any:
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, np.ndarray):
        return value.tolist()
    raise TypeError(f"Unsupported type: {type(value)}")


class TrainingState:
    def __init__(self) -> None:
        self.dashboard = {
            "total_attacks": 0,
            "active_devices": len(DEVICE_NAMES),
            "accuracy": 0.0,
            "round": 0,
        }
        self.attack_logs: list[dict[str, Any]] = []
        self.communication_logs: list[dict[str, Any]] = []
        self.metrics = {
            "accuracy": 0.0,
            "precision": 0.0,
            "recall": 0.0,
            "f1_score": 0.0,
            "confusion_matrix": [],
            "accuracy_history": [],
            "loss_history": [],
            "round_history": [],
            "precision_history": [],
            "recall_history": [],
            "f1_history": [],
            "class_names": [],
        }
        self.device_status = [
            {"name": "Traffic Camera", "deviceId": "Traffic_Camera_12", "status": "Idle", "samples": 0},
            {"name": "Smart Meter", "deviceId": "Smart_Meter_08", "status": "Idle", "samples": 0},
            {"name": "Healthcare Sensor", "deviceId": "Healthcare_Sensor_05", "status": "Idle", "samples": 0},
            {"name": "Parking Sensor", "deviceId": "Parking_Sensor_16", "status": "Idle", "samples": 0},
        ]
        self.last_trained_at: str | None = None


state = TrainingState()


@asynccontextmanager
async def lifespan(_: FastAPI):
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    _seed_artifacts()
    yield


app = FastAPI(
    title="Blockchain-Enabled Federated Learning Framework API",
    version="1.0.0",
    description="Privacy-preserving cyberattack detection in smart city IoT networks using federated learning.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def write_json(path: Path, payload: Any) -> None:
    path.write_text(json.dumps(payload, indent=2, default=_json_default), encoding="utf-8")


def read_json(path: Path, fallback: Any) -> Any:
    if not path.exists():
        return fallback
    return json.loads(path.read_text(encoding="utf-8"))


def sigmoid_loss(probabilities: np.ndarray, y_true: np.ndarray) -> float:
    epsilon = 1e-12
    probs = np.clip(probabilities, epsilon, 1 - epsilon)
    encoded = np.zeros_like(probs)
    encoded[np.arange(len(y_true)), y_true] = 1
    return float(-np.mean(np.sum(encoded * np.log(probs), axis=1)))


def plot_round_metric(filename: str, rounds: list[int], values: list[float], title: str, ylabel: str) -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(8, 5))
    plt.plot(rounds, values, marker="o", linewidth=2, color="#2563eb")
    plt.title(title)
    plt.xlabel("Communication Round")
    plt.ylabel(ylabel)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(RESULTS_DIR / filename)
    plt.close()


def plot_confusion(cm: np.ndarray, class_names: list[str]) -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", xticklabels=class_names, yticklabels=class_names)
    plt.title("Confusion Matrix")
    plt.xlabel("Predicted Label")
    plt.ylabel("True Label")
    plt.tight_layout()
    plt.savefig(RESULTS_DIR / "confusion_matrix.png")
    plt.close()


def _evaluate_model(model: LogisticRegression, X_test: np.ndarray, y_test: np.ndarray, class_names: list[str]) -> dict:
    predictions = model.predict(X_test)
    probabilities = model.predict_proba(X_test)
    metrics = {
        "accuracy": round(accuracy_score(y_test, predictions) * 100, 2),
        "precision": round(precision_score(y_test, predictions, average="weighted", zero_division=0) * 100, 2),
        "recall": round(recall_score(y_test, predictions, average="weighted", zero_division=0) * 100, 2),
        "f1_score": round(f1_score(y_test, predictions, average="weighted", zero_division=0) * 100, 2),
        "confusion_matrix": confusion_matrix(y_test, predictions).tolist(),
        "loss": round(sigmoid_loss(probabilities, y_test), 4),
        "predictions": predictions,
        "probabilities": probabilities,
        "class_names": class_names,
    }
    return metrics


def _generate_attack_logs(
    predictions: np.ndarray,
    probabilities: np.ndarray,
    class_names: list[str],
    sample_count: int = 50,
) -> list[dict[str, Any]]:
    logs = []
    base_time = datetime(2026, 6, 23, 10, 5, 0)
    device_ids = [
        "Traffic_Camera_12",
        "Smart_Meter_08",
        "Healthcare_Sensor_05",
        "Parking_Sensor_16",
    ]

    for idx in range(min(sample_count, len(predictions))):
        predicted_label = class_names[int(predictions[idx])]
        if predicted_label == "Benign":
            continue
        confidence = float(np.max(probabilities[idx]))
        logs.append(
            {
                "device_id": device_ids[idx % len(device_ids)],
                "attack": predicted_label,
                "confidence": round(confidence, 2),
                "timestamp": (base_time + timedelta(minutes=idx * 3)).strftime("%Y-%m-%d %H:%M:%S"),
            }
        )

    return logs


def _seed_artifacts() -> None:
    if ATTACK_LOG_PATH.exists() and COMMUNICATION_LOG_PATH.exists() and METRICS_PATH.exists():
        state.attack_logs = read_json(ATTACK_LOG_PATH, [])
        state.communication_logs = read_json(COMMUNICATION_LOG_PATH, [])
        state.metrics = read_json(METRICS_PATH, state.metrics)
        state.dashboard["total_attacks"] = len(state.attack_logs)
        state.dashboard["accuracy"] = state.metrics.get("accuracy", 0.0)
        state.dashboard["round"] = len(state.communication_logs)
        return

    train_federated_model()


def train_federated_model() -> dict[str, Any]:
    clients_data, metadata = preprocess_dataset()
    X_test = metadata["X_test"]
    y_test = metadata["y_test"]
    classes = np.array(list(range(len(metadata["class_names"]))))

    clients = [FederatedClient(item["device_name"], item["X"], item["y"], classes) for item in clients_data]
    global_model = create_model(num_classes=len(classes))

    bootstrap_X = np.vstack([client["X"][:1] for client in clients_data if len(client["X"]) > 0])
    bootstrap_y = classes[: len(bootstrap_X)]
    if len(bootstrap_X) < len(classes):
        bootstrap_X = np.vstack([client["X"][:1] for client in clients_data] * 2)[: len(classes)]
        bootstrap_y = classes
    else:
        bootstrap_y = classes
    global_model.fit(bootstrap_X, bootstrap_y)

    accuracy_history: list[float] = []
    loss_history: list[float] = []
    precision_history: list[float] = []
    recall_history: list[float] = []
    f1_history: list[float] = []
    round_history: list[int] = []
    communication_logs: list[dict[str, Any]] = []

    for round_number in range(1, NUM_ROUNDS + 1):
        global_parameters = get_model_parameters(global_model)
        round_updates = [client.train_round(global_parameters) for client in clients]
        aggregated_parameters = federated_average(round_updates)
        set_model_parameters(global_model, aggregated_parameters)

        evaluation = _evaluate_model(global_model, X_test, y_test, metadata["class_names"])
        round_history.append(round_number)
        accuracy_history.append(evaluation["accuracy"])
        loss_history.append(evaluation["loss"])
        precision_history.append(evaluation["precision"])
        recall_history.append(evaluation["recall"])
        f1_history.append(evaluation["f1_score"])
        communication_logs.append({"round": round_number, "raw_data_shared": False, "weights_shared": True})

    final_evaluation = _evaluate_model(global_model, X_test, y_test, metadata["class_names"])
    attack_logs = _generate_attack_logs(
        final_evaluation["predictions"],
        final_evaluation["probabilities"],
        metadata["class_names"],
    )

    plot_round_metric("accuracy_vs_round.png", round_history, accuracy_history, "Accuracy vs Round", "Accuracy (%)")
    plot_round_metric("loss_vs_round.png", round_history, loss_history, "Loss vs Round", "Cross-Entropy Loss")
    plot_confusion(np.array(final_evaluation["confusion_matrix"]), metadata["class_names"])

    metrics_payload = {
        "accuracy": final_evaluation["accuracy"],
        "precision": final_evaluation["precision"],
        "recall": final_evaluation["recall"],
        "f1_score": final_evaluation["f1_score"],
        "confusion_matrix": final_evaluation["confusion_matrix"],
        "accuracy_history": accuracy_history,
        "loss_history": loss_history,
        "round_history": round_history,
        "precision_history": precision_history,
        "recall_history": recall_history,
        "f1_history": f1_history,
        "class_names": metadata["class_names"],
    }

    write_json(ATTACK_LOG_PATH, attack_logs)
    write_json(COMMUNICATION_LOG_PATH, communication_logs)
    write_json(METRICS_PATH, metrics_payload)

    for device in state.device_status:
        client_match = next((item for item in clients_data if item["device_name"] == device["name"]), None)
        device["samples"] = int(len(client_match["X"])) if client_match else 0
        device["status"] = "Participating"

    state.attack_logs = attack_logs
    state.communication_logs = communication_logs
    state.metrics = metrics_payload
    state.dashboard = {
        "total_attacks": len(attack_logs),
        "active_devices": len(clients_data),
        "accuracy": final_evaluation["accuracy"],
        "round": NUM_ROUNDS,
    }
    state.last_trained_at = datetime.utcnow().isoformat()

    return {
        "dashboard": state.dashboard,
        "metrics": state.metrics,
        "attacks": state.attack_logs,
        "privacy": state.communication_logs,
        "device_status": state.device_status,
    }


@app.get("/api/dashboard", response_model=DashboardResponse)
def get_dashboard() -> dict[str, Any]:
    return state.dashboard


@app.get("/api/attacks")
def get_attacks() -> list[dict[str, Any]]:
    return state.attack_logs


@app.get("/api/privacy")
def get_privacy() -> list[dict[str, Any]]:
    return state.communication_logs


@app.get("/api/metrics", response_model=MetricsResponse)
def get_metrics() -> dict[str, Any]:
    return state.metrics


@app.get("/api/devices")
def get_devices() -> list[dict[str, Any]]:
    return state.device_status


@app.post("/api/train", response_model=TrainResponse)
def train() -> dict[str, Any]:
    result = train_federated_model()
    return {
        "message": "Federated learning training completed successfully.",
        "rounds_completed": NUM_ROUNDS,
        **result,
    }
