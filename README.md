# QRD-QGAN-IDS

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25380539.svg)](https://doi.org/10.5281/zenodo.25380539)

Code and results for the paper

> **Defending Network Intrusion Detection Against Hybrid-QGAN Feature-Space Evasion, with Post-Quantum Model Provenance**
> Shaheer Bin Shafqat and Qaisar Shafi, FAST-NUCES (under review, *Journal of Information Security and Applications*)

A hybrid quantum GAN (8 qubits, 6 layers, 120 trainable parameters; simulated with PennyLane) learns benign flow features. An attacker writes these generated values into the 8 features it controls of a flow, so that a five-class IDS on BCCC-CSE-CIC-IDS2018 classifies the flow as benign.

**Proposed defense:**
1. **Adversarially retrained random forest.** A random forest retrained with QGAN samples built on training flows.
2. **Post-quantum provenance layer.** It uses ML-DSA-44 and ML-KEM-512 (liboqs) and provides:
   - a signed hash chain over the data, models and decision configuration;
   - verify-then-load with a pinned key and minimum version;
   - a signed Merkle decision log;
   - an encrypted deployment bundle.

**Baselines:** a DNN–CNN–LSTM ensemble (our own neural baseline; the base paper, Pathak et al., evaluates its attack against a random forest), the ensemble with a k-NN distance-to-benign layer, a plain random forest, anomaly detectors (isolation forest, Mahalanobis, autoencoder) and a consistency-rule check.

## Main results

The grouped splits hold out whole benign capture days and attack time blocks (3 splits, features re-selected inside each split). The table shows evasion (%) at a 1% false-positive budget set on benign validation flows. Each value is the mean over 3 splits × 2 attack sets (from [`results/v4/d4_S_1pct.csv`](results/v4/d4_S_1pct.csv)).

| Detector | Test FPR | Real-attack TPR | QGAN | Gaussian mixture | Mimicry, attacker's own benign traffic |
|---|---|---|---|---|---|
| DNN–CNN–LSTM ensemble | 1.19 | 98.2 | 97.9 | 99.0 | 85.0 |
| Ensemble + k-NN | 1.15 | 99.9 | 11.9 | 24.6 | 45.0 |
| Random forest | 0.77 | 100.0 | 51.7 | 60.0 | 0.1 |
| **Retrained random forest (proposed)** | 1.17 | 100.0 | **0.0** | **1.7** | **0.0** |

**Robustness of the proposed defense**
- **QGAN training seeds.** Evasion is 0.0% for all three QGAN training seeds on every split. It is also 0.0% when the forest is retrained on the data of a different seed (`d4`).
- **Other ways of building the attack.** 0% for: no fidelity filter, QGAN values written into real attack flows, the tuned classical GAN, the Gaussian copula, 12 controlled features (`d3`, Part A).
- **Weakest constructions.** The nearest-neighbour donor gives 0.4% and eight other controlled features give 8.1% (`d3`, Part A).
- **Black-box attacks, 300 queries.** Score-based and label-only search, and best-of-K mimicry, all give 0% (`d2`).
- **Exact white-box attack (MILP of Kantchelian et al., 2016)** on the 8 controlled features, 1,200 real attack flows (100 per class and split): 3 flows evade (one DDoS flow in split 1, one Botnet flow in split 2, one DoS flow in split 3) and the other 1,197 are proven robust. The 1,200 start flows hold 327 distinct vectors (three decimals); 3 of them evade (0.9%). With values consistent with the rules: 1 flow evades, 1,199 are proven robust. With 120 s per flow, 14.8% (rules: 7.7%) were undecided; solving them again with 600 s and then 1,800 s decided every flow (`e1`, Part G; `e2`).
- **Attacker-shapeable features only** (the 10–11 forward-direction and duration features an attacker can change on a real network, after Apruzzese et al. 2020): black-box evasion 0%; white-box 5.5% (66% of the DDoS flows of one split, none elsewhere) (`e1`, Parts F and G).
- **Gradient attack (PGD).** PGD transferred from the ensemble gives 0% (`d3`, Part B).
- **Unseen attack tools.** Detection rates: GoldenEye 100%, XSS 99.1%, Slowloris 69.2%, web brute force 49.5%.
- **Unseen benign days.** False-positive rate 1.5%.

**What retraining adds to the plain forest** (`d3`, `e1` Part E)
- On attacks built from real attack flows, the plain forest already gives 0.0% (attack donors), 0.1% (mimicry) and 0.0% (PGD); the exact white-box attack on 8 features evades it for 1 of 1,200 flows.
- Retraining adds the detection of QGAN and mixture samples built on benign flows (QGAN 51.7% → 0.0%) and of two unseen web tools (XSS 10.9% → 99.1%, web brute force 0.5% → 49.5%).
- It costs: false-positive rate on near-duplicate-free benign flows 2.7% → 5.7%; mimicry evasion at lower budgets (0.1%: 0.2% → 15.4%; 0.01%: 16.1% → 55.6%); alert precision at 1000:1 and 0.1% (50.2% → 31.3%).
- **Which forest to deploy:** the retrained forest at the 1% budget. At 0.1% and below, alert when either forest alerts, with the budget split between them: mimicry evasion 0.1% at 0.1% (XSS detection then falls to 5.5%).

**Throughput, same CPU** (Colab, 2 vCPU; `e1` Part H; flows per second): retrained forest 96,000 (1 thread) / 117,000 (2 threads) in batches of 100,000; ensemble 3,900 / 4,200; exact k-NN 540 / 610 in batches of 10,000. One flow at a time, 1 thread: forest 140, ensemble 535, k-NN 36.

**Provenance layer**
- **The chain:** 41 blocks, 276 MiB, version 4 ([`results/v4/provenance/`](results/v4/provenance/)).
- **Tampering:** all 8 scenarios are blocked before loading (`d4`, Part P). Unblocked, they would have done serious damage:
  - a rollback to the plain forest gives 78.6% QGAN evasion;
  - a backdoored forest gives 92.5% Botnet mimicry evasion, with FPR and TPR unchanged;
  - a halved scaler gives 99.8% FPR.
- **Overhead:** verify-then-load takes 143 ms, against 106 ms for a plain load.

**Limitations**
- **Benign traffic close to training flows.** On benign test flows with no near-duplicate in training, the false-positive rate is 5.7% at the 1% budget.
- **More controlled features.** An attacker who controls more of the forest's most important features evades more often, and the retrained forest more often than the plain one (mean over classes and splits; `d3` Part B, `e1` Parts F and G):

  | Features controlled | Best-of-K mimicry, retrained forest (%) | White-box, retrained forest (%) | White-box, plain forest (%) |
  |---|---|---|---|
  | 12 | 30.9 | 60.7 | 3.2 |
  | 16 | 87.1 | 88.8 | 44.7 |
  | 20 | 100 | — | — |

  The attacker needs no access to the model to choose these features: a surrogate forest trained on the attacker's own data selects almost the same ones (white-box 60.1% and 88.8%). Retraining moved the forest's reliance onto the 8 controlled features (permutation-importance ranks 1–10 in every split, against 3–25 for the plain forest).

- **Lower budgets.** At a 0.1% budget, mimicry evasion rises to 15.4%; at 0.01%, to 55.6% (`d3`, Part C).
- **Spliced flows.** The retrained forest also flags 95.7% of spliced benign–benign flows, so part of what it detects is splicing itself (`d2`).
- **Provenance scope.** The provenance layer detects changes made after signing. It does not detect data poisoned before signing (`d3`, Part D), or a rollback when the verifier pins no minimum version.

The random split (5 runs, stratified) is kept as a reference: [`results/v2/`](results/v2/) and [`results/v3/`](results/v3/).

## Data issues found in BCCC-CSE-CIC-IDS2018

1. **Timestamp artifact.** For flows without an inter-arrival time, the flow analyser stored the packet's Unix timestamp (≈1.52×10⁹ s) in `packet_IAT_max` and `fwd_packets_IAT_max`. Decoded, these values are the capture days, so they reveal the class. Models trained on the uncleaned data plateau at 91% accuracy. See `notebooks/audit/R0c_Timestamp_Artifact_Check` and `v2/R11_FeatureAudit_SinglePacket`.
2. **Refused connections labelled as attacks.** All flows labelled FTP brute force and DoS SlowHTTPTest are refused connection attempts (at most two packets, no payload) that never carried an attack. 66% of no-content flows share their exact feature vector with a flow of another class. See `notebooks/v2/P2b_Conflict_Diagnosis` and `P2_Session_Splits`.

The rebuilt data removes no-content flows and sets inter-arrival values above 10⁶ s to 0; after cleaning, no feature vector carries two labels.

## Repository layout

```
setup/               helper modules (config, checkpoints, plotting): copy to the Drive project root
notebooks/pipeline/  01–03: raw data → pools → feature selection (defines the 25 classifier + 8 generator features)
notebooks/audit/     R0, R0b, R0c: audit of the first data version (found the timestamp artifact)
notebooks/v2/        P1–P2b: rebuilt, session-balanced data; R2–R12: random-split experiments; R7: signing keys and liboqs build
notebooks/v3/        A1–A3, B1–B5: random-split analyses; C1–C2: grouped splits; Z: split IDs and hash manifest
notebooks/v4/        D1–D4b: the proposed defense on the grouped splits, attacks against it, provenance layer;
                     E1: exact white-box attack, feature importance, distinct flows, throughput;
                     E2: the flows E1 left undecided, solved again with 600 s and 1,800 s per flow,
                     and the white-box results per distinct vector
results/v2/          result files of R4, R5, R8–R12
results/v3/          result files of A1–C2; release/: split flow IDs, per-split feature lists, hash manifest
results/v4/          result files of D1–D4b; provenance/: signed manifest (v4) and decision configurations;
                     e1/, e2/: result files of E1 and E2
```

Notebook outputs are cleared. Every number above comes from the JSON/CSV files in `results/`.

## Where each result comes from

| Topic | Notebook(s) | Result file(s) |
|---|---|---|
| Data audit (timestamp artifact, refused connections, duplicates) | `audit/R0c`, `v2/P2b`, `v2/R11`, `v3/A2` | `results/v2/r11_*`, `results/v3/a2_results.json` |
| Rebuilt data, random split with held-out sessions | `v2/P1`, `v2/P2` | `results/v3/release/split_ids_random.csv.gz` |
| Grouped splits, per-split features, QGAN per split | `v3/C1` | `results/v3/release/split_ids_grouped.csv.gz`, `grouped_split_<k>_features.json` |
| QGAN training and quality | `v2/R2`, `v3/C1`, `v4/D4a` | `results/v4/d4_results.json` (KS per split and seed) |
| Baselines and the ensemble + k-NN defense on the grouped splits | `v3/C2` | `results/v3/c2_results.json` |
| Consistency rules, rule-check baseline, mimicry with the attacker's own traffic | `v4/D1` | `results/v4/d1_results.json` |
| Benign–benign splices, black-box attacks, retrained forest | `v4/D2` | `results/v4/d2_results.json` |
| Proposed defense: all constructions and generators, anomaly detectors, more controlled features, PGD transfer, 0.1% / 0.01% budgets, throughput, poisoning | `v4/D3` | `results/v4/d3_*.csv`, `d3_results.json` |
| Three QGAN seeds per split, cross-seed retraining, ensemble seeds | `v4/D4a`, `v4/D4b` (Part S) | `results/v4/d4_S_*.csv` |
| Exact white-box attack (8, 12, 16 features; shapeable features; surrogate-chosen features), per class and split | `v4/E1` (Part G) | `results/v4/e1/e1_A3_white_box_milp.csv` |
| Exact white-box attack on the 8 controlled features with longer time limits (rows 1–2 of the white-box table) | `v4/E2` | `results/v4/e2/e2_white_box_per_class.csv`, `e2_undecided_flows.csv`, `e2_results.json` |
| Every row of the white-box table per flow and per distinct vector | `v4/E2` (Cell 9) | `results/v4/e2/e2_distinct_vectors.csv` |
| Permutation importance, attacker-shapeable features, surrogate-forest attack | `v4/E1` (Part F) | `results/v4/e1/e1_A4_importance.csv`, `e1_results.json` |
| Distinct flows per attack set, per-split Table 10 values, held-out tools, matched realised FPR, mimicry pools, plain OR retrained forest | `v4/E1` (Part E) | `results/v4/e1/e1_A7_*`, `e1_C1_*`, `e1_C2_*`, `e1_C3_*`, `e1_A2_*` |
| Throughput on one CPU | `v4/E1` (Part H) | `results/v4/e1/e1_results.json` |
| Provenance layer, tampering, chain attacks, decision log, encrypted bundle, overheads | `v4/D4b` (Part P) | `results/v4/d4_P_tamper.csv`, `results/v4/provenance/` |
| Generators compared (classical GAN, GMM, copula, TVAE, CTGAN) | `v2/R4`, `v2/R10`, `v3/B2` | `results/v2/r4_results.json`, `r10_results.json`, `results/v3/b2_results.json` |
| Random split: retraining stages S0–S4, labelling, per-model results | `v2/R3`, `R5`, `R8`, `R9`, `R12`, `v3/A1` | `results/v2/`, `results/v3/a1/` |
| Random split: tabular models, leave-one-tool-out, constructions, k-NN layer | `v3/B1`–`B5`, `A3` | `results/v3/*_results.json` |

## Running order

All notebooks run on Google Colab with Google Drive mounted.
- **Project root:** `/content/drive/MyDrive/QRD_QGAN_IDS/`. To use another location, change `DRIVE_PATH` in `setup/config.py`.
- **Restart-safe:** every notebook saves to Drive and resumes after a disconnect, so you can always rerun all cells.
- **Free Colab plan:** run one notebook per session.

1. **Data.**
   - Download BCCC-CSE-CIC-IDS2018 from the Behaviour-Centric Cybersecurity Center (York University) and put the 34 CSV files in `QRD_QGAN_IDS/data/raw/`.
   - Copy the files in `setup/` to `QRD_QGAN_IDS/`.
   - Run `pipeline/01–03` (feature lists), then `v2/P1` and `v2/P2` (rebuilt data and splits). `audit/R0`, `R0b` and `R0c` need the first data version; they are included as the record of the audit.
2. **Random split.** Run `v2/R2` (QGAN, 5 seeds), then `R3`, then `R4`, `R5`, `R8`–`R12`, then `v3/A1`–`B5`.
   - Order within `v3`: B1b before B3; B3 before B2 and B4; B4 before B4b and B5.
3. **Grouped splits.** `v3/C1` → `v3/C2` → `v4/D1`, `v4/D2` → `v4/D3` → `v4/D4a` → `v4/D4b` → `v4/E1` → `v4/E2`.
   - `D4b` needs Cell 1 of `v2/R7`, which builds liboqs once and creates the signing and node key pairs in `revision2/r7/keys/`.

| Notebook | Hardware | Time |
|---|---|---|
| `v3/C1` | CPU | ~5 h, 2 sessions |
| `v3/C2` | T4 GPU | ~1 h |
| `v4/D1` | T4 GPU | 20–40 min |
| `v4/D2` | T4 GPU | 60–90 min |
| `v4/D3` | T4 GPU | 2.5–3.5 h |
| `v4/D4a` | CPU | ~1 h per QGAN, 6 QGANs |
| `v4/D4b` | T4 GPU | ~1–1.5 h |
| `v4/E1` | CPU | Parts E, F, H: ~4–5 h; Part G: ~20–25 h, several sessions |
| `v4/E2` | CPU | ~15 h, 2–3 sessions |

Outputs go to `QRD_QGAN_IDS/revision2/` (`v2` notebooks), `revision2/v3/` (`v3` notebooks) and `revision2/v4/` (`v4` notebooks).

Packages: `pennylane` (QGAN notebooks) and `liboqs-python==0.16.0.2` (`R7`, `D4b`), installed by the notebooks; everything else is on Colab (see `requirements.txt`). Seeds: 42, 101, 202 (grouped splits); 42, 101, 202, 303, 404 (random split).

## Availability

- **In this repository:**
  - all code;
  - the flow IDs of every split, which rebuild the exact data from the public dataset;
  - the features selected in each grouped split;
  - all result files;
  - the SHA3-256 manifest of the random-split and v3 artifacts;
  - the ML-DSA-44 signed manifest (v4) of the proposed defense's artifacts, with the signer key fingerprint `60cf6a7d…` in its head.
- **Not in this repository:**
  - the raw dataset (download it from BCCC);
  - trained generators, adversarial sets and trained models. The notebooks recreate them, and the manifests list their hashes. Retrained models reproduce the results within run-to-run variation, not bit for bit (GPU non-determinism).
  - private keys. They are never published.

## Terminology (paper ↔ code)

| Paper | Code |
|---|---|
| split 1, 2, 3 (grouped) | `fold0`, `fold1`, `fold2` |
| controlled features (8) | `k_quantum` |
| classifier features (25) | `k_classical` |
| feature suitability score | `QRSf` |
| fidelity score | `QFS` (filter threshold 0.70) |
| retrained random forest | `rfR` (100 trees, `max_features='sqrt'`, `max_samples=0.2`) |
| decision configuration | `decision_config_fold<k>.json` (alert when −log P(attack) is below the threshold) |
| retraining stages S0–S4 (random split, ensemble) | undefended, + retraining, + F1 weights, + temperature, + override |

## Licence and archive

The code is released under the MIT licence ([`LICENSE`](LICENSE)). Each release of this repository is archived on Zenodo: all versions, [10.5281/zenodo.25380539](https://doi.org/10.5281/zenodo.25380539); version 2.2, [10.5281/zenodo.25865146](https://doi.org/10.5281/zenodo.25865146); version 2.1, [10.5281/zenodo.25626845](https://doi.org/10.5281/zenodo.25626845); version 2.0, [10.5281/zenodo.25380540](https://doi.org/10.5281/zenodo.25380540).

## Ethics

The study uses a public, labelled research dataset without personal data. The generator produces feature vectors, not packets, and cannot send traffic.

## Citation

See [`CITATION.cff`](CITATION.cff). Please also cite the dataset:
Shafi, M., Lashkari, A.H., Roudsari, A.H.: Toward Generating a Large Scale Intrusion Detection Dataset and Intruders Behavioral Profiling Using Network and Transportation Layers Traffic Flow Analyzer (NTLFlowLyzer). *Journal of Network and Systems Management* 33, 44 (2025). https://doi.org/10.1007/s10922-025-09917-0
