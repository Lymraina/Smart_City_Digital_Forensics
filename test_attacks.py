import requests
import time

url = "http://127.0.0.1:50522/ingest"

for i in range(10):
    data = {
        "device_id": f"Smart_Device_{i}",
        "attack_type": "DDoS",
        "confidence": 0.80 + (i * 0.01),
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
    }

    response = requests.post(url, json=data)
    print(f"Sent attack {i+1}:", response.json())

    time.sleep(1)  # 1 second gap (so dashboard updates nicely)