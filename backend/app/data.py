from __future__ import annotations

from pathlib import Path
from typing import List, Tuple

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler

from app.config import ATTACK_LABELS, DATASET_DIR, DEVICE_NAMES


FEATURE_COLUMNS = [
    "flow_duration",
    "packet_rate",
    "byte_rate",
    "src_port",
    "dst_port",
    "protocol",
    "syn_flag_count",
    "ack_flag_count",
    "fin_flag_count",
    "rst_flag_count",
]


def _load_ciciot_files() -> list[Path]:
    return sorted(DATASET_DIR.glob("*.csv"))


def _build_synthetic_ciciot_dataset(samples_per_device: int = 600) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    rows = []
    label_weights = np.array([0.35, 0.16, 0.14, 0.14, 0.12, 0.09])

    for device_idx, device_name in enumerate(DEVICE_NAMES):
        for sample_idx in range(samples_per_device):
            label = rng.choice(ATTACK_LABELS, p=label_weights)
            attack_factor = ATTACK_LABELS.index(label)

            flow_duration = max(1.0, rng.normal(200 + attack_factor * 45 + device_idx * 15, 35))
            packet_rate = max(1.0, rng.normal(25 + attack_factor * 8, 5))
            byte_rate = max(5.0, rng.normal(500 + attack_factor * 125, 90))
            src_port = int(rng.integers(1024, 65535))
            dst_port = int(rng.choice([53, 80, 123, 443, 1883, 5683, 8080]))
            protocol = int(rng.choice([1, 6, 17], p=[0.05, 0.7, 0.25]))
            syn_flag_count = max(0, int(rng.normal(1 + attack_factor * 1.6, 1.5)))
            ack_flag_count = max(0, int(rng.normal(3 + (5 - attack_factor) * 0.7, 1.5)))
            fin_flag_count = max(0, int(rng.normal(0.8 + device_idx * 0.1, 0.8)))
            rst_flag_count = max(0, int(rng.normal(attack_factor * 0.9, 0.8)))

            rows.append(
                {
                    "device_type": device_name,
                    "sample_id": f"{device_name.replace(' ', '_')}_{sample_idx}",
                    "flow_duration": flow_duration,
                    "packet_rate": packet_rate,
                    "byte_rate": byte_rate,
                    "src_port": src_port,
                    "dst_port": dst_port,
                    "protocol": protocol,
                    "syn_flag_count": syn_flag_count,
                    "ack_flag_count": ack_flag_count,
                    "fin_flag_count": fin_flag_count,
                    "rst_flag_count": rst_flag_count,
                    "label": label,
                }
            )

    dataset = pd.DataFrame(rows)
    output_path = DATASET_DIR / "ciciot2023_sample.csv"
    DATASET_DIR.mkdir(parents=True, exist_ok=True)
    dataset.to_csv(output_path, index=False)
    return dataset


def load_dataset() -> pd.DataFrame:
    csv_files = _load_ciciot_files()
    if not csv_files:
        return _build_synthetic_ciciot_dataset()

    frames = []
    for csv_file in csv_files:
        frame = pd.read_csv(csv_file)
        frames.append(frame)

    dataset = pd.concat(frames, ignore_index=True)
    if "device_type" not in dataset.columns:
        device_assignments = np.resize(np.array(DEVICE_NAMES), dataset.shape[0])
        dataset["device_type"] = device_assignments

    if "label" not in dataset.columns:
        candidate_labels = [col for col in dataset.columns if col.lower() in {"label", "attack_type", "attack", "class"}]
        if candidate_labels:
            dataset["label"] = dataset[candidate_labels[0]]
        else:
            raise ValueError("Dataset must contain a label column.")

    missing_features = [col for col in FEATURE_COLUMNS if col not in dataset.columns]
    if missing_features:
        synthetic = _build_synthetic_ciciot_dataset(samples_per_device=max(200, len(dataset) // 4))
        for feature in missing_features:
            dataset[feature] = synthetic[feature].iloc[: len(dataset)].to_numpy()

    return dataset


def preprocess_dataset() -> Tuple[List[dict], dict]:
    dataset = load_dataset().copy()
    dataset = dataset.replace([np.inf, -np.inf], np.nan)

    numeric_columns = [col for col in FEATURE_COLUMNS if col in dataset.columns]
    dataset[numeric_columns] = dataset[numeric_columns].fillna(dataset[numeric_columns].median())
    dataset["device_type"] = dataset["device_type"].fillna("Unknown Device")
    dataset["label"] = dataset["label"].fillna("Benign")

    label_encoder = LabelEncoder()
    y = label_encoder.fit_transform(dataset["label"].astype(str))

    X = dataset[numeric_columns].astype(float)
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    meta_columns = dataset[["device_type"]].copy()
    X_train, X_test, y_train, y_test, meta_train, meta_test = train_test_split(
        X_scaled,
        y,
        meta_columns,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )

    clients = []
    for device_name in DEVICE_NAMES:
        mask = meta_train["device_type"].astype(str).str.lower().eq(device_name.lower())
        client_X = X_train[mask.to_numpy()]
        client_y = y_train[mask.to_numpy()]
        if len(client_X) == 0:
            continue
        clients.append({"device_name": device_name, "X": client_X, "y": client_y})

    metadata = {
        "X_test": X_test,
        "y_test": y_test,
        "label_encoder": label_encoder,
        "feature_columns": numeric_columns,
        "class_names": label_encoder.classes_.tolist(),
        "test_devices": meta_test["device_type"].tolist(),
    }
    return clients, metadata
