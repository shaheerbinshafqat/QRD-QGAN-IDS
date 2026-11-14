# recovery.py — session recovery helpers
import os
import glob

try:
    from config import CHECKPOINTS, MODELS
except ImportError:
    CHECKPOINTS = '/content/drive/MyDrive/QRD_QGAN_IDS/checkpoints/'
    MODELS = '/content/drive/MyDrive/QRD_QGAN_IDS/models/'


def find_latest_checkpoint(phase_num, pattern='*.pt'):
    c = glob.glob(CHECKPOINTS + f'phase{phase_num}/{pattern}')
    return max(c, key=os.path.getmtime) if c else None


def resume_summary(phase_num):
    d = CHECKPOINTS + f'phase{phase_num}/'
    if not os.path.exists(d):
        print(f"No checkpoint directory yet for phase {phase_num}."); return
    print(f"Checkpoint files found for phase {phase_num}:")
    for f in sorted(os.listdir(d)):
        print(f"  {f:<40} {os.path.getsize(d + f) / 1024:>8.1f} KB")
    print("\n✓ marked COMPLETE" if os.path.exists(d + 'complete.flag') else "\n✗ not marked complete")


print("recovery.py loaded — find_latest_checkpoint, resume_summary ready")
