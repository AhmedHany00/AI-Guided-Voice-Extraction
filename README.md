# Target Speaker Extraction + Speaker Identification

VoiceFilter-style TSE with ECAPA-TDNN speaker identification on VoxCeleb2.

## Setup

```bash
pip install -r requirements.txt
```

## Pipeline

### Stage 1 — Scan Dataset
```bash
python scan_dataset.py --data_root "Data/VoxCeleb2/wav/dev"
```
Output: `dataset_index.csv`

### Stage 2 — Create Manifests
```bash
python make_manifests.py
```
Output: `train.csv`, `val.csv`, `test.csv` (speaker-disjoint splits)

### Stage 3 — Sanity Check (Optional)
```bash
python sanity_check.py
```
Saves example mix/target/ref WAVs to `sanity_output/`

### Stage 4 — Train TSE
```bash
python train_tse.py
```
Checkpoints saved to `checkpoints/`

### Stage 5a — Evaluate TSE (SI-SNR)
```bash
python evaluate_tse.py --checkpoint checkpoints/tse_best.pt
```

### Stage 5b — Build Speaker Prototypes
```bash
python build_prototypes.py --train_csv train.csv --max_per_speaker 5
```
Output: `prototypes.pt`

### Stage 5c — Speaker Identification
```bash
python identify.py --checkpoint checkpoints/tse_best.pt --prototypes prototypes.pt
```
Output: Top-1/Top-5 accuracy, `identification_results.csv`

## Configuration
All settings in `config.yaml` (sample rate, duration, model params, etc.)

## Project Structure
```
GP_TSE/
├── config.yaml
├── requirements.txt
├── scan_dataset.py        # Stage 1
├── make_manifests.py      # Stage 2
├── mix_generator.py       # Stage 3 (Dataset)
├── tse_model.py           # Stage 3 (Model)
├── train_tse.py           # Stage 4
├── evaluate_tse.py        # Stage 5a
├── build_prototypes.py    # Stage 5b
├── identify.py            # Stage 5c
├── sanity_check.py        # Debug/verify
├── src/utils/
│   ├── audio.py           # Load/resample/crop/pad
│   └── paths.py           # Config loader
```
