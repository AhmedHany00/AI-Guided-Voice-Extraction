# HOW TO TEST — Step by Step Guide
# ===================================
# Open VS Code Terminal (Ctrl+`) and run these commands IN ORDER.
# Your folder should be: D:\University\3rd Year\GP\GP_TSE

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# STEP 1: Install dependencies (only first time)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# pip install -r requirements.txt

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# STEP 2: Scan the dataset (indexes all audio files)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# python scan_dataset.py --data_root "Data\VoxCeleb2\wav\dev"
#
# WHAT YOU SEE: "Indexed 100272 files from 541 speakers"
# FILE CREATED: dataset_index.csv

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# STEP 3: Create train/val/test splits
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# python make_manifests.py
#
# WHAT YOU SEE: "Train files: 7398, Val files: 394, Test files: 996"
# FILES CREATED: train.csv, val.csv, test.csv

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# STEP 4: Sanity check (LISTEN to the audio!)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# python sanity_check.py
#
# WHAT YOU SEE: "Saved mix.wav, target.wav, ref.wav to sanity_output/"
# GO TO: sanity_output/ folder, double-click the .wav files to LISTEN
#   - mix.wav     = two people talking at the same time
#   - target.wav  = only the target speaker (what we want to extract)
#   - ref.wav     = reference clip of the target speaker

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# STEP 5: Train the TSE model (takes ~60 min on CPU)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# python train_tse.py
#
# WHAT YOU SEE: Progress bar with loss going DOWN:
#   Epoch 1/3:  50%|█████     | 900/1850 [10:30<11:06, loss=0.XXXX]
#   Epoch 2/3: ...
#   Epoch 3/3: ...
# FILES CREATED: checkpoints/tse_epoch_1.pt, tse_epoch_2.pt, tse_best.pt

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# STEP 6: Evaluate extraction quality
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# python evaluate_tse.py --checkpoint checkpoints/tse_best.pt
#
# WHAT YOU SEE: "SI-SNR Improvement: X.XX dB"
# (positive number = model is working and improving the audio)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# STEP 7: Build speaker fingerprints (downloads ECAPA model ~200MB first time)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# python build_prototypes.py
#
# WHAT YOU SEE: Progress bar "Building Prototypes: 40/40 speakers"
# FILE CREATED: prototypes.pt

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# STEP 8: Test speaker identification (the final result!)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# python identify.py --checkpoint checkpoints/tse_best.pt --prototypes prototypes.pt --num_samples 200
#
# WHAT YOU SEE:
#   "Top-1 Accuracy: XX.XX%"
#   "Top-5 Accuracy: XX.XX%"
# FILE CREATED: identification_results.csv
