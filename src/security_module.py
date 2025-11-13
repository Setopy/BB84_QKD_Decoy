# security_module.py - SPRINGER PUBLICATION VERSION
import numpy as np
import secrets
import hmac
import hashlib

class SecurityModule:
    """Handles security-related operations with publication-grade rigor"""
    def __init__(self, key_size: int = 32):
        self.auth_key = secrets.token_bytes(key_size)
        self.session_id = secrets.token_hex(16)
        
    def authenticate_message(self, message: bytes) -> bytes:
        """Generate authentication tag for message"""
        return hmac.new(self.auth_key, message, hashlib.sha256).digest()
        
    def verify_message(self, message: bytes, tag: bytes) -> bool:
        """Verify message authentication"""
        expected_tag = self.authenticate_message(message)
        return hmac.compare_digest(tag, expected_tag)
    
    @staticmethod
    def generate_random_hash_matrix(key_length: int, final_length: int) -> np.ndarray:
        """
        Generate publicly shared random binary matrix for privacy amplification.
        
        This matrix acts as a universal hash function for key compression.
        Note: This matrix must be shared over authenticated classical channel.
        """
        total_bits_needed = key_length * final_length
        total_bytes = (total_bits_needed + 7) // 8
        
        random_bits = np.frombuffer(
            secrets.token_bytes(total_bytes),
            dtype=np.uint8
        )
        random_bits = np.unpackbits(random_bits)[:total_bits_needed]
        
        return random_bits.reshape((final_length, key_length))
        
    @staticmethod
    def privacy_amplification(key: np.ndarray, final_length: int, hash_matrix: np.ndarray) -> np.ndarray:
        """
        Perform privacy amplification using universal hashing.
        
        Args:
            key: Input key after error correction
            final_length: Desired secure key length
            hash_matrix: Publicly shared random matrix (universal hash function)
        
        Returns:
            Compressed secure key of length final_length
        
        Security: Reduces Eve's knowledge through universal hashing over GF(2)
        """
        if len(key) != hash_matrix.shape[1]:
            raise ValueError(f"Key length {len(key)} must match matrix columns {hash_matrix.shape[1]}")
        if hash_matrix.shape[0] != final_length:
            raise ValueError(f"Matrix rows {hash_matrix.shape[0]} must match final length {final_length}")
            
        return np.mod(hash_matrix @ key, 2)
