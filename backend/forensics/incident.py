import uuid
from datetime import datetime


def calculate_severity(attack_type, confidence):

    attack = attack_type.lower()

    if attack == "benign":
        return "LOW"

    if attack in ["spoofing", "recon"]:
        return "MEDIUM"

    if attack in ["dos", "ddos"]:
        return "HIGH"

    if attack in ["botnet", "ransomware"]:
        return "CRITICAL"

    if confidence >= 90:
        return "HIGH"

    return "MEDIUM"


def generate_timeline(case_id, timestamp):

    return [
        {"stage": "Attack Detected", "time": timestamp},
        {"stage": "Evidence Captured", "time": timestamp},
        {"stage": "Blockchain Logged", "time": timestamp},
        {"stage": "Incident Created", "time": timestamp},
        {"stage": "Investigation Started", "time": timestamp}
    ]


def create_incident(device_id, attack_type, confidence, block_hash):

    case_id = "CASE-" + str(uuid.uuid4())[:8].upper()

    severity = calculate_severity(attack_type, confidence)

    report = {
        "case_id": case_id,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "device_id": device_id,
        "attack_type": attack_type,
        "confidence": confidence,
        "severity": severity,
        "status": "UNDER INVESTIGATION",
        "block_hash": block_hash,
        "recommendation": "Verify device identity and isolate if necessary.",
        "timeline": generate_timeline(case_id, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    }

    return report