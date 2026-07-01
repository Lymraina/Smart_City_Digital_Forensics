latest_incident = None


def save_incident(incident):
    global latest_incident
    latest_incident = incident


def get_latest_incident():
    return latest_incident
