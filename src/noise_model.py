# noise_model.py - DECOUPLED ARCHITECTURE FOR SPRINGER PUBLICATION
from qiskit_aer.noise import NoiseModel, pauli_error, depolarizing_error
import numpy as np
import logging

def create_noise_model(total_loss_db: float, detector_efficiency: float, implementation: str) -> NoiseModel:
    """
    Create physically rigorous noise model for QKD simulation.
    
    DECOUPLED ARCHITECTURE:
    - Classical loss (transmission) handled by OpticalChannel
    - Quantum decoherence modeled independently here
    
    This eliminates double-counting and provides theoretically pure separation
    between loss mechanisms and quantum noise sources.
    
    Args:
        total_loss_db: Channel loss in dB (used for logging only, not error calculation)
        detector_efficiency: Detector quantum efficiency (0-1)
        implementation: 'fiber' or 'freespace'
    
    Returns:
        NoiseModel for Qiskit simulation
        
    Reference: Standard approach for separating loss and decoherence in QKD simulations
    """
    noise_model = NoiseModel()
    
    # CRITICAL: Error rate calculated INDEPENDENTLY of channel loss
    # Channel loss affects WHICH photons arrive (handled by OpticalChannel)
    # Decoherence affects QUANTUM STATE of photons that DO arrive (handled here)
    
    # Detector inefficiency contribution (measurement classification errors)
    detector_error_rate = (1 - detector_efficiency) * 0.03
    
    # Environmental Decoherence Rate (TRUE source of QBER)
    # These are intrinsic quantum errors independent of transmission loss
    if implementation == 'fiber':
        # Fiber: polarization drift, birefringence, thermal fluctuations
        environmental_error = 0.005  # 0.5% base decoherence
    else:  # free-space
        # Free-space: atmospheric turbulence, beam wander, thermal effects
        environmental_error = 0.02   # 2.0% base decoherence
    
    # Total quantum error rate (pure decoherence + detector imperfection)
    total_quantum_error = detector_error_rate + environmental_error
    total_quantum_error = min(total_quantum_error, 0.12)  # Cap at BB84 limit
    
    # Logging for transparency
    logging.info(f"Decoupled noise model:")
    logging.info(f"  Channel loss: {total_loss_db:.1f} dB (handled by OpticalChannel)")
    logging.info(f"  Detector contribution: {detector_error_rate*100:.2f}%")
    logging.info(f"  Environmental decoherence: {environmental_error*100:.2f}%")
    logging.info(f"  Total quantum error: {total_quantum_error*100:.2f}%")
    
    # Create error channels based on implementation physics
    if implementation == 'fiber':
        # Fiber: Phase errors dominant due to birefringence
        error_probs = [
            ('I', 1 - total_quantum_error),     # No error
            ('Z', total_quantum_error * 0.7),   # Phase flip (dominant)
            ('X', total_quantum_error * 0.2),   # Bit flip
            ('Y', total_quantum_error * 0.1),   # Combined
        ]
        pauli_err = pauli_error(error_probs)
        noise_model.add_all_qubit_quantum_error(pauli_err, ['x', 'h', 'measure'])
        
    else:  # free-space
        # Free-space: Depolarizing channel (diverse atmospheric effects)
        depol_error = depolarizing_error(total_quantum_error, 1)
        noise_model.add_all_qubit_quantum_error(depol_error, ['x', 'h', 'measure'])
        
        # Additional phase noise from atmospheric turbulence
        phase_error_rate = total_quantum_error * 0.3
        phase_error = pauli_error([
            ('I', 1 - phase_error_rate),
            ('Z', phase_error_rate)
        ])
        noise_model.add_all_qubit_quantum_error(phase_error, ['x', 'h'])
    
    return noise_model

def create_measurement_noise_model(detector_efficiency: float, dark_count_rate: float) -> NoiseModel:
    """
    DEPRECATED: Detector effects now handled by PhotonDetector class.
    This function maintained for backwards compatibility only.
    """
    logging.warning("create_measurement_noise_model is deprecated. Use PhotonDetector class.")
    return NoiseModel()
