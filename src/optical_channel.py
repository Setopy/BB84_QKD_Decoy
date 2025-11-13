# optical_channel.py - FIXED FREE-SPACE VERSION
import numpy as np
from typing import Optional

class OpticalChannel:
    """Models realistic optical channel with corrected loss calculations"""
    def __init__(self, 
                 length_km: float,
                 implementation: str = 'fiber',
                 temp: float = 293.0):
        self.length = length_km
        self.implementation = implementation
        self.temperature = temp
        
        if implementation == 'fiber':
            self.loss_db_per_km = 0.2
            self.pmd_ps_per_km = 0.1
            self.chromatic_dispersion = 17.0
            self.polarization_drift_rate = 0.1
        else:
            self.loss_db_per_km = 0.2
            self.turbulence_strength = 1e-15
            self.beam_divergence = 5e-6
            self.pointing_loss_db = 1.0
            
        self.setup_channel()
        
    def setup_channel(self):
        total_loss_db = self.loss_db_per_km * self.length
        
        if self.implementation == 'fiber':
            self.transmission_prob = 10**(-total_loss_db / 10)
            self.total_loss_db = total_loss_db
            self.loss_temp_coeff = 0.0003
            temp_loss_db = self.loss_temp_coeff * self.length * (self.temperature - 293.0)
            temp_transmission = 10**(-temp_loss_db / 10)
            self.transmission_prob *= temp_transmission
            self.total_pmd = self.pmd_ps_per_km * np.sqrt(self.length)
            self.total_dispersion = self.chromatic_dispersion * self.length
        else:
            atmospheric_transmission = 10**(-total_loss_db / 10)
            receiver_aperture_m = 0.1
            beam_radius_m = self.length * 1000 * self.beam_divergence
            geometric_efficiency = min(1.0, (receiver_aperture_m / (2 * beam_radius_m))**2)
            pointing_transmission = 10**(-self.pointing_loss_db / 10)
            self.transmission_prob = atmospheric_transmission * geometric_efficiency * pointing_transmission
            self.total_loss_db = -10 * np.log10(self.transmission_prob)
            wavelength = 1550e-9
            k = 2 * np.pi / wavelength
            self.r0 = (0.423 * k**2 * self.turbulence_strength * self.length * 1000)**(-3/5)
        
        print(f"Channel setup: {self.total_loss_db:.1f} dB loss, {self.transmission_prob:.6f} transmission prob")
            
    def propagate(self, photon_state: np.ndarray, current_time: float):
        if np.random.random() > self.transmission_prob:
            return None
            
        if self.implementation == 'fiber':
            drift_angle = self.polarization_drift_rate * current_time * 1e-6
            rotation_matrix = np.array([[np.cos(drift_angle), -np.sin(drift_angle)], [np.sin(drift_angle), np.cos(drift_angle)]])
            photon_state = rotation_matrix @ photon_state
            pmd_phase = np.random.normal(0, 0.1)
            pmd_matrix = np.array([[1, 0], [0, np.exp(1j * pmd_phase)]])
            photon_state = pmd_matrix @ photon_state
        else:
            if hasattr(self, 'r0') and self.r0 > 0:
                wavelength = 1550e-9
                phase_error = np.random.normal(0, wavelength / (self.r0 * 100))
                turb_matrix = np.array([[1, 0], [0, np.exp(1j * phase_error)]])
                photon_state = turb_matrix @ photon_state
            
        return photon_state
