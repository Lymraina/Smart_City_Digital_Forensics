import random
import time

from backend.models.logistic_model import predict_attack
from backend.database.db import (
    insert_attack,
    insert_incident,
    update_device_status,
    reset_device_status,
    clear_old_logs
)
from blockchain import create_block, get_last_hash
from backend.forensics.incident import create_incident

print("=" * 50)
print("RUNNING SMART CITY INTEGRATION BRIDGE")
print("=" * 50)

device_types = [
    "Traffic Camera",
    "Smart Meter",
    "Healthcare Sensor",
    "Parking Sensor"
]

demo_counter = 0

while True:

    # -----------------------------
    # DEMO MODE CONTROL
    # -----------------------------
    demo_counter += 1

    cycle = demo_counter % 40

    if cycle < 15:
        demo_mode = "NORMAL"

    elif cycle < 22:
        demo_mode = "SUSPICIOUS"

    elif cycle < 32:
        demo_mode = "ATTACK"

    else:
        demo_mode = "INVESTIGATION"

    # -----------------------------
    # SAMPLE DATA GENERATION
    # -----------------------------
    sample = {
        "device_id": f"Device_{(demo_counter % 5) + 1}",
        "device_type": random.choice(device_types),

        "flow_duration": round(random.uniform(100, 1000), 2),
        "packet_rate": round(random.uniform(10, 100), 2),
        "byte_rate": round(random.uniform(500, 6000), 2),
        "src_port": random.randint(1000, 65000),
        "dst_port": random.randint(1, 1024),
        "protocol": random.randint(1, 17),
        "syn_flag_count": random.randint(0, 5),
        "ack_flag_count": random.randint(0, 5),
        "fin_flag_count": random.randint(0, 5),
        "rst_flag_count": random.randint(0, 5),
    }

    # -----------------------------
    # ML PREDICTION
    # -----------------------------
    result = predict_attack(
        sample["device_type"],
        sample["flow_duration"],
        sample["packet_rate"],
        sample["byte_rate"],
        sample["src_port"],
        sample["dst_port"],
        sample["protocol"],
        sample["syn_flag_count"],
        sample["ack_flag_count"],
        sample["fin_flag_count"],
        sample["rst_flag_count"]
    )

    # -----------------------------
    # OVERRIDE LOGIC FOR DEMO
    # -----------------------------
    if demo_mode == "NORMAL":
        result["attack"] = "Benign"
        result["confidence"] = random.uniform(0.92, 1.0)

    elif demo_mode == "SUSPICIOUS":
        result["attack"] = "Benign"
        result["confidence"] = random.uniform(0.70, 0.90)

    elif demo_mode == "ATTACK":
        result["attack"] = random.choice(["Spoofing", "DoS"])
        result["confidence"] = random.uniform(0.95, 1.0)

    elif demo_mode == "INVESTIGATION":
        result["attack"] = random.choice(["Spoofing", "DoS"])
        result["confidence"] = random.uniform(0.98, 1.0)

    # -----------------------------
    # ATTACK LOG DATA
    # -----------------------------
    data = {
        "device_id": sample["device_id"],
        "attack_type": result["attack"],
        "confidence": round(result["confidence"] * 100, 2),
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "demo_mode": demo_mode
    }

    # -----------------------------
    # DEVICE STATUS UPDATE
    # -----------------------------
    reset_device_status()
    if data["attack_type"].lower() != "benign":
        # keep previous status (no spam reset)
        update_device_status(
            data["device_id"],
            data["attack_type"]
        )

    # -----------------------------
    # BLOCKCHAIN
    # -----------------------------
    block = create_block(data, get_last_hash())
    data["block_hash"] = block["hash"]

    # -----------------------------
    # SAVE ATTACK LOG
    # -----------------------------
    insert_attack(data)
    clear_old_logs(150)

    # -----------------------------
    # CREATE INCIDENT ONLY FOR ATTACKS
    # -----------------------------
    if data["attack_type"].lower() != "benign":

        incident = create_incident(
            device_id=data["device_id"],
            attack_type=data["attack_type"],
            confidence=data["confidence"],
            block_hash=data["block_hash"]
        )

        insert_incident(incident)

        print("\n==============================")
        print(" DIGITAL FORENSICS INCIDENT")
        print("==============================")
        print(f"Case ID       : {incident['case_id']}")
        print(f"Device        : {incident['device_id']}")
        print(f"Attack        : {incident['attack_type']}")
        print(f"Severity      : {incident['severity']}")
        print(f"Confidence    : {incident['confidence']}%")
        print(f"Status        : {incident['status']}")
        print(f"Recommendation: {incident['recommendation']}")
        print(f"Blockchain    : {incident['block_hash'][:20]}...")
        print("==============================\n")

    else:
        print("Normal traffic detected.")

    time.sleep(2)