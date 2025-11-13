#!/usr/bin/env python3
"""
WORLD-CLASS STATISTICAL ANALYSIS SUITE
Publication-grade analysis for top-tier journals
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats
from scipy.optimize import curve_fit
import seaborn as sns
from matplotlib.gridspec import GridSpec
import glob
import os

print("="*80)
print("ADVANCED QKD ANALYSIS SUITE - Publication Grade")
print("="*80)

# Load data
csv_files = glob.glob('implementation_comparison/parameter_sweep_*.csv')
latest_csv = max(csv_files, key=lambda x: x.split('_')[-1])
df = pd.read_csv(latest_csv)
df = df[df['success'] == True]

os.makedirs('app/advanced_analysis', exist_ok=True)

# Set world-class publication style
plt.style.use('seaborn-v0_8-paper')
plt.rcParams.update({
    'font.size': 11,
    'font.weight': 'bold',
    'axes.labelweight': 'bold',
    'axes.titleweight': 'bold',
    'axes.labelsize': 12,
    'axes.titlesize': 13,
    'xtick.labelsize': 10,
    'ytick.labelsize': 10,
    'legend.fontsize': 10,
    'figure.titlesize': 14,
    'font.family': 'serif',
    'text.usetex': False,
})

# ============================================================================
# FIGURE 1: COMPREHENSIVE PERFORMANCE ANALYSIS (6 panels)
# ============================================================================

fig1 = plt.figure(figsize=(20, 12))
gs1 = GridSpec(3, 3, figure=fig1, hspace=0.35, wspace=0.35)

colors = {
    'Fiber_Baseline': '#2E86AB',
    'Fiber_Decoy': '#A23B72', 
    'Freespace_Baseline': '#F18F01',
    'Freespace_Decoy': '#C73E1D'
}

# Panel 1: Log-scale performance with exponential fits
ax1 = fig1.add_subplot(gs1[0, :2])

for config in colors.keys():
    df_config = df[df['configuration'] == config]
    distances = sorted(df_config['distance_km'].unique())
    means = []
    sems = []
    
    for dist in distances:
        df_dist = df_config[df_config['distance_km'] == dist]
        means.append(df_dist['key_rate'].mean())
        sems.append(df_dist['key_rate'].sem())
    
    # Exponential fit: y = a * exp(-b * x)
    def exp_decay(x, a, b):
        return a * np.exp(-b * x)
    
    try:
        popt, pcov = curve_fit(exp_decay, distances, means, p0=[10000, 0.03])
        x_fit = np.linspace(min(distances), max(distances), 100)
        y_fit = exp_decay(x_fit, *popt)
        
        label = f"{config.replace('_', ' ')} (λ={1/popt[1]:.1f}km)"
        ax1.plot(x_fit, y_fit, '--', color=colors[config], alpha=0.5, linewidth=1.5)
    except:
        label = config.replace('_', ' ')
    
    ax1.errorbar(distances, means, yerr=sems, 
                 marker='o', label=label, capsize=4,
                 linewidth=2, markersize=8, color=colors[config])

ax1.set_xlabel('Distance (km)', fontweight='bold')
ax1.set_ylabel('Key Rate (bits/second)', fontweight='bold')
ax1.set_title('(a) Exponential Distance Decay with Fitted Attenuation', 
              fontweight='bold', loc='left')
ax1.legend(fontsize=9, loc='upper right', ncol=2)
ax1.set_yscale('log')
ax1.grid(True, alpha=0.3, which='both', linestyle=':')

# Panel 2: Normalized performance (efficiency factor)
ax2 = fig1.add_subplot(gs1[0, 2])

distances = sorted(df['distance_km'].unique())
baseline_means = {}

for config in colors.keys():
    df_config = df[df['configuration'] == config]
    means = []
    
    for dist in distances:
        df_dist = df_config[df_config['distance_km'] == dist]
        mean_val = df_dist['key_rate'].mean()
        means.append(mean_val)
        
        # Store baseline for normalization
        if 'Baseline' in config:
            baseline_means[(config.split('_')[0], dist)] = mean_val
    
    # Normalize to baseline
    impl_type = config.split('_')[0]
    normalized = []
    for i, dist in enumerate(distances):
        baseline = baseline_means.get((impl_type, dist), 1)
        normalized.append(means[i] / baseline)
    
    ax2.plot(distances, normalized, marker='s', 
             label=config.replace('_', ' '),
             linewidth=2, markersize=7, color=colors[config])

ax2.set_xlabel('Distance (km)', fontweight='bold')
ax2.set_ylabel('Normalized Key Rate', fontweight='bold')
ax2.set_title('(b) Security Cost Factor', fontweight='bold', loc='left')
ax2.axhline(y=1.0, color='gray', linestyle='--', linewidth=1, alpha=0.5)
ax2.legend(fontsize=8, loc='best')
ax2.grid(True, alpha=0.3, linestyle=':')

# Panel 3: ANOVA test results
ax3 = fig1.add_subplot(gs1[1, 0])

# Perform ANOVA for each distance
anova_results = []
for dist in distances:
    groups = []
    for config in colors.keys():
        data = df[(df['configuration'] == config) & 
                  (df['distance_km'] == dist)]['key_rate'].values
        groups.append(data)
    
    f_stat, p_val = stats.f_oneway(*groups)
    anova_results.append({'distance': dist, 'F': f_stat, 'p': p_val})

anova_df = pd.DataFrame(anova_results)

bars = ax3.bar(range(len(distances)), -np.log10(anova_df['p']), 
               color='steelblue', alpha=0.7, edgecolor='black', linewidth=1.5)
ax3.axhline(y=-np.log10(0.001), color='red', linestyle='--', 
            linewidth=2, label='p=0.001')
ax3.set_xticks(range(len(distances)))
ax3.set_xticklabels([f'{d:.0f}' for d in distances], fontweight='bold')
ax3.set_xlabel('Distance (km)', fontweight='bold')
ax3.set_ylabel('-log₁₀(p-value)', fontweight='bold')
ax3.set_title('(c) ANOVA: Configuration Effect', fontweight='bold', loc='left')
ax3.legend(fontsize=9)
ax3.grid(True, alpha=0.3, axis='y', linestyle=':')

# Panel 4: Effect size heatmap (Cohen's d between all pairs)
ax4 = fig1.add_subplot(gs1[1, 1])

configs = list(colors.keys())
effect_matrix = np.zeros((len(configs), len(configs)))

for i, config1 in enumerate(configs):
    for j, config2 in enumerate(configs):
        if i != j:
            data1 = df[df['configuration'] == config1]['key_rate'].values
            data2 = df[df['configuration'] == config2]['key_rate'].values
            
            mean_diff = np.mean(data1) - np.mean(data2)
            pooled_std = np.sqrt((np.var(data1) + np.var(data2)) / 2)
            cohens_d = mean_diff / pooled_std
            effect_matrix[i, j] = cohens_d

im = ax4.imshow(effect_matrix, cmap='RdBu_r', vmin=-15, vmax=15, aspect='auto')
ax4.set_xticks(range(len(configs)))
ax4.set_yticks(range(len(configs)))
ax4.set_xticklabels([c.replace('_', '\n') for c in configs], 
                     fontsize=8, rotation=45, ha='right')
ax4.set_yticklabels([c.replace('_', ' ') for c in configs], fontsize=8)
ax4.set_title("(d) Effect Size Matrix (Cohen's d)", fontweight='bold', loc='left')

# Add text annotations
for i in range(len(configs)):
    for j in range(len(configs)):
        if i != j:
            text = ax4.text(j, i, f'{effect_matrix[i, j]:.1f}',
                          ha="center", va="center", color="black", fontsize=8)

plt.colorbar(im, ax=ax4, label="Cohen's d")

# Panel 5: Distribution comparison (violin plot at 50km)
ax5 = fig1.add_subplot(gs1[1, 2])

df_50km = df[df['distance_km'] == 50]
data_list = []
labels_list = []

for config in colors.keys():
    data = df_50km[df_50km['configuration'] == config]['key_rate'].values
    data_list.append(data)
    labels_list.append(config.replace('_', '\n'))

parts = ax5.violinplot(data_list, positions=range(len(colors)), 
                       widths=0.7, showmeans=True, showmedians=True)

for i, pc in enumerate(parts['bodies']):
    pc.set_facecolor(list(colors.values())[i])
    pc.set_alpha(0.6)

ax5.set_xticks(range(len(colors)))
ax5.set_xticklabels(labels_list, fontsize=8, fontweight='bold')
ax5.set_ylabel('Key Rate (bits/second)', fontweight='bold')
ax5.set_title('(e) Distribution at 50km', fontweight='bold', loc='left')
ax5.grid(True, alpha=0.3, axis='y', linestyle=':')

# Panel 6: Residual analysis (goodness of exponential fit)
ax6 = fig1.add_subplot(gs1[2, :])

for config in colors.keys():
    df_config = df[df['configuration'] == config]
    distances = sorted(df_config['distance_km'].unique())
    means = []
    
    for dist in distances:
        means.append(df_config[df_config['distance_km'] == dist]['key_rate'].mean())
    
    # Fit exponential
    try:
        def exp_decay(x, a, b):
            return a * np.exp(-b * x)
        
        popt, _ = curve_fit(exp_decay, distances, means, p0=[10000, 0.03])
        predicted = exp_decay(np.array(distances), *popt)
        residuals = np.array(means) - predicted
        normalized_residuals = residuals / predicted * 100  # Percentage
        
        ax6.plot(distances, normalized_residuals, 
                marker='o', label=config.replace('_', ' '),
                linewidth=2, markersize=7, color=colors[config])
    except:
        pass

ax6.axhline(y=0, color='gray', linestyle='--', linewidth=1.5, alpha=0.7)
ax6.fill_between([20, 105], -10, 10, color='green', alpha=0.1, 
                 label='±10% (excellent fit)')
ax6.set_xlabel('Distance (km)', fontweight='bold')
ax6.set_ylabel('Residual (%)', fontweight='bold')
ax6.set_title('(f) Model Fit Quality (Exponential Decay Residuals)', 
              fontweight='bold', loc='left')
ax6.legend(fontsize=9, loc='best', ncol=2)
ax6.grid(True, alpha=0.3, linestyle=':')
ax6.set_xlim([20, 105])

plt.suptitle('Comprehensive Performance Analysis: Fiber vs Free-Space QKD', 
             fontsize=16, fontweight='bold', y=0.995)

plt.savefig('app/advanced_analysis/comprehensive_performance.png', 
            dpi=400, bbox_inches='tight')
plt.savefig('app/advanced_analysis/comprehensive_performance.pdf', 
            bbox_inches='tight')
plt.close()

print("✅ Figure 1: Comprehensive Performance Analysis")

# ============================================================================
# FIGURE 2: STATISTICAL VALIDATION SUITE (6 panels)
# ============================================================================

fig2 = plt.figure(figsize=(20, 12))
gs2 = GridSpec(2, 3, figure=fig2, hspace=0.3, wspace=0.3)

# Panel 1: Pairwise t-test matrix
ax1 = fig2.add_subplot(gs2[0, 0])

configs = list(colors.keys())
p_matrix = np.ones((len(configs), len(configs)))

for i, config1 in enumerate(configs):
    for j, config2 in enumerate(configs):
        if i != j:
            data1 = df[df['configuration'] == config1]['key_rate'].values
            data2 = df[df['configuration'] == config2]['key_rate'].values
            _, p_val = stats.ttest_ind(data1, data2)
            p_matrix[i, j] = p_val

# Convert to -log10 for visualization
log_p_matrix = -np.log10(p_matrix + 1e-300)  # Add small value to avoid log(0)
np.fill_diagonal(log_p_matrix, 0)

im1 = ax1.imshow(log_p_matrix, cmap='YlOrRd', vmin=0, vmax=50, aspect='auto')
ax1.set_xticks(range(len(configs)))
ax1.set_yticks(range(len(configs)))
ax1.set_xticklabels([c.replace('_', '\n') for c in configs], 
                     fontsize=8, rotation=45, ha='right')
ax1.set_yticklabels([c.replace('_', ' ') for c in configs], fontsize=8)
ax1.set_title('(a) Pairwise Statistical Significance', fontweight='bold', loc='left')

for i in range(len(configs)):
    for j in range(len(configs)):
        if i != j and p_matrix[i, j] < 0.001:
            ax1.text(j, i, '***', ha="center", va="center", 
                    color="white", fontsize=12, fontweight='bold')

plt.colorbar(im1, ax=ax1, label='-log₁₀(p-value)')

# Panel 2: Power analysis
ax2 = fig2.add_subplot(gs2[0, 1])

# Calculate statistical power for different sample sizes
sample_sizes = np.arange(5, 35, 5)
powers = []

for n in sample_sizes:
    # Use actual data to estimate power
    config1_data = df[df['configuration'] == 'Fiber_Baseline']['key_rate'].values
    config2_data = df[df['configuration'] == 'Fiber_Decoy']['key_rate'].values
    
    # Sample and calculate power through repeated sampling
    power_estimates = []
    for _ in range(100):
        sample1 = np.random.choice(config1_data, size=min(n, len(config1_data)), replace=False)
        sample2 = np.random.choice(config2_data, size=min(n, len(config2_data)), replace=False)
        _, p_val = stats.ttest_ind(sample1, sample2)
        power_estimates.append(1 if p_val < 0.05 else 0)
    
    powers.append(np.mean(power_estimates))

ax2.plot(sample_sizes, powers, marker='o', linewidth=3, 
         markersize=10, color='darkgreen')
ax2.axhline(y=0.8, color='red', linestyle='--', linewidth=2, 
            label='Power = 0.8 (adequate)')
ax2.fill_between(sample_sizes, 0.8, 1.0, color='green', alpha=0.1)
ax2.set_xlabel('Sample Size (n per group)', fontweight='bold')
ax2.set_ylabel('Statistical Power', fontweight='bold')
ax2.set_title('(b) Power Analysis (n=30 selected)', fontweight='bold', loc='left')
ax2.legend(fontsize=9)
ax2.grid(True, alpha=0.3, linestyle=':')
ax2.set_ylim([0, 1.05])

# Panel 3: Normality tests (Shapiro-Wilk)
ax3 = fig2.add_subplot(gs2[0, 2])

normality_results = []
for config in colors.keys():
    data = df[df['configuration'] == config]['key_rate'].values
    stat, p_val = stats.shapiro(data)
    normality_results.append({
        'config': config.replace('_', '\n'),
        'W': stat,
        'p': p_val,
        'normal': 'Yes' if p_val > 0.05 else 'No'
    })

norm_df = pd.DataFrame(normality_results)
x_pos = np.arange(len(norm_df))

bars = ax3.bar(x_pos, -np.log10(norm_df['p']), 
               color=['green' if p > 0.05 else 'orange' 
                      for p in norm_df['p']],
               alpha=0.7, edgecolor='black', linewidth=1.5)

ax3.axhline(y=-np.log10(0.05), color='red', linestyle='--', 
            linewidth=2, label='α=0.05')
ax3.set_xticks(x_pos)
ax3.set_xticklabels(norm_df['config'], fontsize=8, fontweight='bold')
ax3.set_ylabel('-log₁₀(p-value)', fontweight='bold')
ax3.set_title('(c) Normality Tests (Shapiro-Wilk)', fontweight='bold', loc='left')
ax3.legend(fontsize=9)
ax3.grid(True, alpha=0.3, axis='y', linestyle=':')

# Panel 4: Q-Q plots for normality
ax4 = fig2.add_subplot(gs2[1, 0])

for i, config in enumerate(list(colors.keys())[:2]):  # Show 2 main configs
    data = df[df['configuration'] == config]['key_rate'].values
    stats.probplot(data, dist="norm", plot=ax4)
    
ax4.get_lines()[0].set_marker('o')
ax4.get_lines()[0].set_markersize(5)
ax4.get_lines()[0].set_label('Fiber Baseline')
ax4.get_lines()[2].set_marker('s')
ax4.get_lines()[2].set_markersize(5)
ax4.get_lines()[2].set_label('Fiber Decoy')
ax4.set_title('(d) Q-Q Plot: Normality Check', fontweight='bold', loc='left')
ax4.legend(fontsize=9)
ax4.grid(True, alpha=0.3, linestyle=':')

# Panel 5: Levene's test for homogeneity of variance
ax5 = fig2.add_subplot(gs2[1, 1])

levene_results = []
distances = sorted(df['distance_km'].unique())

for dist in distances:
    groups = []
    for config in colors.keys():
        data = df[(df['configuration'] == config) & 
                  (df['distance_km'] == dist)]['key_rate'].values
        groups.append(data)
    
    stat, p_val = stats.levene(*groups)
    levene_results.append({'distance': dist, 'W': stat, 'p': p_val})

lev_df = pd.DataFrame(levene_results)

bars = ax5.bar(range(len(distances)), -np.log10(lev_df['p']), 
               color='purple', alpha=0.7, edgecolor='black', linewidth=1.5)
ax5.axhline(y=-np.log10(0.05), color='red', linestyle='--', 
            linewidth=2, label='α=0.05')
ax5.set_xticks(range(len(distances)))
ax5.set_xticklabels([f'{d:.0f}' for d in distances], fontweight='bold')
ax5.set_xlabel('Distance (km)', fontweight='bold')
ax5.set_ylabel("-log₁₀(p-value)", fontweight='bold')
ax5.set_title("(e) Homogeneity of Variance (Levene's)", fontweight='bold', loc='left')
ax5.legend(fontsize=9)
ax5.grid(True, alpha=0.3, axis='y', linestyle=':')

# Panel 6: Confidence interval comparison - FIXED
ax6 = fig2.add_subplot(gs2[1, 2])

ci_data = []
for config in colors.keys():
    for dist in [50]:  # Focus on 50km
        data = df[(df['configuration'] == config) & 
                  (df['distance_km'] == dist)]['key_rate'].values
        
        mean = np.mean(data)
        ci_95 = stats.t.interval(0.95, len(data)-1, loc=mean, 
                                  scale=stats.sem(data))
        ci_99 = stats.t.interval(0.99, len(data)-1, loc=mean, 
                                  scale=stats.sem(data))
        
        ci_data.append({
            'config': config.replace('_', '\n'),
            'mean': mean,
            'ci_95_lower': ci_95[0],
            'ci_95_upper': ci_95[1],
            'ci_99_lower': ci_99[0],
            'ci_99_upper': ci_99[1]
        })

ci_df = pd.DataFrame(ci_data)
y_pos = np.arange(len(ci_df))

# Plot 99% CI - FIXED
xerr_99_lower = ci_df['mean'].values - ci_df['ci_99_lower'].values
xerr_99_upper = ci_df['ci_99_upper'].values - ci_df['mean'].values
ax6.errorbar(ci_df['mean'], y_pos, 
             xerr=[xerr_99_lower, xerr_99_upper],
             fmt='none', capsize=4, capthick=2, elinewidth=3,
             color='lightblue', label='99% CI', alpha=0.5)

# Plot 95% CI - FIXED
xerr_95_lower = ci_df['mean'].values - ci_df['ci_95_lower'].values
xerr_95_upper = ci_df['ci_95_upper'].values - ci_df['mean'].values
ax6.errorbar(ci_df['mean'], y_pos,
             xerr=[xerr_95_lower, xerr_95_upper],
             fmt='o', capsize=6, capthick=2, elinewidth=2,
             markersize=8, color='darkblue', label='95% CI')

ax6.set_yticks(y_pos)
ax6.set_yticklabels(ci_df['config'], fontsize=8, fontweight='bold')
ax6.set_xlabel('Key Rate (bits/second)', fontweight='bold')
ax6.set_title('(f) Confidence Intervals at 50km', fontweight='bold', loc='left')
ax6.legend(fontsize=9)
ax6.grid(True, alpha=0.3, axis='x', linestyle=':')

plt.suptitle('Statistical Validation Suite: Rigorous Hypothesis Testing', 
             fontsize=16, fontweight='bold', y=0.995)

plt.savefig('app/advanced_analysis/statistical_validation.png', 
            dpi=400, bbox_inches='tight')
plt.savefig('app/advanced_analysis/statistical_validation.pdf', 
            bbox_inches='tight')
plt.close()

print("✅ Figure 2: Statistical Validation Suite")

print("\n" + "="*80)
print("ADVANCED ANALYSIS COMPLETE")
print("="*80)
print("\nGenerated:")
print("  📊 app/advanced_analysis/comprehensive_performance.png")
print("  📊 app/advanced_analysis/statistical_validation.png")
print("="*80)
