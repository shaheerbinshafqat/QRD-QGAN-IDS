# ema_threshold.py — EMA threshold utilities (thesis Phase III only; not used in the paper's results)
import numpy as np


def compute_ema(series, alpha=0.3):
    ema = np.zeros_like(series, dtype=float)
    ema[0] = series[0]
    for i in range(1, len(series)):
        ema[i] = alpha * series[i] + (1 - alpha) * ema[i - 1]
    return ema


def adaptive_threshold(series, alpha=0.3, n_std=2.0):
    ema = compute_ema(series, alpha=alpha)
    sd = np.std(series - ema)
    return ema, ema + n_std * sd, ema - n_std * sd


def entropy_score(values, bins=20):
    hist, _ = np.histogram(values, bins=bins, density=True)
    hist = hist[hist > 0]
    p = hist / hist.sum()
    return -np.sum(p * np.log2(p))


print("ema_threshold.py loaded — compute_ema, adaptive_threshold, entropy_score ready")
