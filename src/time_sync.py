# time_sync.py
import time

class TimeSync:
    """Handles clock synchronization between parties"""
    def __init__(self, drift_rate: float = 1e-9):
        self.drift_rate = drift_rate
        self.last_sync = time.time()
        self.offset = 0.0
        self.sync_interval = 1.0  # Sync every second
        
    def sync(self):
        """Perform clock synchronization"""
        current_time = time.time()
        elapsed = current_time - self.last_sync
        self.offset = elapsed * self.drift_rate
        self.last_sync = current_time
        
    def get_time(self) -> float:
        """Get current synchronized time"""
        if time.time() - self.last_sync > self.sync_interval:
            self.sync()
        return time.time() + self.offset
