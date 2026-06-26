from __future__ import annotations

from typing import Any, List

from pydantic import BaseModel


class DashboardResponse(BaseModel):
    total_attacks: int
    active_devices: int
    accuracy: float
    round: int


class AttackLogEntry(BaseModel):
    device_id: str
    attack: str
    confidence: float
    timestamp: str


class PrivacyLogEntry(BaseModel):
    round: int
    raw_data_shared: bool
    weights_shared: bool


class MetricsResponse(BaseModel):
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    confusion_matrix: List[List[int]]
    accuracy_history: List[float]
    loss_history: List[float]
    round_history: List[int]
    precision_history: List[float]
    recall_history: List[float]
    f1_history: List[float]
    class_names: List[str]


class TrainResponse(BaseModel):
    message: str
    rounds_completed: int
    dashboard: DashboardResponse
    metrics: MetricsResponse
    attacks: list[AttackLogEntry]
    privacy: list[PrivacyLogEntry]
    device_status: list[dict[str, Any]]
