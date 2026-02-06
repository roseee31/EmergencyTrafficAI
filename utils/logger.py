import os
import csv
from datetime import datetime


class EventLogger:
    """
    Stores detection + signal events into CSV logs.

    Why needed:
    - Shows proof of system execution
    - Useful for evaluation + report screenshots
    """

    def __init__(self, log_file="logs/events.csv"):
        self.log_file = log_file
        os.makedirs("logs", exist_ok=True)

        if not os.path.exists(self.log_file):
            with open(self.log_file, mode="w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["timestamp", "event", "vehicle_type", "road", "action"])

    def log(self, event, vehicle_type=None, road=None, action=None):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        with open(self.log_file, mode="a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([timestamp, event, vehicle_type, road, action])
