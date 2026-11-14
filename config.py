# config.py — project-wide constants. Copy this folder's five .py files to the Drive project root.
# Phase-specific hyperparameters live in each notebook.
import os
import torch
import random
import numpy as np

# Reproducibility
RANDOM_SEED = 42

def set_all_seeds(seed=RANDOM_SEED):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)

DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# Root path (Google Drive in Colab). Change this if you run elsewhere.
DRIVE_PATH = '/content/drive/MyDrive/QRD_QGAN_IDS/'

DATA_RAW = DRIVE_PATH + 'data/raw/'
DATA_INTERIM = DRIVE_PATH + 'data/interim/'
DATA_SPLITS = DRIVE_PATH + 'data/splits/'
DATA_PROCESSED = DRIVE_PATH + 'data/processed/'
DATA_QGAN = DRIVE_PATH + 'data/qgan/'
MODELS = DRIVE_PATH + 'models/'
SCALERS = DRIVE_PATH + 'scalers/'
CHECKPOINTS = DRIVE_PATH + 'checkpoints/'
RESULTS = DRIVE_PATH + 'results/'
REPORTING = DRIVE_PATH + 'thesis_reporting/'
NOTEBOOKS = DRIVE_PATH + 'notebooks/'
VERIFICATION = DRIVE_PATH + 'verification/'
LOGS = DRIVE_PATH + 'logs/'

LABEL_COL = 'label'

# Raw BCCC-CSE-CIC-IDS2018 labels -> 5 classes.
# SQL Injection (106 flows) and Infiltration (5 flows) are excluded.
LABEL_MAP = {
    'DDoS_HOIC': 'DDoS', 'DDoS_LOIC_HTTP': 'DDoS', 'DDOS attack-HOIC': 'DDoS',
    'DDOS attack-LOIC-UDP': 'DDoS',
    'DoS_HULK': 'DoS', 'DoS_SlowHTTP': 'DoS', 'DoS_Golden_Eye': 'DoS',
    'DoS_Slowloris': 'DoS', 'DoS attacks-Hulk': 'DoS', 'DoS attacks-SlowHTTPTest': 'DoS',
    'DoS attacks-GoldenEye': 'DoS', 'DoS attacks-Slowloris': 'DoS',
    'Brute_Force_FTP': 'BruteForce', 'Brute_Force_SSH': 'BruteForce',
    'Brute_Force_Web': 'BruteForce', 'Brute_Force_XSS': 'BruteForce',
    'FTP-BruteForce': 'BruteForce', 'SSH-Bruteforce': 'BruteForce',
    'Brute Force -Web': 'BruteForce', 'Brute Force -XSS': 'BruteForce',
    'Bot': 'Botnet',
    'Benign': 'Benign', 'benign': 'Benign', 'BENIGN': 'Benign',
}
EXCLUDED_LABELS = ['SQL Injection', 'SQL_Injection', 'Infilteration', 'Infiltration']
NUM_CLASSES = 5  # Benign, DDoS, DoS, BruteForce, Botnet

SAMPLES_PER_CLASS = 150_000     # each attack class
SAMPLES_BENIGN = 450_000        # 3:1 benign:attack-class
QGAN_PER_CLASS = 5_000
QGAN_BENIGN = 15_000

TRAIN_RATIO = 0.70
VAL_RATIO = 0.15
TEST_RATIO = 0.15

TARGET_EVASION = 0.15
QFS_THRESHOLD = 0.70            # fidelity threshold phi_min (paper Eq. 4)

print(f"config.py loaded | Device:{DEVICE} | LabelCol:{LABEL_COL} | Map:{len(LABEL_MAP)} entries")
