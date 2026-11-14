# ckpt.py — checkpoint, resume and logging utilities
import json
import os
import datetime

try:
    from config import CHECKPOINTS, LOGS
except ImportError:
    CHECKPOINTS = '/content/drive/MyDrive/QRD_QGAN_IDS/checkpoints/'
    LOGS = '/content/drive/MyDrive/QRD_QGAN_IDS/logs/'


def _phase_dir(phase_num):
    return CHECKPOINTS + f'phase{phase_num}/'


def save_ckpt(data, phase_num, filename):
    """Save a dict as JSON to checkpoints/phase{N}/{filename}."""
    os.makedirs(_phase_dir(phase_num), exist_ok=True)
    path = _phase_dir(phase_num) + filename

    def _default(o):
        import numpy as np
        if isinstance(o, (np.integer,)): return int(o)
        if isinstance(o, (np.floating,)): return float(o)
        if isinstance(o, (np.ndarray,)): return o.tolist()
        if isinstance(o, (np.bool_,)): return bool(o)
        return str(o)

    with open(path, 'w') as f:
        json.dump(data, f, indent=2, default=_default)
    print(f"  ✓ Saved: checkpoints/phase{phase_num}/{filename}")
    return data


def load_ckpt(phase_num, filename):
    """Load a JSON checkpoint from checkpoints/phase{N}/{filename}."""
    with open(_phase_dir(phase_num) + filename, 'r') as f:
        return json.load(f)


def checkpoint_exists(phase_num, filename):
    return os.path.exists(_phase_dir(phase_num) + filename)


def mark_complete(phase_num):
    os.makedirs(_phase_dir(phase_num), exist_ok=True)
    with open(_phase_dir(phase_num) + 'complete.flag', 'w') as f:
        f.write(f"Phase {phase_num} completed at {datetime.datetime.now().isoformat()}\n")
    print(f"  ✓ Phase {phase_num} marked complete")


def phase_complete(phase_num):
    return os.path.exists(_phase_dir(phase_num) + 'complete.flag')


def log_message(phase_num, message):
    """Append a timestamped log entry to logs/phase{N}_log.txt and print it."""
    os.makedirs(LOGS, exist_ok=True)
    print(f"  [LOG] {message}")
    with open(LOGS + f'phase{phase_num}_log.txt', 'a') as f:
        f.write(f"[{datetime.datetime.now().isoformat()}] Phase {phase_num}: {message}\n")


def get_log(phase_num):
    p = LOGS + f'phase{phase_num}_log.txt'
    return open(p).read() if os.path.exists(p) else None


print("ckpt.py loaded — save_ckpt, load_ckpt, mark_complete, phase_complete, log_message ready")
