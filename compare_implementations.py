#!/usr/bin/env python3
"""Compare fiber vs free-space implementations"""

from experimental_framework import QKDExperiment

print("="*70)
print("FIBER vs FREE-SPACE COMPARISON EXPERIMENT")
print("="*70)

exp = QKDExperiment(output_dir="implementation_comparison")

# Compare both implementations across distances
df = exp.parameter_sweep(
    distances=[25, 50, 75, 100],
    n_trials_per_distance=30,  # 30 trials each
    key_length=1000,
    configurations=[
        {'implementation': 'fiber', 'use_decoy': False, 
         'use_enhanced_detector': False, 'name': 'Fiber_Baseline'},
        {'implementation': 'fiber', 'use_decoy': True, 
         'use_enhanced_detector': True, 'name': 'Fiber_Decoy'},
        {'implementation': 'freespace', 'use_decoy': False, 
         'use_enhanced_detector': False, 'name': 'Freespace_Baseline'},
        {'implementation': 'freespace', 'use_decoy': True, 
         'use_enhanced_detector': True, 'name': 'Freespace_Decoy'},
    ]
)

# Total: 4 distances × 4 configs × 30 trials = 480 trials (~2-3 hours)

exp.generate_report(df)
print("\n✅ Implementation comparison complete!")
print(f"Results saved to: {exp.output_dir}/")
