# enhanced_photon_detector.py - Production-grade detector modeling
import numpy as np
import queue
import logging
from typing import Tuple, Optional, Dict
from dataclasses import dataclass

@dataclass
class DetectorCalibration:
    """Device-specific calibration parameters"""
    afterpulse_probability: float = 0.05
    afterpulse_decay_time: float = 100e-9
    timing_jitter_sigma: float = 350e-12
    temperature_coefficient: float = 0.01

class EnhancedPhotonDetector:
    """Production-grade detector with afterpulsing and calibration"""
    
    def __init__(self, 
                 detector_type: str = 'SNSPD',
                 base_efficiency: float = 0.85,
                 dark_count_rate: float = 100,
                 dead_time: float = 10e-9):
        
        self.detector_type = detector_type
        self.base_efficiency = base_efficiency
        self.dark_count_rate = dark_count_rate
        self.dead_time = dead_time
        self.temperature = 4.0 if detector_type == 'SNSPD' else 293.0
        
        self.calibration = DetectorCalibration()
        self.last_detection_time = -float('inf')
        self.afterpulse_times = queue.Queue(maxsize=100)
        
        self.stats = {
            'total_detections': 0,
            'photon_detections': 0,
            'dark_counts': 0,
            'afterpulses': 0,
            'dead_time_losses': 0
        }
        
        self.efficiency = self._calculate_efficiency()
        print(f"Enhanced Detector: {self.efficiency:.1%} efficiency, afterpulsing enabled")
        
    def _calculate_efficiency(self) -> float:
        """Calculate temperature-dependent efficiency"""
        temp_factor = np.exp(-(self.temperature - 4.0) / 100.0)
        return self.base_efficiency * temp_factor
        
    def detect(self, photon_present: bool, current_time: float) -> Tuple[bool, Optional[float]]:
        """Detect photon with afterpulsing effects"""
        # Check dead time
        if current_time - self.last_detection_time < self.dead_time:
            self.stats['dead_time_losses'] += 1
            return False, None
        
        # Check for afterpulse
        is_afterpulse = False
        while not self.afterpulse_times.empty():
            ap_time = self.afterpulse_times.queue[0]
            if current_time - ap_time > self.calibration.afterpulse_decay_time * 10:
                self.afterpulse_times.get()
            elif current_time - ap_time < self.calibration.afterpulse_decay_time:
                if np.random.random() < self.calibration.afterpulse_probability:
                    is_afterpulse = True
                    self.afterpulse_times.get()
                break
            else:
                break
        
        # Dark count
        dark_count = np.random.random() < (self.dark_count_rate * 1e-9)
        
        # Real detection
        real_detection = photon_present and (np.random.random() < self.efficiency)
        
        if dark_count or real_detection or is_afterpulse:
            jitter = np.random.normal(0, self.calibration.timing_jitter_sigma)
            detection_time = current_time + jitter
            
            self.last_detection_time = detection_time
            self.stats['total_detections'] += 1
            
            if real_detection:
                self.stats['photon_detections'] += 1
                try:
                    self.afterpulse_times.put(detection_time)
                except:
                    pass
            elif dark_count:
                self.stats['dark_counts'] += 1
            elif is_afterpulse:
                self.stats['afterpulses'] += 1
                
            return True, detection_time
            
        return False, None
    
    def get_statistics(self) -> Dict:
        """Return detector performance statistics"""
        total = self.stats['total_detections']
        if total == 0:
            return self.stats
        
        return {
            **self.stats,
            'photon_rate': self.stats['photon_detections'] / total,
            'dark_count_rate': self.stats['dark_counts'] / total,
            'afterpulse_rate': self.stats['afterpulses'] / total
        }
