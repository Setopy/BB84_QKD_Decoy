# decoy_state_protocol.py - Security against PNS attacks
import numpy as np
import logging
from typing import Dict, Tuple
from enum import Enum

class PulseType(Enum):
    SIGNAL = "signal"
    DECOY = "decoy"
    VACUUM = "vacuum"

class DecoyStateProtocol:
    """Decoy state QKD for enhanced security"""
    
    def __init__(self, 
                 signal_intensity: float = 0.5,
                 decoy_intensity: float = 0.1,
                 vacuum_prob: float = 0.1):
        
        self.signal_mu = signal_intensity
        self.decoy_mu = decoy_intensity
        self.vacuum_prob = vacuum_prob
        
        self.pulse_probs = {
            PulseType.SIGNAL: 0.7,
            PulseType.DECOY: 0.2,
            PulseType.VACUUM: 0.1
        }
        
        self.statistics = {
            'signal_sent': 0,
            'decoy_sent': 0,
            'vacuum_sent': 0,
            'signal_detected': 0,
            'decoy_detected': 0,
            'vacuum_detected': 0
        }
        
        print(f"Decoy State Protocol: signal={signal_intensity}, decoy={decoy_intensity}")
    
    def select_pulse_type(self) -> PulseType:
        """Randomly select pulse type based on probabilities"""
        rand = np.random.random()
        if rand < self.pulse_probs[PulseType.VACUUM]:
            return PulseType.VACUUM
        elif rand < self.pulse_probs[PulseType.VACUUM] + self.pulse_probs[PulseType.DECOY]:
            return PulseType.DECOY
        else:
            return PulseType.SIGNAL
    
    def get_intensity(self, pulse_type: PulseType) -> float:
        """Get intensity for pulse type"""
        if pulse_type == PulseType.SIGNAL:
            return self.signal_mu
        elif pulse_type == PulseType.DECOY:
            return self.decoy_mu
        else:
            return 0.0
    
    def record_pulse(self, pulse_type: PulseType, detected: bool):
        """Record pulse statistics"""
        if pulse_type == PulseType.SIGNAL:
            self.statistics['signal_sent'] += 1
            if detected:
                self.statistics['signal_detected'] += 1
        elif pulse_type == PulseType.DECOY:
            self.statistics['decoy_sent'] += 1
            if detected:
                self.statistics['decoy_detected'] += 1
        else:
            self.statistics['vacuum_sent'] += 1
            if detected:
                self.statistics['vacuum_detected'] += 1
    
    def analyze_security(self) -> Dict:
        """Analyze security using GLLP bounds"""
        stats = self.statistics
        
        if stats['signal_sent'] == 0 or stats['decoy_sent'] == 0:
            return {'secure': False, 'reason': 'Insufficient statistics'}
        
        signal_gain = stats['signal_detected'] / stats['signal_sent'] if stats['signal_sent'] > 0 else 0
        decoy_gain = stats['decoy_detected'] / stats['decoy_sent'] if stats['decoy_sent'] > 0 else 0
        vacuum_gain = stats['vacuum_detected'] / stats['vacuum_sent'] if stats['vacuum_sent'] > 0 else 0
        
        # Estimate single-photon gain (simplified GLLP)
        y1_lower = (self.signal_mu * decoy_gain - self.decoy_mu * signal_gain) / (self.signal_mu - self.decoy_mu)
        y1_lower = max(0, y1_lower)
        
        # Check for potential attacks
        vacuum_attack = vacuum_gain > 0.01
        gain_anomaly = abs(signal_gain - decoy_gain) > 0.3
        
        secure = not (vacuum_attack or gain_anomaly) and y1_lower > 0
        
        return {
            'secure': secure,
            'signal_gain': signal_gain,
            'decoy_gain': decoy_gain,
            'vacuum_gain': vacuum_gain,
            'single_photon_gain_lower_bound': y1_lower,
            'vacuum_attack_detected': vacuum_attack,
            'gain_anomaly_detected': gain_anomaly
        }
    
    def get_statistics(self) -> Dict:
        """Return protocol statistics"""
        return {
            **self.statistics,
            **self.analyze_security()
        }

if __name__ == "__main__":
    # Test the decoy state protocol
    print("Testing Decoy State Protocol...")
    
    decoy = DecoyStateProtocol(signal_intensity=0.5, decoy_intensity=0.1)
    
    # Simulate some pulses
    for i in range(1000):
        pulse_type = decoy.select_pulse_type()
        intensity = decoy.get_intensity(pulse_type)
        detected = (intensity > 0.05 and np.random.random() < 0.8)
        decoy.record_pulse(pulse_type, detected)
    
    # Analyze security
    results = decoy.analyze_security()
    print("Security Analysis:")
    print(f"  Secure: {results['secure']}")
    print(f"  Signal gain: {results['signal_gain']:.4f}")
    print(f"  Decoy gain: {results['decoy_gain']:.4f}")
    print(f"  Single-photon gain (lower bound): {results['single_photon_gain_lower_bound']:.4f}")
