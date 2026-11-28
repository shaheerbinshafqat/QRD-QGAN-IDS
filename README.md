# QRD-QGAN-IDS

Code and results for the paper

> **Defending Network Intrusion Detection Against Hybrid-QGAN Feature-Space Evasion, with Post-Quantum Model Provenance**
> Shaheer Bin Shafqat and Qaisar Shafi, FAST-NUCES (under review, *Journal of Information Security and Applications*)

A hybrid quantum GAN (8 qubits, 6 layers, 120 trainable parameters; simulated with PennyLane) learns benign flow features and produces flows that evade a five-class IDS (an ensemble of a DNN, a CNN and an LSTM) on BCCC-CSE-CIC-IDS2018. The repository covers:

- the data audit and the rebuilt, session-balanced data;
- the attack, with non-learned and classical baselines;
- the defense (adversarial retraining, ensemble weighting, temperature scaling and a confidence override) and its evaluation over five independent runs;
- a provenance layer based on ML-DSA-44 and ML-KEM-512.

## Main results (mean over 5 runs, revision v1.8)

| | Evasion |
|---|---|
| Undefended ensemble | 99.34% |
| Non-learned benign marginals, undefended | 99.49% |
| Full defense, same generator | 11.15% |
| Full defense, 4 unseen QGANs | 13.60% |
| Full defense, matched classical GAN (160 parameters) | 10.02% |
| Full defense, QGAN features on real attack flows | 0.6–7.5% |
| Full defense, PGD (white-box) | 52.21% |
| Full defense, adaptive attacker | 17.83% |

- **False positives.** The full defense raises the benign false-positive rate from 0.03% to 5.70%. On two unseen capture days it is 4.91%.
- **Matched false-positive rate.** At the same rate (5.7%), a threshold on the undefended ensemble leaves 84.6% evasion by unseen QGANs.
- **Provenance.** The provenance layer blocks all 7 tampering scenarios tested, including a rollback that would restore 99.25% evasion.

All tables and figures are in [`results/`](results/).

## Repository layout

```
setup/              helper modules: copy these to the Drive project root
notebooks/pipeline/ 01–03: raw data → original pools → feature selection (defines the 25 + 8 features)
notebooks/audit/    R0, R0b, R0c: audit of the original data that found the timestamp artifact (paper Sect. 4.2)
notebooks/v2/       P1–P2: rebuilt, session-balanced data; R2–R12: all experiments of the paper; R6: figures and tables
results/figures/    paper figures (v1.8)
results/tables/     LaTeX tables and CSVs used in the paper (v1.8)
tools/              package_release_assets.ipynb: builds the archive of trained artifacts
```

## Running order

All notebooks run on Google Colab with Google Drive mounted. The project root is `/content/drive/MyDrive/QRD_QGAN_IDS/`; change `DRIVE_PATH` in `setup/config.py` to use another location.

- **Outputs.** The `v2` notebooks write everything to `QRD_QGAN_IDS/revision2/`.
- **Resuming.** Every notebook saves its progress to Drive and resumes after a disconnect, so rerunning all cells is safe.
- **Free Colab plan.** Run one notebook per session.
- **Seeds.** 42, 101, 202, 303 and 404.

| # | Notebook | Purpose | Hardware, time |
|---|---|---|---|
| 1 | `pipeline/01_pool_extraction` | Deduplicated, validated pool per class (original data) | CPU, about 8 h, resumable |
| 2 | `pipeline/02_data_preparation` | Balanced sample and column classification (original data) | CPU, about 30 min |
| 3 | `pipeline/03_feature_selection` | 25 classifier features (MI + redundancy filter) and 8 generator features (suitability score); writes `checkpoints/phase2/selected_features.json` | CPU, about 10 min |
| – | `audit/R0`, `R0b`, `R0c` | Audit of the original data (timestamp artifact, accuracy ceiling). Optional; R0 and R0b need artifacts of the first version | CPU, 10–20 min each |
| 4 | `v2/P1_Session_Pools` | Uniform random sample of every capture session (class × label × day) from the 34 raw files; ≥2 packets | CPU, 3–6 h, resumes per file |
| 5 | `v2/P2_Session_Splits` | Removes no-content flows, builds train/val/test (70/15/15) and the held-out sessions, scaler, data gates, DDoS cross-tool test | CPU, 30–45 min |
| – | `v2/P2b_Conflict_Diagnosis` | Diagnosis that found the refused FTP / SlowHTTPTest connections. Optional | CPU, about 5 min |
| 6 | `v2/R2_QGAN_5Seeds` | Hybrid QGAN, 5 independent runs | CPU, about 90 min per run |
| 7 | `v2/R3_Pipeline_5Seeds` | Adversarial sets, baselines, retraining, decision layer (S0–S4), held-out sessions | T4 GPU, 20–30 min per run |
| 8 | `v2/R4_Unseen_Attacks_Adaptive` | 4-layer QGAN, classical GAN, FGSM/PGD, adaptive attacker | CPU, 2.5–3 h |
| 9 | `v2/R5_Statistics` | Paired tests (Holm), CIs, QGAN vs. classical, τ sweep, base rates, coverage/density | CPU, about 5 min |
| 10 | `v2/R8_Confusion_Matrices` | Per-model confusion matrices | CPU, 10–15 min |
| 11 | `v2/R9_Per_Model_Pipeline` | Evasion per model at each defense step | CPU, 10–15 min |
| 12 | `v2/R10_Baselines_MatchedFPR_AttackDonors_GenSize` | Non-learned baselines, matched-FPR comparison, QGAN features on attack flows, classical size sweep, joint realism (C2ST, correlation error) | CPU, 1–1.5 h, resumable |
| 13 | `v2/R11_FeatureAudit_SinglePacket` | Capture-day and tool signals, feature groups, feature re-selection, single-packet and no-content flows | CPU, 45–75 min |
| 14 | `v2/R12_Labelling` | Retraining with an Adversarial class and with binary labels; matched-FPR comparison | T4 GPU, 1.5–2 h, resumable |
| 15 | `v2/R7_PQC_Provenance` | Signed hash chain, verify-then-load, tampering tests, signed decision log, encrypted bundle, costs | CPU; first run builds liboqs (15–20 min, cached) |
| 16 | `v2/R6_Figures_Tables` | All paper figures and LaTeX tables into `revision2/r6/` | CPU, about 3 min |

## Reproducing

1. **Get the data.** Download BCCC-CSE-CIC-IDS2018 from the Behaviour-Centric Cybersecurity Center (BCCC), York University, and place the 34 CSV files in `QRD_QGAN_IDS/data/raw/`. The raw data are not redistributed here.
2. **Copy the helpers.** Upload the five files in `setup/` to `QRD_QGAN_IDS/`.
3. **Run the notebooks** in the order above.
   - Steps 1–3 only define the feature lists. If you received `selected_features.json`, place it in `checkpoints/phase2/` and start at step 4.
   - `R7` installs `liboqs-python==0.16.0.2`; the QGAN notebooks install `pennylane`.

## Artifacts and code availability

The code, trained generators and classifiers, adversarial test sets, decision configurations, signed provenance manifest and the signer's public key are available from the corresponding author on reasonable request, as stated in the paper.

These artifacts are shared on request rather than publicly because the generator and the adversarial sets are dual-use. The archive is built with `tools/package_release_assets.ipynb`. With it, steps 6–16 can be checked without retraining:
1. Unpack it into `QRD_QGAN_IDS/`.
2. Run P1 and P2 to rebuild the data.
3. Run R5, R6, R8 and R9.

`R7` verifies every artifact against the signed manifest before loading it.

## Terminology (paper ↔ code)

| Paper | Code |
|---|---|
| feature suitability score (Eq. 2) | `QRSf` |
| fidelity score φ (Eq. 4) | `QFS` |
| generator features (8) / classifier features (25) | `k_quantum` / `k_classical` |
| stages S0–S4 | undefended, + retraining, + F1 weights, + temperature, + override (τ = 0.60) |
| rebuilt data | `revision2/`, notebooks `v2/` (the first version's results are in `revision/` and are no longer used) |

## Data and ethics

The study uses a public, labelled research dataset that contains no personal data. The generator produces feature vectors, not packets, and cannot be used to send traffic. Signing keys are never published or shared; only the public key needed to verify the manifest is shared.

## Citation

See [`CITATION.cff`](CITATION.cff). Please also cite the dataset:
Shafi, M., Lashkari, A.H., Roudsari, A.H.: Toward Generating a Large Scale Intrusion Detection Dataset and Intruders Behavioral Profiling Using Network and Transportation Layers Traffic Flow Analyzer (NTLFlowLyzer). *Journal of Network and Systems Management* 33, 44 (2025). https://doi.org/10.1007/s10922-025-09917-0
