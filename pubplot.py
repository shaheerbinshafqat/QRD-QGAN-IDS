# pubplot.py — figure/table saving utilities
import os
import matplotlib.pyplot as plt

COLORS = {'benign': '#2CA858', 'ddos': '#D9534F', 'dos': '#E8A33D', 'bruteforce': '#5C6BC0',
          'botnet': '#8E44AD', 'primary': '#2874A6', 'muted': '#95A5A6'}
CLASS_COLORS = {'Benign': COLORS['benign'], 'DDoS': COLORS['ddos'], 'DoS': COLORS['dos'],
                'BruteForce': COLORS['bruteforce'], 'Botnet': COLORS['botnet']}

plt.rcParams.update({'figure.dpi': 100, 'savefig.dpi': 300, 'font.size': 10, 'axes.titlesize': 12,
                     'axes.labelsize': 10, 'legend.fontsize': 9, 'figure.facecolor': 'white',
                     'axes.facecolor': 'white', 'savefig.facecolor': 'white'})


def save_fig(fig, phase_num, filename, reporting_base):
    p = reporting_base + f"phase{phase_num}/figures/{filename}"
    os.makedirs(os.path.dirname(p), exist_ok=True)
    fig.savefig(p, dpi=300, bbox_inches="tight")
    print(f"  Saved: thesis_reporting/phase{phase_num}/figures/{filename}")


def save_table(df, phase_num, filename, reporting_base):
    p = reporting_base + f"phase{phase_num}/tables/{filename}"
    os.makedirs(os.path.dirname(p), exist_ok=True)
    df.to_csv(p, index=False)
    print(f"  Saved: thesis_reporting/phase{phase_num}/tables/{filename}")


def save_master_fig(fig, filename, reporting_base):
    p = reporting_base + f"master_figures/{filename}"
    os.makedirs(os.path.dirname(p), exist_ok=True)
    fig.savefig(p, dpi=300, bbox_inches="tight")
    print(f"  Saved: thesis_reporting/master_figures/{filename}")


def save_master_table(df, filename, reporting_base):
    p = reporting_base + f"master_tables/{filename}"
    os.makedirs(os.path.dirname(p), exist_ok=True)
    df.to_csv(p, index=False)
    print(f"  Saved: thesis_reporting/master_tables/{filename}")


print("pubplot.py loaded — save_fig, save_table, save_master_fig, save_master_table ready")
