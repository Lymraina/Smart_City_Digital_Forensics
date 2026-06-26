import random
import time

from backend.models.logistic_model import predict_attack
from backend.database.db import insert_attack
from blockchain import create_block, get_last_hash

device_types = [
    "Traffic Camera",
    "Smart Meter",
    "Healthcare Sensor",
    "Parking Sensor"
]

while True:

    sample = {
        "device_id": f"Device_{random.randint(1,5)}",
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

    data = {
        "device_id": sample["device_id"],
        "attack_type": result["attack"],
        "confidence": round(result["confidence"] * 100, 2),
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
    }

    # Blockchain logging
    block = create_block(data, get_last_hash())
    data["block_hash"] = block["hash"]

    # Store in database
    insert_attack(data)

    print("=" * 60)
    print("New Attack Logged")
    print(f"Device      : {data['device_id']}")
    print(f"Type        : {sample['device_type']}")
    print(f"Prediction  : {data['attack_type']}")
    print(f"Confidence  : {data['confidence']}%")
    print(f"Blockchain  : {data['block_hash'][:16]}...")
    print("=" * 60)

    time.sleep(2)