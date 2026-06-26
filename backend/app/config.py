from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "dataset"
RESULTS_DIR = BASE_DIR / "results"

ATTACK_LOG_PATH = BASE_DIR / "attack_log.json"
COMMUNICATION_LOG_PATH = BASE_DIR / "communication_log.json"
METRICS_PATH = BASE_DIR / "metrics.json"

DEVICE_NAMES = [
    "Traffic Camera",
    "Smart Meter",
    "Healthcare Sensor",
    "Parking Sensor",
]

ATTACK_LABELS = [
    "Benign",
    "Botnet",
    "DDoS",
    "DoS",
    "Reconnaissance",
    "Spoofing",
]

NUM_ROUNDS = 10
