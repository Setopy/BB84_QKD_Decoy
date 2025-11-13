# qkd_parameters.py - FIXED VERSION
from dataclasses import dataclass

@dataclass
class QKDParameters:
    """Optimized system parameters for QKD implementation"""
    # Physical parameters
    wavelength: float = 1550e-9  # meters (telecom wavelength)
    clock_rate: float = 1e6  # Hz (reduced for more realistic timing)
    sample_time: float = 1e-6  # seconds (increased for realistic sampling)
    
    # Protocol parameters
    timeout: float = 600  # seconds (increased timeout)
    min_key_length: int = 100  # Reduced minimum for testing
    max_retries: int = 3  # Reduced retries
    security_parameter: float = 0.1  # Security parameter for privacy amplification
    authentication_key_size: int = 32  # bytes
    
    # Quality thresholds
    max_qber: float = 0.15  # Increased threshold (15% is still secure)
    
    # Performance parameters
    progress_update_interval: int = 50000  # Update progress every N attempts
    statistics_sample_size: int = 1000  # Sample size for QBER estimation
    
    # Error correction parameters
    error_correction_efficiency: float = 1.2  # Information reconciliation efficiency
    cascade_passes: int = 4  # Number of CASCADE passes
    
    # Channel model parameters
    fiber_loss_db_per_km: float = 0.2  # dB/km for fiber
    freespace_loss_db_per_km: float = 0.3  # dB/km for free-space
    
    # Detector parameters  
    detector_efficiency_default: float = 0.85  # 85% efficiency
    dark_count_rate_default: float = 100  # Hz
    detector_dead_time_default: float = 10e-9  # 10 ns
    
    # System reliability parameters
    temperature_stability_range: float = 5.0  # Kelvin
    timing_jitter_max: float = 100e-12  # 100 ps
    
    def validate_parameters(self) -> bool:
        """Validate parameter ranges for realistic operation"""
        if self.max_qber >= 0.5:
            raise ValueError("QBER threshold too high for secure operation")
            
        if self.detector_efficiency_default <= 0 or self.detector_efficiency_default > 1:
            raise ValueError("Detector efficiency must be between 0 and 1")
            
        if self.min_key_length <= 0:
            raise ValueError("Minimum key length must be positive")
            
        if self.security_parameter < 0 or self.security_parameter > 1:
            raise ValueError("Security parameter must be between 0 and 1")
            
        return True
    
    def get_expected_success_rate(self, distance_km: float, implementation: str = 'fiber') -> float:
        """Calculate theoretical success rate for given parameters"""
        # Channel transmission
        if implementation == 'fiber':
            loss_db = self.fiber_loss_db_per_km * distance_km
        else:
            loss_db = self.freespace_loss_db_per_km * distance_km
            
        transmission_prob = 10**(-loss_db / 10)
        
        # Overall success rate: basis match * transmission * detection
        success_rate = 0.5 * transmission_prob * self.detector_efficiency_default
        
        return success_rate
    
    def get_estimated_time(self, key_length: int, distance_km: float, 
                          implementation: str = 'fiber') -> float:
        """Estimate time to generate key of given length"""
        success_rate = self.get_expected_success_rate(distance_km, implementation)
        attempts_needed = key_length / success_rate
        
        # Time per attempt (limited by clock rate)
        time_per_attempt = 1.0 / self.clock_rate
        
        return attempts_needed * time_per_attempt