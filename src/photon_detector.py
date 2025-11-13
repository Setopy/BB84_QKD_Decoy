# photon_detector.py - FIXED VERSION
import numpy as np
import queue
import logging
from typing import Tuple, Optional

class PhotonDetector:
    """Models a realistic single-photon detector with improved efficiency"""
    def __init__(self, 
                 efficiency: float = 0.85,  # FIXED: Realistic 85% efficiency
                 dark_count_rate: float = 100,  # counts/second (more realistic)
                 dead_time: float = 10e-9,  # 10ns dead time (more realistic)
                 timing_jitter: float = 100e-12,  # 100ps jitter
                 sample_time: float = 1e-9,
                 max_buffer_size: int = 10000):
        
        self.efficiency = efficiency
        self.dark_count_rate = dark_count_rate
        self.dead_time = dead_time
        self.timing_jitter = timing_jitter
        self.sample_time = sample_time
        self.last_detection_time = -float('inf')  # Initialize to allow first detection
        self.temperature = 293.0  # Kelvin
        
        # Statistics tracking
        self.total_detections = 0
        self.dark_counts = 0
        self.photon_detections = 0
        
        print(f"Detector initialized: {efficiency*100:.1f}% efficiency, "
              f"{dark_count_rate} Hz dark count rate, {dead_time*1e9:.1f}ns dead time")
        
    def update_temperature(self, temp: float):
        """Update detector temperature and adjust parameters"""
        old_temp = self.temperature
        self.temperature = temp
        
        # Adjust efficiency based on temperature (realistic model)
        temp_factor = np.exp(-(temp - 293.0) / 50.0)  # Less severe temperature dependence
        self.efficiency = min(0.95, self.efficiency * temp_factor)  # Cap at 95%
        
        # Adjust dark count rate (increases with temperature)
        temp_factor_dark = np.exp((temp - 293.0) / 20.0)
        self.dark_count_rate *= temp_factor_dark
        
    def detect(self, photon_present: bool, current_time: float) -> Tuple[bool, Optional[float]]:
        """Attempt to detect a photon with realistic detector model"""
        
        # Check dead time constraint
        if current_time - self.last_detection_time < self.dead_time:
            return False, None
        
        detection_occurred = False
        detection_time = current_time
        
        # Calculate dark count probability for this time window
        dark_count_prob = self.dark_count_rate * self.sample_time
        dark_count = np.random.random() < dark_count_prob
        
        # Calculate photon detection probability
        photon_detection = False
        if photon_present:
            photon_detection = np.random.random() < self.efficiency
            
        # Determine if any detection occurred
        if dark_count or photon_detection:
            detection_occurred = True
            
            # Add timing jitter to detection time
            jitter = np.random.normal(0, self.timing_jitter)
            detection_time = current_time + jitter
            
            # Update statistics
            self.total_detections += 1
            if dark_count and not photon_detection:
                self.dark_counts += 1
            elif photon_detection:
                self.photon_detections += 1
                
            # Update last detection time
            self.last_detection_time = current_time
            
            return True, detection_time
            
        return False, None
    
    def get_statistics(self) -> dict:
        """Return detector performance statistics"""
        if self.total_detections == 0:
            return {
                'total_detections': 0,
                'dark_count_rate_measured': 0,
                'photon_detection_rate': 0,
                'dark_count_fraction': 0
            }
            
        return {
            'total_detections': self.total_detections,
            'photon_detections': self.photon_detections,
            'dark_counts': self.dark_counts,
            'dark_count_fraction': self.dark_counts / self.total_detections,
            'efficiency_estimated': self.photon_detections / max(1, self.photon_detections + self.dark_counts)
        }
    
    def reset_statistics(self):
        """Reset detection statistics"""
        self.total_detections = 0
        self.dark_counts = 0
        self.photon_detections = 0