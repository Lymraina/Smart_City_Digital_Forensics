import random

devices = [
    {
        "device_id": "Device_1",
        "name": "Traffic Camera",
        "location": "Junction A"
    },
    {
        "device_id": "Device_2",
        "name": "Smart Meter",
        "location": "Block B"
    },
    {
        "device_id": "Device_3",
        "name": "Healthcare Sensor",
        "location": "City Hospital"
    },
    {
        "device_id": "Device_4",
        "name": "Parking Sensor",
        "location": "Parking Zone A"
    },
    {
        "device_id": "Device_5",
        "name": "Street Light Controller",
        "location": "Main Road"
    }
]

# remembers which device is currently attacked
current_attack = None


def set_attack(device_id):

    global current_attack

    current_attack = device_id


def clear_attack():

    global current_attack

    current_attack = None


def get_devices():

    device_list = []

    for d in devices:

        status = "ONLINE"
        cpu = random.randint(12, 28)
        traffic = random.randint(80, 220)
        risk = "LOW"

        if d["device_id"] == current_attack:

            status = "UNDER ATTACK"
            cpu = random.randint(88, 99)
            traffic = random.randint(4500, 9000)
            risk = "HIGH"

        device_list.append({

            "device_id": d["device_id"],
            "name": d["name"],
            "location": d["location"],
            "status": status,
            "cpu": cpu,
            "network": traffic,
            "risk": risk

        })

    return device_list