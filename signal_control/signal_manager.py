import time
from collections import deque


class SignalManager:
    """
    This module manages traffic signal states and priority logic.

    Why needed:
    - Keeps traffic logic separate from AI detection
    - Easy to explain: "Detection module + Signal module + Dashboard module"
    """

    def __init__(self, green_duration=10):
        self.green_duration = green_duration

        # Default signal states
        self.signals = {
            "Road A": "RED",
            "Road B": "RED",
            "Road C": "RED",
            "Road D": "RED"
        }

        self.priority_queue = deque()
        self.current_priority = None
        self.priority_start_time = None

    def get_priority_value(self, emergency_type):
        """
        Priority levels:
        Ambulance = 1 (highest)
        Fire Truck = 2
        Police = 3
        """
        if emergency_type == "Ambulance":
            return 1
        if emergency_type == "Fire Truck":
            return 2
        if emergency_type == "Police":
            return 3
        return 99

    def add_emergency(self, road, emergency_type):
        """
        Adds emergency to queue.
        """
        entry = {
            "road": road,
            "type": emergency_type,
            "priority": self.get_priority_value(emergency_type),
            "time": time.time()
        }

        self.priority_queue.append(entry)

    def select_next_emergency(self):
        """
        Select highest priority from queue.
        If same priority, select earliest detected.
        """

        if not self.priority_queue:
            return None

        # Sort queue by priority then time
        sorted_list = sorted(self.priority_queue, key=lambda x: (x["priority"], x["time"]))

        chosen = sorted_list[0]

        # Remove chosen from queue
        self.priority_queue = deque([x for x in self.priority_queue if x != chosen])

        return chosen

    def activate_priority(self, emergency):
        """
        Activates green signal for selected road.
        """
        road = emergency["road"]

        for r in self.signals:
            self.signals[r] = "RED"

        self.signals[road] = "GREEN"
        self.current_priority = emergency
        self.priority_start_time = time.time()

    def restore_normal(self):
        """
        Restore default signal state.
        """
        for r in self.signals:
            self.signals[r] = "RED"

        self.current_priority = None
        self.priority_start_time = None

    def update(self):
        """
        This should be called continuously.
        - If priority active, check timer
        - If expired, restore and pick next from queue
        """

        if self.current_priority:
            elapsed = time.time() - self.priority_start_time
            if elapsed >= self.green_duration:
                self.restore_normal()

        # If no current emergency, pick next
        if not self.current_priority and self.priority_queue:
            next_emergency = self.select_next_emergency()
            if next_emergency:
                self.activate_priority(next_emergency)

    def get_status(self):
        """
        Returns signal status dictionary.
        """
        return self.signals
