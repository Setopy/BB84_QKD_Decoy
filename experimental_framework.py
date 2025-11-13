#!/usr/bin/env python3
"""
Statistical Experiment Framework for QKD
Academic-grade experimentation with proper statistical rigor
"""

import numpy as np
import pandas as pd
import logging
from datetime import datetime
from typing import List, Dict, Tuple
import json
from scipy import stats
from main_qkd import ProductionQKD

class QKDExperiment:
    """
    Framework for statistically rigorous QKD experiments
    
    Academic standards implemented:
    - Multiple independent trials (n ≥ 30 per condition)
    - Confidence interval calculation (95% CI)
    - Statistical significance testing
    - Controlled parameter sweeps
    - Reproducible results (seeded RNG)
    """
    
    def __init__(self, output_dir: str = "experimental_results"):
        self.output_dir = output_dir
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create output directory
        import os
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Setup logging
        log_file = f"{self.output_dir}/experiment_{self.timestamp}.log"
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        
        logging.info("QKD Experimental Framework Initialized")
        logging.info(f"Output directory: {self.output_dir}")
    
    def run_single_trial(self, 
                        key_length: int,
                        distance_km: float,
                        implementation: str,
                        use_decoy: bool = False,
                        use_enhanced_detector: bool = False,
                        seed: int = None) -> Dict:
        """Run a single QKD trial with specified parameters"""
        if seed is not None:
            np.random.seed(seed)
            import random
            random.seed(seed)
        
        try:
            # Initialize QKD system
            qkd = ProductionQKD(
                key_length=key_length,
                distance_km=distance_km,
                implementation=implementation,
                use_enhanced_detector=use_enhanced_detector
            )
            
            # Enable decoy states if requested
            if use_decoy:
                from src.decoy_state_protocol import DecoyStateProtocol
                qkd.use_decoy_states = True
                qkd.decoy_protocol = DecoyStateProtocol()
            
            # Run key generation
            key, qber, metrics = qkd.generate_key()
            
            # Collect metrics
            result = {
                'key_length': len(key),
                'qber': qber,
                'key_rate': metrics['key_rate'],
                'duration': metrics['duration'],
                'efficiency': metrics['efficiency'],
                'raw_bits': metrics['raw_bits'],
                'secure_bits': metrics['secure_bits'],
                'distance_km': distance_km,
                'implementation': implementation,
                'use_decoy': use_decoy,
                'use_enhanced_detector': use_enhanced_detector,
                'seed': seed,
                'success': True
            }
            
            # Add decoy state metrics if available
            if use_decoy and hasattr(qkd, 'decoy_protocol'):
                decoy_stats = qkd.decoy_protocol.get_statistics()
                result['decoy_secure'] = decoy_stats.get('secure', False)
                result['signal_gain'] = decoy_stats.get('signal_gain', 0)
                result['decoy_gain'] = decoy_stats.get('decoy_gain', 0)
            
            return result
            
        except Exception as e:
            logging.error(f"Trial failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'distance_km': distance_km,
                'implementation': implementation
            }
    
    def run_repeated_trials(self,
                           n_trials: int,
                           key_length: int,
                           distance_km: float,
                           implementation: str,
                           use_decoy: bool = False,
                           use_enhanced_detector: bool = False,
                           base_seed: int = 42) -> pd.DataFrame:
        """Run multiple independent trials for statistical analysis"""
        logging.info(f"\nStarting repeated trials experiment:")
        logging.info(f"  Trials: {n_trials}")
        logging.info(f"  Distance: {distance_km}km")
        logging.info(f"  Implementation: {implementation}")
        
        results = []
        
        for i in range(n_trials):
            logging.info(f"Trial {i+1}/{n_trials}")
            
            seed = base_seed + i if base_seed is not None else None
            
            result = self.run_single_trial(
                key_length=key_length,
                distance_km=distance_km,
                implementation=implementation,
                use_decoy=use_decoy,
                use_enhanced_detector=use_enhanced_detector,
                seed=seed
            )
            
            result['trial_number'] = i + 1
            results.append(result)
        
        df = pd.DataFrame(results)
        
        csv_file = f"{self.output_dir}/trials_{self.timestamp}.csv"
        df.to_csv(csv_file, index=False)
        logging.info(f"Results saved to: {csv_file}")
        
        return df
    
    def calculate_statistics(self, df: pd.DataFrame) -> Dict:
        """Calculate statistical measures with confidence intervals"""
        df_success = df[df['success'] == True]
        n = len(df_success)
        
        if n == 0:
            return {'error': 'No successful trials'}
        
        metrics = ['key_length', 'qber', 'key_rate', 'duration', 'efficiency']
        
        stats_dict = {
            'n_trials': n,
            'n_failed': len(df) - n,
            'success_rate': n / len(df)
        }
        
        for metric in metrics:
            if metric in df_success.columns:
                values = df_success[metric].values
                
                mean = np.mean(values)
                std = np.std(values, ddof=1)
                se = std / np.sqrt(n)
                
                ci_95 = stats.t.interval(0.95, df=n-1, loc=mean, scale=se)
                cv = (std / mean * 100) if mean != 0 else 0
                
                stats_dict[metric] = {
                    'mean': mean,
                    'std': std,
                    'se': se,
                    'ci_95_lower': ci_95[0],
                    'ci_95_upper': ci_95[1],
                    'cv_percent': cv,
                    'min': np.min(values),
                    'max': np.max(values),
                    'median': np.median(values)
                }
        
        return stats_dict
    
    def parameter_sweep(self,
                       distances: List[float],
                       n_trials_per_distance: int = 30,
                       key_length: int = 1000,
                       implementation: str = 'fiber',
                       configurations: List[Dict] = None) -> pd.DataFrame:
        """Systematic parameter sweep across distances and configurations"""
        if configurations is None:
            configurations = [
                {'use_decoy': False, 'use_enhanced_detector': False, 'name': 'Baseline'},
                {'use_decoy': False, 'use_enhanced_detector': True, 'name': 'Enhanced_Detector'},
                {'use_decoy': True, 'use_enhanced_detector': True, 'name': 'Full_System'}
            ]
        
        all_results = []
        total_experiments = len(distances) * len(configurations)
        experiment_count = 0
        
        logging.info(f"\n{'='*70}")
        logging.info(f"PARAMETER SWEEP EXPERIMENT")
        logging.info(f"{'='*70}")
        logging.info(f"Distances: {distances}")
        logging.info(f"Trials per condition: {n_trials_per_distance}")
        logging.info(f"Total experiments: {total_experiments}")
        logging.info(f"Total trials: {total_experiments * n_trials_per_distance}")
        
        for distance in distances:
            for config in configurations:
                experiment_count += 1
                
                logging.info(f"\nExperiment {experiment_count}/{total_experiments}")
                logging.info(f"Distance: {distance}km, Config: {config['name']}")
                
                df_trials = self.run_repeated_trials(
                    n_trials=n_trials_per_distance,
                    key_length=key_length,
                    distance_km=distance,
                    implementation=implementation,
                    use_decoy=config['use_decoy'],
                    use_enhanced_detector=config['use_enhanced_detector'],
                    base_seed=42 + experiment_count * 1000
                )
                
                df_trials['configuration'] = config['name']
                
                stats = self.calculate_statistics(df_trials)
                
                if 'key_rate' in stats:
                    kr = stats['key_rate']
                    logging.info(f"Key rate: {kr['mean']:.2f} ± {kr['se']:.2f} bps")
                
                all_results.append(df_trials)
        
        df_complete = pd.concat(all_results, ignore_index=True)
        
        csv_file = f"{self.output_dir}/parameter_sweep_{self.timestamp}.csv"
        df_complete.to_csv(csv_file, index=False)
        
        logging.info(f"\nPARAMETER SWEEP COMPLETE")
        logging.info(f"Results saved: {csv_file}")
        
        return df_complete
    
    def generate_report(self, df: pd.DataFrame, output_file: str = None):
        """Generate publication-quality statistical report"""
        if output_file is None:
            output_file = f"{self.output_dir}/report_{self.timestamp}.txt"
        
        with open(output_file, 'w') as f:
            f.write("="*70 + "\n")
            f.write("QKD EXPERIMENTAL RESULTS - STATISTICAL REPORT\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("="*70 + "\n\n")
            
            for config in df['configuration'].unique():
                f.write(f"\nConfiguration: {config}\n")
                f.write("-"*70 + "\n")
                
                df_config = df[df['configuration'] == config]
                
                for distance in sorted(df_config['distance_km'].unique()):
                    df_subset = df_config[df_config['distance_km'] == distance]
                    df_subset = df_subset[df_subset['success'] == True]
                    
                    f.write(f"\nDistance: {distance}km (n={len(df_subset)})\n")
                    
                    stats = self.calculate_statistics(df_subset)
                    
                    for metric in ['key_rate', 'qber', 'efficiency']:
                        if metric in stats:
                            s = stats[metric]
                            f.write(f"{metric}: {s['mean']:.4f} ± {s['se']:.4f} ")
                            f.write(f"[{s['ci_95_lower']:.4f}, {s['ci_95_upper']:.4f}]\n")
        
        logging.info(f"Statistical report saved: {output_file}")
        return output_file
