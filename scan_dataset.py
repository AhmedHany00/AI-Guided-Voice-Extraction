"""
Stage 1 — Fast dataset scanner.
Just indexes file paths (no per-file header check).
Corrupt files are caught at load time in the Dataset class.
"""
import os
import glob
import pandas as pd
from tqdm import tqdm
import argparse

def scan_dataset(data_root, output_csv):
    print(f"Scanning dataset at {data_root}...")
    
    speaker_dirs = sorted([d for d in os.listdir(data_root)
                           if os.path.isdir(os.path.join(data_root, d)) and d.startswith('id')])
    print(f"Found {len(speaker_dirs)} speakers.")
    
    records = []
    for speaker in tqdm(speaker_dirs, desc="Indexing speakers"):
        speaker_path = os.path.join(data_root, speaker)
        wavs = glob.glob(os.path.join(speaker_path, '**', '*.wav'), recursive=True)
        for w in wavs:
            records.append({'speaker_id': speaker, 'filepath': w})

    df = pd.DataFrame(records)
    df.to_csv(output_csv, index=False)
    
    print(f"Indexed {len(df)} files from {len(speaker_dirs)} speakers.")
    print(f"Saved to {output_csv}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data_root", type=str, required=True)
    parser.add_argument("--output_csv", type=str, default="dataset_index.csv")
    args = parser.parse_args()
    scan_dataset(args.data_root, args.output_csv)
