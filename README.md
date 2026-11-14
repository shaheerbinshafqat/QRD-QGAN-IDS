# QRD-QGAN-IDS

Code and results for the paper

> **Defending Learning-Based Intrusion Detection Against Hybrid-QGAN Feature-Space Evasion, with a Post-Quantum Provenance Layer**
> Shaheer Bin Shafqat and Qaisar Shafi, FAST-NUCES (under review, *International Journal of Information Security*)

A hybrid quantum GAN (8 qubits, 6 layers, 160 parameters; simulated with PennyLane) learns benign flow features and produces flows that evade a five-class IDS (an ensemble of a DNN, a CNN and an LSTM) on BCCC-CSE-CIC-IDS2018. The repository covers the data audit, the attack, the defense (adversarial retraining, ensemble weighting, temperature scaling and a confidence override), its evaluation over five independent runs, and a provenance layer based on ML-DSA-44 and ML-KEM-512.

## Main results (mean over 5 runs)

| | Evasion |
|---|---|
| Undefended ensemble | 98.99% |
| Full defense, same generator | 12.41% |
| Full defense, 4 unseen generators | 14.11% |
| Full defense, matched classical GAN | 15.50% |
| Full defense, PGD (white-box) | 50.26% |
| Full defense, adaptive attacker | 20.54% |

The defense raises the benign false-positive rate from 0.01% to 10.03%. The provenance layer blocks all 7 tampering scenarios tested, including a rollback that would restore 98.95% evasion. All tables and figures are in [`results/`](results/).

## Repository layout

```
setup/                  helper modules: copy these to the Drive project root
notebooks/pipeline/     01–03: raw data → class pools → feature selection
notebooks/revision/     R0–R9: audit, cleaned data, experiments, statistics, figures, provenance
results/tables/         LaTeX tables and CSVs used in the paper
results/figures/        paper figures
tools/                  package_release_assets.ipynb: builds the release archive of trained artifacts
```

## Running order

All notebooks run on Google Colab with Google Drive mounted. The project root is `/content/drive/MyDrive/QRD_QGAN_IDS/`; change `DRIVE_PATH` in `setup/config.py` to use another location.

| # | Notebook | Purpose | Hardware, time |
|---|---|---|---|
| 1 | `pipeline/01_pool_extraction` | Deduplicated, validated pool per class from the 34 raw CSVs | CPU, about 8 h, resumable |
| 2 | `pipeline/02_data_preparation` | Balanced sample, column classification, initial splits | CPU, about 30 min |
| 3 | `pipeline/03_feature_selection` | 25 classifier features (MI and redundancy filter); 8 generator features (feature suitability score) | CPU, about 10 min |
| – | `revision/R0`, `R0b`, `R0c` | Audit that found the timestamp artifact (Sect. 4.2). R0 and R0b need the artifacts of the first version and can be skipped | CPU, 10–20 min each |
| 4 | `revision/R1_Data_Rebuild` | Cleaned 70/15/15 splits and scaler (removes single-packet flows and timestamp values) | CPU, 45–60 min |
| 5 | `revision/R2_QGAN_5Seeds` | Hybrid QGAN, 5 independent runs | CPU, about 90 min per run |
| 6 | `revision/R3_Pipeline_5Seeds` | Adversarial sets, baselines, adversarial retraining, decision layer (S0–S4) | T4 GPU, 20–30 min per run |
| 7 | `revision/R4_Unseen_Attacks_Adaptive` | Classical GAN, VAE, 4-layer QGAN, FGSM/PGD, adaptive attacker | CPU, 2.5–3 h |
| 8 | `revision/R5_Statistics` | Paired tests with Holm correction, CIs, τ sweep, base rates, coverage/density | CPU, about 5 min |
| 9 | `revision/R6_Figures_Tables` | Figures and LaTeX tables | CPU, about 2 min |
| 10 | `revision/R7_PQC_Provenance` | Signed hash chain, verify-then-load, tampering tests, signed decision log, encrypted bundle, costs | CPU; first run builds liboqs (15–20 min, cached to Drive) |
| 11 | `revision/R8_Confusion_Matrices` | Per-model confusion matrices | CPU, 10–15 min |
| 12 | `revision/R9_Per_Model_Pipeline` | Evasion per model at each defense step | CPU, 10–15 min |

Every notebook saves its outputs to Drive and resumes after a disconnect; rerunning all cells is safe. Seeds are 42, 101, 202, 303 and 404.

## Reproducing

1. **Get the data.** Download BCCC-CSE-CIC-IDS2018 from the Behaviour-Centric Cybersecurity Center (BCCC), York University, and place the 34 CSV files in `QRD_QGAN_IDS/data/raw/`. The raw data are not redistributed here.
2. **Copy the helpers.** Upload the five files in `setup/` to `QRD_QGAN_IDS/`.
3. **Run the notebooks** in the order above. `R7` installs `liboqs-python==0.16.0.2`; `R2`–`R4` install `pennylane`.

To check the results without retraining, download `QRD-QGAN-IDS_artifacts_v1.zip` (trained generators, classifiers, adversarial sets, decision configurations, signed provenance manifest and public key) from the [Releases](../../releases) page and unpack it into `QRD_QGAN_IDS/`. Then run `01`–`03` and `R1` to rebuild the cleaned data, followed by `R5`, `R6`, `R8` and `R9`. `R7` verifies every artifact against the manifest before loading it.

## Terminology (paper ↔ code)

| Paper | Code |
|---|---|
| feature suitability score (Eq. 2) | `QRSf` |
| fidelity score φ (Eq. 4) | `QFS` |
| generator features (8) / classifier features (25) | `k_quantum` / `k_classical` |
| stages S0–S4 | undefended, + retraining, + F1 weights, + temperature, + override (τ = 0.60) |

## Data and ethics

The study uses a public, labelled research dataset that contains no personal data. The generator produces feature vectors, not packets, and cannot be used to send traffic. Signing keys are never published; only the public key needed to verify the manifest is released.

## Citation

See [`CITATION.cff`](CITATION.cff). Please also cite the dataset:
Shafi, M., Lashkari, A.H., Roudsari, A.H.: Toward Generating a Large Scale Intrusion Detection Dataset and Intruders Behavioral Profiling Using Network and Transportation Layers Traffic Flow Analyzer (NTLFlowLyzer). *Journal of Network and Systems Management* 33, 44 (2025). https://doi.org/10.1007/s10922-025-09917-0

## License

MIT, see [`LICENSE`](LICENSE).
