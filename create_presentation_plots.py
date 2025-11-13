#!/usr/bin/env python3
"""
PRESENTATION-OPTIMIZED PLOTS
- All figures as 2x2 subplots (4 panels)
- Font size 18 for projection visibility
- High-contrast colors for projection
- Grouped by theme
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats
from scipy.optimize import curve_fit
import glob
import os

print("="*80)
print("CREATING PRESENTATION-OPTIMIZED FIGURES")
print("="*80)

# Load data
csv_files = glob.glob('implementation_comparison/parameter_sweep_*.csv')
latest_csv = max(csv_files, key=lambda x: x.split('_')[-1])
df = pd.read_csv(latest_csv)
df = df[df['success'] == True]

os.makedirs('presentation/figures', exist_ok=True)

# ============================================================================
# PRESENTATION STYLE - LARGE FONTS, HIGH CONTRAST
# ============================================================================
plt.style.use('seaborn-v0_8-talk')
plt.rcParams.update({
    'font.size': 18,
    'axes.labelsize': 20,
    'axes.titlesize': 22,
    'xtick.labelsize': 18,
    'ytick.labelsize': 18,
    'legend.fontsize': 16,
    'figure.titlesize': 24,
    'font.weight': 'bold',
    'axes.labelweight': 'bold',
    'axes.titleweight': 'bold',
    'font.family': 'sans-serif',
    'lines.linewidth': 3,
    'lines.markersize': 10,
})

# HIGH CONTRAST COLORS FOR PROJECTION
colors = {
    'Fiber_Baseline': '#0066CC',      # Bright blue
    'Fiber_Decoy': '#CC0066',         # Bright magenta
    'Freespace_Baseline': '#FF8800',  # Bright orange
    'Freespace_Decoy': '#CC3333'      # Bright red
}

markers = {
    'Fiber_Baseline': 'o',
    'Fiber_Decoy': 's',
    'Freespace_Baseline': '^',
    'Freespace_Decoy': 'D'
}

distances = sorted(df['distance_km'].unique())

# ============================================================================
# FIGURE 1: PERFORMANCE OVERVIEW (4 PANELS)
# ============================================================================
print("\n📊 Creating Figure 1: Performance Overview...")

fig1, axes1 = plt.subplots(2, 2, figsize=(20, 16))
fig1.subplots_adjust(hspace=0.3, wspace=0.3)

# Panel 1: Key Rate vs Distance (log scale)
ax = axes1[0, 0]
for config in colors.keys():
    df_config = df[df['configuration'] == config]
    means = []
    sems = []
    
    for dist in distances:
        df_dist = df_config[df_config['distance_km'] == dist]
        means.append(df_dist['key_rate'].mean())
        sems.append(df_dist['key_rate'].sem())
    
    label = config.replace('_', ' ')
    ax.errorbar(distances, means, yerr=sems, 
                marker=markers[config], label=label,
                capsize=8, linewidth=3, markersize=12,
                color=colors[config], capthick=2)

ax.set_xlabel('Distance (km)', fontweight='bold', fontsize=20)
ax.set_ylabel('Key Rate (bits/second)', fontweight='bold', fontsize=20)
ax.set_title('(a) Key Rate Performance', fontweight='bold', fontsize=22, pad=15)
ax.legend(fontsize=16, loc='upper right', framealpha=0.9)
ax.set_yscale('log')
ax.grid(True, alpha=0.3, which='both', linewidth=1.5)
ax.tick_params(labelsize=18, width=2, length=6)

# Panel 2: QBER vs Distance
ax = axes1[0, 1]
for config in colors.keys():
    df_config = df[df['configuration'] == config]
    means = []
    sems = []
    
    for dist in distances:
        df_dist = df_config[df_config['distance_km'] == dist]
        means.append(df_dist['qber'].mean())
        sems.append(df_dist['qber'].sem())
    
    label = config.replace('_', ' ')
    ax.errorbar(distances, means, yerr=sems,
                marker=markers[config], label=label,
                capsize=8, linewidth=3, markersize=12,
                color=colors[config], capthick=2)

ax.axhline(y=0.11, color='red', linestyle='--', linewidth=3, 
           alpha=0.8, label='Security threshold')
ax.set_xlabel('Distance (km)', fontweight='bold', fontsize=20)
ax.set_ylabel('QBER', fontweight='bold', fontsize=20)
ax.set_title('(b) Error Rate Analysis', fontweight='bold', fontsize=22, pad=15)
ax.legend(fontsize=14, loc='upper left', framealpha=0.9)
ax.grid(True, alpha=0.3, linewidth=1.5)
ax.tick_params(labelsize=18, width=2, length=6)
ax.set_ylim([0, 0.13])

# Panel 3: Efficiency vs Distance
ax = axes1[1, 0]
for config in colors.keys():
    df_config = df[df['configuration'] == config]
    means = []
    sems = []
    
    for dist in distances:
        df_dist = df_config[df_config['distance_km'] == dist]
        means.append(df_dist['efficiency'].mean())
        sems.append(df_dist['efficiency'].sem())
    
    label = config.replace('_', ' ')
    ax.errorbar(distances, means, yerr=sems,
                marker=markers[config], label=label,
                capsize=8, linewidth=3, markersize=12,
                color=colors[config], capthick=2)

ax.set_xlabel('Distance (km)', fontweight='bold', fontsize=20)
ax.set_ylabel('Efficiency (secure/raw)', fontweight='bold', fontsize=20)
ax.set_title('(c) Privacy Amplification Efficiency', fontweight='bold', fontsize=22, pad=15)
ax.legend(fontsize=16, loc='best', framealpha=0.9)
ax.grid(True, alpha=0.3, linewidth=1.5)
ax.tick_params(labelsize=18, width=2, length=6)

# Panel 4: Performance at 50km (Bar chart)
ax = axes1[1, 1]
df_50km = df[df['distance_km'] == 50]

x = np.arange(len(colors))
width = 0.6

means = []
sems = []
labels_list = []
for config in colors.keys():
    df_config = df_50km[df_50km['configuration'] == config]
    means.append(df_config['key_rate'].mean())
    sems.append(df_config['key_rate'].sem())
    labels_list.append(config.replace('_', '\n'))

bars = ax.bar(x, means, width, yerr=sems, capsize=8,
              color=[colors[c] for c in colors.keys()],
              alpha=0.8, edgecolor='black', linewidth=2.5, error_kw={'linewidth': 2.5})

ax.set_ylabel('Key Rate (bits/second)', fontweight='bold', fontsize=20)
ax.set_title('(d) Performance at 50km', fontweight='bold', fontsize=22, pad=15)
ax.set_xticks(x)
ax.set_xticklabels(labels_list, fontsize=16, fontweight='bold')
ax.grid(True, alpha=0.3, axis='y', linewidth=1.5)
ax.tick_params(labelsize=18, width=2, length=6)

plt.suptitle('QKD Performance Analysis: Fiber vs Free-Space', 
             fontsize=26, fontweight='bold', y=0.995)

plt.savefig('presentation/figures/1_performance_overview.png', 
            dpi=300, bbox_inches='tight', facecolor='white')
plt.savefig('presentation/figures/1_performance_overview.pdf', 
            bbox_inches='tight', facecolor='white')
plt.close()

print("✅ Figure 1 saved")

# ============================================================================
# FIGURE 2: STATISTICAL VALIDATION (4 PANELS)
# ============================================================================
print("\n📊 Creating Figure 2: Statistical Validation...")

fig2, axes2 = plt.subplots(2, 2, figsize=(20, 16))
fig2.subplots_adjust(hspace=0.3, wspace=0.3)

# Panel 1: Pairwise t-test matrix (IMPROVED COLORS)
ax = axes2[0, 0]

configs = list(colors.keys())
p_matrix = np.ones((len(configs), len(configs)))

for i, config1 in enumerate(configs):
    for j, config2 in enumerate(configs):
        if i != j:
            data1 = df[df['configuration'] == config1]['key_rate'].values
            data2 = df[df['configuration'] == config2]['key_rate'].values
            _, p_val = stats.ttest_ind(data1, data2)
            p_matrix[i, j] = p_val

log_p_matrix = -np.log10(p_matrix + 1e-300)
np.fill_diagonal(log_p_matrix, 0)

# HIGH CONTRAST COLORMAP FOR PROJECTION
im1 = ax.imshow(log_p_matrix, cmap='hot_r', vmin=0, vmax=50, aspect='auto')
ax.set_xticks(range(len(configs)))
ax.set_yticks(range(len(configs)))
ax.set_xticklabels([c.replace('_', '\n') for c in configs], 
                    fontsize=14, rotation=45, ha='right', fontweight='bold')
ax.set_yticklabels([c.replace('_', ' ') for c in configs], 
                    fontsize=14, fontweight='bold')
ax.set_title('(a) Pairwise Significance', fontweight='bold', fontsize=22, pad=15)

# Add significance markers with better visibility
for i in range(len(configs)):
    for j in range(len(configs)):
        if i != j and p_matrix[i, j] < 0.001:
            ax.text(j, i, '***', ha="center", va="center", 
                   color="cyan", fontsize=20, fontweight='bold')

cbar = plt.colorbar(im1, ax=ax)
cbar.set_label('-log₁₀(p-value)', fontsize=18, fontweight='bold')
cbar.ax.tick_params(labelsize=16)

# Panel 2: ANOVA Results
ax = axes2[0, 1]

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

bars = ax.bar(range(len(distances)), -np.log10(anova_df['p']), 
              color='#0066CC', alpha=0.8, edgecolor='black', linewidth=2.5)
ax.axhline(y=-np.log10(0.001), color='red', linestyle='--', 
           linewidth=3, label='p=0.001', alpha=0.8)
ax.set_xticks(range(len(distances)))
ax.set_xticklabels([f'{d:.0f}' for d in distances], fontweight='bold')
ax.set_xlabel('Distance (km)', fontweight='bold', fontsize=20)
ax.set_ylabel('-log₁₀(p-value)', fontweight='bold', fontsize=20)
ax.set_title('(b) ANOVA Analysis', fontweight='bold', fontsize=22, pad=15)
ax.legend(fontsize=16)
ax.grid(True, alpha=0.3, axis='y', linewidth=1.5)
ax.tick_params(labelsize=18, width=2, length=6)

# Panel 3: Power Analysis
ax = axes2[1, 0]

sample_sizes = np.arange(5, 35, 5)
powers = []

for n in sample_sizes:
    config1_data = df[df['configuration'] == 'Fiber_Baseline']['key_rate'].values
    config2_data = df[df['configuration'] == 'Fiber_Decoy']['key_rate'].values
    
    power_estimates = []
    for _ in range(100):
        sample1 = np.random.choice(config1_data, size=min(n, len(config1_data)), replace=False)
        sample2 = np.random.choice(config2_data, size=min(n, len(config2_data)), replace=False)
        _, p_val = stats.ttest_ind(sample1, sample2)
        power_estimates.append(1 if p_val < 0.05 else 0)
    
    powers.append(np.mean(power_estimates))

ax.plot(sample_sizes, powers, marker='o', linewidth=4, 
        markersize=14, color='#00AA00')
ax.axhline(y=0.8, color='red', linestyle='--', linewidth=3, 
           label='Power = 0.8', alpha=0.8)
ax.fill_between(sample_sizes, 0.8, 1.0, color='green', alpha=0.2)
ax.set_xlabel('Sample Size (n)', fontweight='bold', fontsize=20)
ax.set_ylabel('Statistical Power', fontweight='bold', fontsize=20)
ax.set_title('(c) Power Analysis (n=30)', fontweight='bold', fontsize=22, pad=15)
ax.legend(fontsize=16)
ax.grid(True, alpha=0.3, linewidth=1.5)
ax.set_ylim([0, 1.05])
ax.tick_params(labelsize=18, width=2, length=6)

# Panel 4: Effect Size Matrix
ax = axes2[1, 1]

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

im = ax.imshow(effect_matrix, cmap='RdBu_r', vmin=-15, vmax=15, aspect='auto')
ax.set_xticks(range(len(configs)))
ax.set_yticks(range(len(configs)))
ax.set_xticklabels([c.replace('_', '\n') for c in configs], 
                    fontsize=14, rotation=45, ha='right', fontweight='bold')
ax.set_yticklabels([c.replace('_', ' ') for c in configs], 
                    fontsize=14, fontweight='bold')
ax.set_title("(d) Effect Sizes (Cohen's d)", fontweight='bold', fontsize=22, pad=15)

for i in range(len(configs)):
    for j in range(len(configs)):
        if i != j:
            ax.text(j, i, f'{effect_matrix[i, j]:.1f}',
                   ha="center", va="center", color="black", 
                   fontsize=16, fontweight='bold')

cbar = plt.colorbar(im, ax=ax)
cbar.set_label("Cohen's d", fontsize=18, fontweight='bold')
cbar.ax.tick_params(labelsize=16)

plt.suptitle('Statistical Validation: Rigorous Hypothesis Testing', 
             fontsize=26, fontweight='bold', y=0.995)

plt.savefig('presentation/figures/2_statistical_validation.png', 
            dpi=300, bbox_inches='tight', facecolor='white')
plt.savefig('presentation/figures/2_statistical_validation.pdf', 
            bbox_inches='tight', facecolor='white')
plt.close()

print("✅ Figure 2 saved")

# ============================================================================
# FIGURE 3: OPTIMIZATION ANALYSIS (4 PANELS)
# ============================================================================
print("\n📊 Creating Figure 3: Optimization Analysis...")

fig3, axes3 = plt.subplots(2, 2, figsize=(20, 16))
fig3.subplots_adjust(hspace=0.3, wspace=0.3)

# Panel 1: Fiber vs Free-space Ratio
ax = axes3[0, 0]

fiber_baseline_means = []
freespace_baseline_means = []

for dist in distances:
    fiber_data = df[(df['configuration'] == 'Fiber_Baseline') & 
                    (df['distance_km'] == dist)]['key_rate'].mean()
    freespace_data = df[(df['configuration'] == 'Freespace_Baseline') & 
                        (df['distance_km'] == dist)]['key_rate'].mean()
    
    fiber_baseline_means.append(fiber_data)
    freespace_baseline_means.append(freespace_data)

performance_ratio = np.array(fiber_baseline_means) / np.array(freespace_baseline_means)

ax.plot(distances, performance_ratio, marker='o', linewidth=4, 
        markersize=14, color='#CC00CC')
ax.axhline(y=1.0, color='gray', linestyle='--', linewidth=3, alpha=0.7)
ax.fill_between(distances, 0.9, 1.1, color='green', alpha=0.2, 
                label='±10% equivalence')
ax.set_xlabel('Distance (km)', fontweight='bold', fontsize=20)
ax.set_ylabel('Fiber / Free-space Ratio', fontweight='bold', fontsize=20)
ax.set_title('(a) Implementation Comparison', fontweight='bold', fontsize=22, pad=15)
ax.legend(fontsize=16)
ax.grid(True, alpha=0.3, linewidth=1.5)
ax.tick_params(labelsize=18, width=2, length=6)

# Panel 2: Coefficient of Variation (Stability)
ax = axes3[0, 1]

for config in colors.keys():
    cvs = []
    for dist in distances:
        df_subset = df[(df['configuration'] == config) & 
                       (df['distance_km'] == dist)]
        cv = (df_subset['key_rate'].std() / df_subset['key_rate'].mean()) * 100
        cvs.append(cv)
    
    ax.plot(distances, cvs, marker=markers[config], linewidth=3, markersize=12,
           label=config.replace('_', ' '), color=colors[config])

ax.axhline(y=10, color='green', linestyle='--', linewidth=3, 
           alpha=0.6, label='Excellent (<10%)')
ax.axhline(y=20, color='orange', linestyle='--', linewidth=3,
           alpha=0.6, label='Acceptable (<20%)')
ax.set_xlabel('Distance (km)', fontweight='bold', fontsize=20)
ax.set_ylabel('Coefficient of Variation (%)', fontweight='bold', fontsize=20)
ax.set_title('(b) Measurement Stability', fontweight='bold', fontsize=22, pad=15)
ax.legend(fontsize=14, loc='upper left', framealpha=0.9)
ax.grid(True, alpha=0.3, linewidth=1.5)
ax.tick_params(labelsize=18, width=2, length=6)

# Panel 3: Cost-Benefit Analysis
ax = axes3[1, 0]

for config in colors.keys():
    df_config = df[df['configuration'] == config]
    
    avg_key_rate = df_config['key_rate'].mean()
    avg_qber = df_config['qber'].mean()
    avg_efficiency = df_config['efficiency'].mean()
    size = avg_efficiency * 2000
    
    ax.scatter(avg_qber, avg_key_rate, s=size, alpha=0.7,
              color=colors[config], edgecolor='black', linewidth=3,
              label=f"{config.replace('_', ' ')}\n(η={avg_efficiency:.2f})")

ax.set_xlabel('Average QBER', fontweight='bold', fontsize=20)
ax.set_ylabel('Average Key Rate (bps)', fontweight='bold', fontsize=20)
ax.set_title('(c) Security vs Performance', fontweight='bold', fontsize=22, pad=15)
ax.set_yscale('log')
ax.legend(fontsize=14, loc='upper right', framealpha=0.9)
ax.grid(True, alpha=0.3, which='both', linewidth=1.5)
ax.tick_params(labelsize=18, width=2, length=6)

# Panel 4: Optimal Operating Distance
ax = axes3[1, 1]

for config in colors.keys():
    df_config = df[df['configuration'] == config]
    goodness = []
    
    for dist in distances:
        df_dist = df_config[df_config['distance_km'] == dist]
        kr = df_dist['key_rate'].mean()
        eff = df_dist['efficiency'].mean()
        qber = df_dist['qber'].mean()
        
        g = (kr * eff) / (qber + 0.001)
        goodness.append(g)
    
    ax.plot(distances, goodness, marker=markers[config], linewidth=3, markersize=12,
           label=config.replace('_', ' '), color=colors[config])

ax.set_xlabel('Distance (km)', fontweight='bold', fontsize=20)
ax.set_ylabel('Goodness Score', fontweight='bold', fontsize=20)
ax.set_title('(d) Optimal Operating Point', fontweight='bold', fontsize=22, pad=15)
ax.legend(fontsize=16, loc='upper right', framealpha=0.9)
ax.grid(True, alpha=0.3, linewidth=1.5)
ax.set_yscale('log')
ax.tick_params(labelsize=18, width=2, length=6)

plt.suptitle('Optimization Analysis: Finding Best Operating Conditions', 
             fontsize=26, fontweight='bold', y=0.995)

plt.savefig('presentation/figures/3_optimization_analysis.png', 
            dpi=300, bbox_inches='tight', facecolor='white')
plt.savefig('presentation/figures/3_optimization_analysis.pdf', 
            bbox_inches='tight', facecolor='white')
plt.close()

print("✅ Figure 3 saved")

# ============================================================================
# FIGURE 4: PREDICTIVE MODELING (4 PANELS)
# ============================================================================
print("\n📊 Creating Figure 4: Predictive Modeling...")

fig4, axes4 = plt.subplots(2, 2, figsize=(20, 16))
fig4.subplots_adjust(hspace=0.3, wspace=0.3)

# Panel 1: Exponential Decay Fits
ax = axes4[0, 0]

def exp_decay(x, a, b):
    return a * np.exp(-b * x)

for config in list(colors.keys())[:2]:  # Fiber configs
    df_config = df[df['configuration'] == config]
    distances_model = sorted(df_config['distance_km'].unique())
    means_model = [df_config[df_config['distance_km'] == d]['key_rate'].mean() 
                   for d in distances_model]
    
    try:
        popt, _ = curve_fit(exp_decay, distances_model, means_model, p0=[10000, 0.03])
        x_fit = np.linspace(min(distances_model), max(distances_model), 100)
        y_fit = exp_decay(x_fit, *popt)
        
        from sklearn.metrics import r2_score
        r2 = r2_score(means_model, exp_decay(np.array(distances_model), *popt))
        
        ax.scatter(distances_model, means_model, s=150, color=colors[config], 
                  edgecolor='black', linewidth=2, zorder=5)
        ax.plot(x_fit, y_fit, '--', linewidth=3,
               label=f"{config.replace('_', ' ')}\n(R²={r2:.4f}, λ={1/popt[1]:.1f}km)",
               color=colors[config])
    except:
        pass

ax.set_xlabel('Distance (km)', fontweight='bold', fontsize=20)
ax.set_ylabel('Key Rate (bits/second)', fontweight='bold', fontsize=20)
ax.set_title('(a) Exponential Decay Models', fontweight='bold', fontsize=22, pad=15)
ax.legend(fontsize=14, loc='upper right', framealpha=0.9)
ax.set_yscale('log')
ax.grid(True, alpha=0.3, which='both', linewidth=1.5)
ax.tick_params(labelsize=18, width=2, length=6)

# Panel 2: Prediction Intervals
ax = axes4[0, 1]

config = 'Fiber_Decoy'
df_config = df[df['configuration'] == config]

means = []
stds = []
for dist in distances:
    df_dist = df_config[df_config['distance_km'] == dist]
    means.append(df_dist['key_rate'].mean())
    stds.append(df_dist['key_rate'].std())

means = np.array(means)
stds = np.array(stds)

ax.fill_between(distances, means - 1.96*stds, means + 1.96*stds,
                alpha=0.3, color='lightblue', label='95% Prediction Interval')
ax.plot(distances, means, 'o-', linewidth=4, markersize=14,
        color='#0066CC', label='Mean')
ax.plot(distances, means + 1.96*stds, '--', color='blue', linewidth=2)
ax.plot(distances, means - 1.96*stds, '--', color='blue', linewidth=2)

ax.set_xlabel('Distance (km)', fontweight='bold', fontsize=20)
ax.set_ylabel('Key Rate (bits/second)', fontweight='bold', fontsize=20)
ax.set_title('(b) Prediction Intervals', fontweight='bold', fontsize=22, pad=15)
ax.legend(fontsize=16, loc='upper right', framealpha=0.9)
ax.grid(True, alpha=0.3, linewidth=1.5)
ax.tick_params(labelsize=18, width=2, length=6)

# Panel 3: Sample Size vs Accuracy
ax = axes4[1, 0]

config = 'Freespace_Baseline'
dist = 50

df_subset = df[(df['configuration'] == config) & (df['distance_km'] == dist)]
true_mean = df_subset['key_rate'].mean()

sample_sizes = range(5, 31, 5)
estimation_errors = []

for n in sample_sizes:
    errors = []
    for _ in range(100):
        sample = np.random.choice(df_subset['key_rate'].values, size=n, replace=False)
        estimated_mean = np.mean(sample)
        error = abs(estimated_mean - true_mean) / true_mean * 100
        errors.append(error)
    
    estimation_errors.append(np.mean(errors))

ax.plot(sample_sizes, estimation_errors, 'o-', linewidth=4, 
        markersize=14, color='#CC0000')
ax.axhline(y=5, color='green', linestyle='--', linewidth=3,
          alpha=0.7, label='<5% error')
ax.fill_between(sample_sizes, 0, 5, color='green', alpha=0.2)
ax.set_xlabel('Sample Size (n)', fontweight='bold', fontsize=20)
ax.set_ylabel('Mean Estimation Error (%)', fontweight='bold', fontsize=20)
ax.set_title('(c) Sample Size Justification', fontweight='bold', fontsize=22, pad=15)
ax.legend(fontsize=16, framealpha=0.9)
ax.grid(True, alpha=0.3, linewidth=1.5)
ax.tick_params(labelsize=18, width=2, length=6)

# Panel 4: Extrapolation to 150km
ax = axes4[1, 1]

for config in list(colors.keys())[:2]:  # Fiber configs
    df_config = df[df['configuration'] == config]
    distances_known = sorted(df_config['distance_km'].unique())
    means_known = [df_config[df_config['distance_km'] == d]['key_rate'].mean() 
                   for d in distances_known]
    
    try:
        popt, _ = curve_fit(exp_decay, distances_known, means_known, p0=[10000, 0.03])
        
        x_extrap = np.linspace(25, 150, 200)
        y_extrap = exp_decay(x_extrap, *popt)
        
        ax.plot(distances_known, means_known, 'o', markersize=14,
               color=colors[config], label=f'{config.replace("_", " ")} (measured)')
        ax.plot(x_extrap, y_extrap, '--', linewidth=3, color=colors[config],
               alpha=0.7, label=f'{config.replace("_", " ")} (extrapolated)')
    except:
        pass

ax.axvline(x=100, color='gray', linestyle=':', linewidth=3, alpha=0.7)
ax.text(85, 50, 'Measured', fontsize=16, color='gray', fontweight='bold')
ax.text(115, 50, 'Extrapolation', fontsize=16, color='gray', fontweight='bold')

ax.set_xlabel('Distance (km)', fontweight='bold', fontsize=20)
ax.set_ylabel('Key Rate (bits/second)', fontweight='bold', fontsize=20)
ax.set_title('(d) Extrapolation to 150km', fontweight='bold', fontsize=22, pad=15)
ax.legend(fontsize=14, loc='upper right', framealpha=0.9)
ax.set_yscale('log')
ax.set_xlim([20, 155])
ax.grid(True, alpha=0.3, which='both', linewidth=1.5)
ax.tick_params(labelsize=18, width=2, length=6)

plt.suptitle('Predictive Modeling: Forecasting QKD Performance', 
             fontsize=26, fontweight='bold', y=0.995)

plt.savefig('presentation/figures/4_predictive_modeling.png', 
            dpi=300, bbox_inches='tight', facecolor='white')
plt.savefig('presentation/figures/4_predictive_modeling.pdf', 
            bbox_inches='tight', facecolor='white')
plt.close()

print("✅ Figure 4 saved")

print("\n" + "="*80)
print("🎉 ALL PRESENTATION FIGURES CREATED")
print("="*80)
print("\n📊 Generated 4 figures (each with 4 subplots):")
print("   1. 1_performance_overview.png")
print("   2. 2_statistical_validation.png")
print("   3. 3_optimization_analysis.png")
print("   4. 4_predictive_modeling.png")
print("\n✅ All figures:")
print("   - Font size: 18 (readable on projector)")
print("   - High contrast colors")
print("   - 2x2 subplot layout")
print("   - 300 DPI resolution")
print("   - White background")
print("\n" + "="*80)
