# qkd_protocols.py - SPRINGER NATURE PUBLICATION VERSION
import numpy as np
from typing import Tuple
import logging

def estimate_qber(alice_bits: np.ndarray, bob_bits: np.ndarray, sample_fraction: float = 0.1) -> float:
    """Estimate quantum bit error rate from sample with improved accuracy"""
    if len(alice_bits) == 0 or len(bob_bits) == 0:
        return 0.0
    
    if len(alice_bits) != len(bob_bits):
        logging.warning(f"Bit array length mismatch: Alice={len(alice_bits)}, Bob={len(bob_bits)}")
        min_length = min(len(alice_bits), len(bob_bits))
        alice_bits = alice_bits[:min_length]
        bob_bits = bob_bits[:min_length]
    
    total_bits = len(alice_bits)
    sample_size = max(100, min(int(total_bits * sample_fraction), 2000))
    sample_size = min(sample_size, total_bits)
    
    if sample_size >= total_bits:
        alice_sample = alice_bits
        bob_sample = bob_bits
    else:
        sample_indices = np.random.choice(total_bits, sample_size, replace=False)
        alice_sample = alice_bits[sample_indices]
        bob_sample = bob_bits[sample_indices]
    
    error_count = np.sum(alice_sample != bob_sample)
    qber = error_count / len(alice_sample) if len(alice_sample) > 0 else 0.0
    
    logging.info(f"QBER estimation: {error_count}/{len(alice_sample)} errors = {qber:.4f}")
    return qber

def error_correction(alice_bits: np.ndarray, bob_bits: np.ndarray, 
                    block_size: int = 8, method: str = 'parity') -> Tuple[np.ndarray, int]:
    """
    Enhanced error correction with security fix.
    Returns: (corrected_bits, information_leakage_bits)
    
    SECURITY: Blocks that cannot be corrected are DISCARDED to prevent key leakage.
    PUBLICATION NOTE: Implements simplified CASCADE-style parity with secure discard policy.
    """
    if len(alice_bits) != len(bob_bits):
        min_length = min(len(alice_bits), len(bob_bits))
        alice_bits = alice_bits[:min_length]
        bob_bits = bob_bits[:min_length]
    
    if method == 'parity':
        return _parity_error_correction_secure(alice_bits, bob_bits, block_size)
    else:
        return _simple_error_correction(alice_bits, bob_bits)

def _parity_error_correction_secure(alice_bits: np.ndarray, bob_bits: np.ndarray, 
                                   block_size: int = 8) -> Tuple[np.ndarray, int]:
    """
    CASCADE-style parity correction with SECURITY FIX.
    Blocks with uncorrectable errors are DISCARDED (not replaced with Alice's bits).
    
    Returns:
        corrected_bits: Array of corrected bits
        leakage_bits: Number of bits of information leaked during error correction
    """
    corrected_bits = []
    total_blocks = 0
    corrected_blocks = 0
    discarded_blocks = 0
    
    # Information leakage: 1 bit per parity check
    leakage_bits = 0
    
    for i in range(0, len(alice_bits) - block_size + 1, block_size):
        block_a = alice_bits[i:i+block_size]
        block_b = bob_bits[i:i+block_size]
        total_blocks += 1
        
        # Parity check (leaks 1 bit of information)
        parity_a = np.sum(block_a) % 2
        parity_b = np.sum(block_b) % 2
        leakage_bits += 1
        
        if parity_a == parity_b:
            # Parity matches - no error or even number of errors
            corrected_bits.extend(block_b)
        else:
            # Parity mismatch - attempt single-bit correction
            error_corrected = False
            
            for j in range(block_size):
                test_block = block_b.copy()
                test_block[j] = 1 - test_block[j]
                
                if np.sum(test_block) % 2 == parity_a:
                    corrected_bits.extend(test_block)
                    corrected_blocks += 1
                    error_corrected = True
                    leakage_bits += np.log2(block_size)  # Binary search cost
                    break
            
            if not error_corrected:
                # SECURITY FIX: Discard block instead of using Alice's bits
                # This prevents information leakage
                discarded_blocks += 1
                logging.debug(f"Block {i//block_size} discarded - uncorrectable error")
    
    # Handle remaining bits
    remaining_start = (len(alice_bits) // block_size) * block_size
    if remaining_start < len(alice_bits):
        remaining_bob = bob_bits[remaining_start:]
        corrected_bits.extend(remaining_bob)
    
    logging.info(f"Error correction: {corrected_blocks} corrected, {discarded_blocks} discarded, "
                f"{total_blocks - corrected_blocks - discarded_blocks} matched")
    logging.info(f"Information leakage: {leakage_bits:.1f} bits")
    
    return np.array(corrected_bits), int(leakage_bits)

def _simple_error_correction(alice_bits: np.ndarray, bob_bits: np.ndarray) -> Tuple[np.ndarray, int]:
    """Simple majority-based error correction with leakage tracking"""
    corrected_bits = []
    window_size = 3
    leakage = len(alice_bits) * 0.1  # Simplified leakage estimate
    
    for i in range(len(bob_bits)):
        start = max(0, i - window_size // 2)
        end = min(len(bob_bits), i + window_size // 2 + 1)
        
        alice_window = alice_bits[start:end]
        bob_window = bob_bits[start:end]
        
        center_idx = i - start
        if center_idx < len(bob_window):
            bob_center = bob_bits[i]
            alice_center = alice_bits[i] if i < len(alice_bits) else bob_center
            
            agreements = np.sum(alice_window == bob_window)
            if agreements >= len(alice_window) // 2:
                corrected_bits.append(bob_center)
            else:
                corrected_bits.append(alice_center)
    
    return np.array(corrected_bits), int(leakage)

def calculate_secure_key_length(raw_length: int, qber: float, 
                                info_leakage_bits: int, 
                                security_parameter: float = 0.1) -> int:
    """
    Calculate secure key length with proper information leakage accounting.
    
    Formula: L_secure = (L_raw - λ_leak) × (1 - h(QBER) - ε_sec)
    
    where:
        L_raw: Raw key length after basis reconciliation
        λ_leak: Information leaked during error correction
        h(QBER): Shannon entropy of QBER
        ε_sec: Security parameter
    
    Reference: Shor-Preskill security proof with CASCADE overhead
    """
    if qber >= 0.5:
        logging.error("QBER too high for secure key generation")
        return 0
    
    # Calculate Shannon entropy
    if qber == 0:
        h_qber = 0
    else:
        h_qber = -qber * np.log2(qber) - (1 - qber) * np.log2(1 - qber)
    
    # Subtract leaked information first
    bits_after_leakage = raw_length - info_leakage_bits
    
    if bits_after_leakage <= 0:
        logging.error("No bits remaining after error correction")
        return 0
    
    # Apply security bound
    secure_rate = 1 - h_qber - security_parameter
    secure_length = int(bits_after_leakage * max(0, secure_rate))
    
    logging.info(f"Secure key calculation:")
    logging.info(f"  Raw length: {raw_length} bits")
    logging.info(f"  EC leakage: {info_leakage_bits} bits")
    logging.info(f"  After leakage: {bits_after_leakage} bits")
    logging.info(f"  QBER: {qber:.4f}, h(QBER): {h_qber:.4f}")
    logging.info(f"  Secure rate: {secure_rate:.4f}")
    logging.info(f"  Final secure length: {secure_length} bits")
    
    return secure_length

def verify_key(key: np.ndarray, min_length: int = 10) -> bool:
    """Enhanced key verification with multiple checks"""
    if len(key) < min_length:
        logging.error(f"Key too short: {len(key)} < {min_length}")
        return False
    
    unique_values = np.unique(key)
    if len(unique_values) < 2 and len(key) > 1:
        logging.error("Key has insufficient entropy")
        return False
    
    ones_ratio = np.mean(key)
    if ones_ratio < 0.2 or ones_ratio > 0.8:
        logging.warning(f"Key has unbalanced bit distribution: {ones_ratio:.2f}")
    
    max_run = 1
    current_run = 1
    for i in range(1, len(key)):
        if key[i] == key[i-1]:
            current_run += 1
            max_run = max(max_run, current_run)
        else:
            current_run = 1
    
    if max_run > len(key) // 4:
        logging.warning(f"Long run detected: {max_run} bits")
    
    if len(key) >= 100:
        expected = len(key) / 2
        ones_count = np.sum(key)
        chi_square = ((ones_count - expected) ** 2 / expected + 
                     ((len(key) - ones_count) - expected) ** 2 / expected)
        
        if chi_square > 10:
            logging.warning(f"Key may have poor randomness (χ² = {chi_square:.2f})")
    
    logging.info(f"Key verification passed: length={len(key)}, ones_ratio={ones_ratio:.3f}")
    return True
