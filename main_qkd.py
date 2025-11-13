# main_qkd.py - FIXED VERSION
import numpy as np
import random
import time
import logging
import secrets
import sys
import traceback
from datetime import datetime
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from typing import List, Tuple
# Progress bar - optional import
try:
    from tqdm import tqdm
    TQDM_AVAILABLE = True
except ImportError:
    TQDM_AVAILABLE = False
    class tqdm:
        def __init__(self, total=None, desc="", unit="", dynamic_ncols=True):
            self.total = total
            self.desc = desc
            self.count = 0
        def update(self, n=1):
            self.count += n
            if self.count % 1000 == 0:
                print(f"{self.desc}: {self.count}/{self.total}")
        def close(self):
            print(f"{self.desc}: Complete ({self.count}/{self.total})")

# Import custom modules from src directory
from src.qkd_parameters import QKDParameters
from src.time_sync import TimeSync
from src.security_module import SecurityModule
from src.photon_detector import PhotonDetector
from src.enhanced_photon_detector import EnhancedPhotonDetector
from src.optical_channel import OpticalChannel
from src.noise_model import create_noise_model
from src.qkd_protocols import estimate_qber, error_correction, verify_key
from src.resource_manager import resource_manager
from src.decoy_state_protocol import DecoyStateProtocol, PulseType
from src.decoy_state_protocol import DecoyStateProtocol, PulseType

def setup_logging():
    """Setup detailed logging with file and console output"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = f"results/qkd_log_{timestamp}.log"
    
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
    )
    console_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s'
    )
    
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)  # Changed to INFO to reduce noise
    
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(file_formatter)
    
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(console_formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

class QKDProgressTracker:
    """Track and display QKD progress with detailed metrics"""
    def __init__(self, target_length: int):
        self.target_length = target_length
        self.start_time = time.time()
        self.phase_times = {}
        self.current_phase = ""
        
    def start_phase(self, phase_name: str):
        """Start tracking a new phase"""
        self.current_phase = phase_name
        self.phase_times[phase_name] = {'start': time.time()}
        logging.info(f"Starting phase: {phase_name}")
        
    def end_phase(self):
        """End current phase tracking"""
        if self.current_phase:
            self.phase_times[self.current_phase]['end'] = time.time()
            duration = self.phase_times[self.current_phase]['end'] - self.phase_times[self.current_phase]['start']
            logging.info(f"Completed phase: {self.current_phase} in {duration:.2f}s")
            
    def log_metrics(self, alice_count: int, bob_count: int, qber: float = None):
        """Log current metrics"""
        elapsed = time.time() - self.start_time
        rate = alice_count / elapsed if elapsed > 0 else 0
        
        logging.info(f"Progress: {alice_count}/{self.target_length} bits collected")
        logging.info(f"Rate: {rate:.2f} bits/second")
        if qber is not None:
            logging.info(f"Current QBER estimate: {qber:.4f}")

class ProductionQKD:
    """Production-ready QKD implementation with optimized performance"""
    def __init__(self, 
                 key_length: int,
                 distance_km: float,
                 implementation: str = 'fiber',
                 use_enhanced_detector: bool = False):
        self.params = QKDParameters()
        self.key_length = key_length
        self.distance = distance_km
        self.implementation = implementation
        self.use_enhanced_detector = use_enhanced_detector
        self.tracker = QKDProgressTracker(key_length)
        
        try:
            self.tracker.start_phase("Component Initialization")
            self._initialize_components()
            self.tracker.end_phase()
        except Exception as e:
            logging.error(f"Failed to initialize components: {e}")
            raise
        
    def _initialize_components(self):
        """Initialize all QKD components with validation"""
        logging.info(f"Initializing QKD system: {self.implementation}, {self.distance}km")
        
        self.time_sync = TimeSync()
        self.security = SecurityModule()
        
        # Initialize detector (standard or enhanced)
        if self.use_enhanced_detector:
            self.detector = EnhancedPhotonDetector(
                detector_type='SNSPD',
                base_efficiency=0.85,
                dark_count_rate=100,
                dead_time=10e-9
            )
            logging.info("Using enhanced detector with afterpulsing model")
        else:
            self.detector = PhotonDetector(sample_time=self.params.sample_time)
        
        self.channel = OpticalChannel(self.distance, self.implementation)

        # Initialize decoy state protocol (optional)
        self.use_decoy_states = False
        if self.use_decoy_states:
            self.decoy_protocol = DecoyStateProtocol()
            logging.info("Decoy state protocol enabled")
        
        # Initialize decoy state protocol (optional)
        self.use_decoy_states = False  # Can be enabled for enhanced security
        if self.use_decoy_states:
            self.decoy_protocol = DecoyStateProtocol(
                signal_intensity=0.5,
                decoy_intensity=0.1
            )
            logging.info("Decoy state protocol enabled")
        
        # Validate channel parameters
        if self.channel.transmission_prob < 0.001:  # Less than 0.1%
            logging.warning(f"Very low transmission probability: {self.channel.transmission_prob:.6f}")
            
        # Initialize quantum components with corrected noise model
        self.noise_model = create_noise_model(
            self.channel.total_loss_db,  # Use dB value
            self.detector.efficiency, 
            self.implementation
        )
        self.simulator = AerSimulator(noise_model=self.noise_model)
        
        logging.info(f"Channel transmission probability: {self.channel.transmission_prob:.6f}")
        logging.info(f"Detector efficiency: {self.detector.efficiency:.3f}")
        
    def generate_key(self) -> Tuple[np.ndarray, float, dict]:
        """Generate secure key with optimized performance"""
        try:
            self.tracker.start_phase("Key Generation")
            start_time = time.time()
            
            with resource_manager() as resources:
                # OPTIMIZED quantum exchange
                alice_bits, bob_bits = self._optimized_quantum_exchange()
                
                if len(alice_bits) < self.params.min_key_length:
                    raise ValueError(
                        f"Insufficient key length: {len(alice_bits)} < "
                        f"{self.params.min_key_length}"
                    )
                    
                # Parameter estimation
                self.tracker.start_phase("Parameter Estimation")
                qber = estimate_qber(alice_bits, bob_bits)
                logging.info(f"Estimated QBER: {qber:.4f}")
                
                if qber > self.params.max_qber:
                    raise ValueError(f"QBER too high: {qber:.4f} > {self.params.max_qber}")
                self.tracker.end_phase()
                    
                # Error correction with leakage tracking
                self.tracker.start_phase("Error Correction")
                corrected_bits, leakage_bits = error_correction(alice_bits, bob_bits)
                logging.info(f"Error correction: {len(alice_bits)} -> {len(corrected_bits)} bits")
                logging.info(f"Information leakage: {leakage_bits} bits")
                self.tracker.end_phase()
                
                # Calculate secure key length with proper formula
                from src.qkd_protocols import calculate_secure_key_length
                secure_length = calculate_secure_key_length(
                    len(corrected_bits), 
                    qber, 
                    leakage_bits,
                    self.params.security_parameter
                )
                
                if secure_length <= 0:
                    raise ValueError("No secure bits available after security analysis")
                
                # Privacy amplification
                self.tracker.start_phase("Privacy Amplification")
                hash_matrix = self.security.generate_random_hash_matrix(len(corrected_bits), secure_length)
                secure_key = self.security.privacy_amplification(corrected_bits, secure_length, hash_matrix)
                logging.info(f"Privacy amplification: {len(corrected_bits)} -> {len(secure_key)} bits")
                self.tracker.end_phase()
                
                # Verify final key
                self.tracker.start_phase("Key Verification")
                if not verify_key(secure_key):
                    raise ValueError("Key verification failed")
                self.tracker.end_phase()
                
                # Calculate final metrics
                duration = time.time() - start_time
                key_rate = len(secure_key) / duration
                
                metrics = {
                    'duration': duration,
                    'key_rate': key_rate,
                    'raw_bits': len(alice_bits),
                    'corrected_bits': len(corrected_bits),
                    'secure_bits': len(secure_key),
                    'qber': qber,
                    'efficiency': len(secure_key) / len(alice_bits) if len(alice_bits) > 0 else 0
                }
                
                logging.info(f"QKD completed successfully!")
                logging.info(f"Final key rate: {key_rate:.2f} bits/second")
                logging.info(f"Overall efficiency: {metrics['efficiency']:.3f}")
                
                self.tracker.end_phase()
                return secure_key, qber, metrics
                
        except Exception as e:
            logging.error(f"QKD generation failed: {e}")
            logging.debug(f"Full traceback: {traceback.format_exc()}")
            raise
            
    def _optimized_quantum_exchange(self) -> Tuple[np.ndarray, np.ndarray]:
        """OPTIMIZED quantum exchange with realistic simulation"""
        self.tracker.start_phase("Quantum Exchange")
        
        alice_bits, bob_bits = self._fast_exchange_loop()
                
        self.tracker.end_phase()
        return np.array(alice_bits), np.array(bob_bits)
        
    def _fast_exchange_loop(self) -> Tuple[List[int], List[int]]:
        """OPTIMIZED exchange loop using simplified realistic model"""
        alice_bits = []
        bob_bits = []
        
        # Progress tracking
        progress_bar = tqdm(total=self.key_length, desc="Generating quantum bits", 
                           unit="bits", dynamic_ncols=True)
        
        # Statistics tracking
        stats = {
            'attempts': 0,
            'basis_mismatch': 0,
            'channel_loss': 0,
            'detection_fail': 0,
            'measurement_error': 0,
            'success': 0
        }
        
        decoy_stats = {'signal': 0, 'decoy': 0, 'vacuum': 0} if self.use_decoy_states else None
        
        start_time = time.time()
        last_progress_time = start_time
        
        try:
            while len(alice_bits) < self.key_length:
                stats['attempts'] += 1
                
                # Decoy state pulse selection
                pulse_intensity = 1.0
                if self.use_decoy_states:
                    pulse_type = self.decoy_protocol.select_pulse_type()
                    pulse_intensity = self.decoy_protocol.get_intensity(pulse_type)
                    decoy_stats[pulse_type.value] += 1
                
                # Generate random bits and bases for Alice and Bob
                alice_bit = random.randint(0, 1)
                alice_basis = random.randint(0, 1)  # 0: Z basis, 1: X basis
                bob_basis = random.randint(0, 1)
                
                # BB84 Protocol: Only keep bits when bases match
                if alice_basis != bob_basis:
                    stats['basis_mismatch'] += 1
                    if self.use_decoy_states:
                        self.decoy_protocol.record_pulse(pulse_type, False)
                    continue  # Discard this attempt, bases don't match
                
                # Simulate photon transmission through channel
                effective_prob = self.channel.transmission_prob * pulse_intensity
                if np.random.random() > effective_prob:
                    stats['channel_loss'] += 1
                    if self.use_decoy_states:
                        self.decoy_protocol.record_pulse(pulse_type, False)
                    continue  # Photon lost in channel
                
                # Simulate detector response
                detected, _ = self.detector.detect(True, stats['attempts'] * 1e-9)
                if not detected:
                    stats['detection_fail'] += 1
                    if self.use_decoy_states:
                        self.decoy_protocol.record_pulse(pulse_type, False)
                    continue  # Detector failed to register photon
                
                # Simulate quantum measurement with small error probability
                # In ideal BB84 with matching bases, Bob should get Alice's bit
                # Add realistic measurement errors
                if np.random.random() < 0.01:  # 1% measurement error rate
                    bob_bit = 1 - alice_bit  # Bit flip error
                    stats['measurement_error'] += 1
                else:
                    bob_bit = alice_bit  # Correct measurement
                
                # Success! Add bits to the key
                alice_bits.append(alice_bit)
                bob_bits.append(bob_bit)
                stats['success'] += 1
                progress_bar.update(1)
                
                if self.use_decoy_states:
                    self.decoy_protocol.record_pulse(pulse_type, True)
                
                # Periodic progress logging (every 30 seconds)
                current_time = time.time()
                if current_time - last_progress_time > 30:
                    self._log_progress_stats(stats, current_time - start_time)
                    last_progress_time = current_time
                
                # Debug output for first few successes
                if len(alice_bits) <= 5:
                    logging.info(f"Success #{len(alice_bits)}: Alice={alice_bit}, Bob={bob_bit}")
                    
        finally:
            progress_bar.close()
            
        # Final comprehensive statistics
        self._log_final_stats(stats, time.time() - start_time)
                
        return alice_bits, bob_bits
    
    def _log_progress_stats(self, stats: dict, elapsed_time: float):
        """Log progress statistics"""
        attempts = stats['attempts']
        success_rate = (stats['success'] / attempts * 100) if attempts > 0 else 0
        rate = stats['success'] / elapsed_time if elapsed_time > 0 else 0
        
        logging.info(f"Progress update after {elapsed_time:.1f}s:")
        logging.info(f"  Success rate: {success_rate:.2f}% ({stats['success']}/{attempts})")
        logging.info(f"  Key generation rate: {rate:.1f} bits/second")
        
    def _log_final_stats(self, stats: dict, total_time: float):
        """Log comprehensive final statistics"""
        attempts = stats['attempts']
        success_rate = (stats['success'] / attempts * 100) if attempts > 0 else 0
        
        logging.info(f"\n=== FINAL QKD STATISTICS ===")
        logging.info(f"Total time: {total_time:.2f} seconds")
        logging.info(f"Total attempts: {attempts:,}")
        logging.info(f"Successful bits: {stats['success']:,}")
        logging.info(f"Overall success rate: {success_rate:.3f}%")
        logging.info(f"Average key rate: {stats['success']/total_time:.2f} bits/second")
        logging.info(f"\nBreakdown of failed attempts:")
        logging.info(f"  Basis mismatches: {stats['basis_mismatch']:,} ({stats['basis_mismatch']/attempts*100:.1f}%)")
        logging.info(f"  Channel losses: {stats['channel_loss']:,} ({stats['channel_loss']/attempts*100:.1f}%)")
        logging.info(f"  Detection failures: {stats['detection_fail']:,} ({stats['detection_fail']/attempts*100:.1f}%)")
        logging.info(f"  Measurement errors: {stats['measurement_error']:,} ({stats['measurement_error']/attempts*100:.1f}%)")
        
        # Calculate theoretical expectations
        theoretical_success = 0.5 * self.channel.transmission_prob * self.detector.efficiency
        logging.info(f"\nTheoretical success rate: {theoretical_success*100:.3f}%")
        logging.info(f"Actual vs theoretical: {(success_rate/100)/theoretical_success:.2f}x")

def main():
    """Main execution with comprehensive error handling"""
    try:
        # Setup logging
        logger = setup_logging()
        logger.info("Starting FIXED QKD session")
        
        # Configuration - start with shorter key for testing
        config = {
            'key_length': 1000,  # Reduced for faster testing
            'distance_km': 50,
            'implementation': 'fiber'
        }
        
        logger.info(f"Configuration: {config}")
        
        # Initialize and run QKD
        qkd = ProductionQKD(**config)
        key, qber, metrics = qkd.generate_key()
        
        # Save results
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save key (first 100 bits for demonstration)
        np.savetxt(f"results/qkd_key_{timestamp}.txt", key[:100], fmt='%d')
        
        # Save metrics
        with open(f"results/qkd_metrics_{timestamp}.txt", 'w') as f:
            f.write(f"QKD Session Results - {timestamp}\n")
            f.write("="*40 + "\n")
            for key_name, value in metrics.items():
                f.write(f"{key_name}: {value}\n")
                
        logger.info(f"Results saved with timestamp: {timestamp}")
        logger.info("QKD session completed successfully!")
        
        return key, qber, metrics
        
    except KeyboardInterrupt:
        logger.info("QKD session interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Fatal error in QKD session: {e}")
        logger.debug(f"Full traceback: {traceback.format_exc()}")
        sys.exit(1)

if __name__ == "__main__":
    main()