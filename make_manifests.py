"""
Stage 2 — Create speaker-disjoint train/val/test manifests.
Supports max_speakers limit from config for fast training.
"""
import pandas as pd
import argparse
import os
import numpy as np
from src.utils.paths import load_config

def make_manifests(index_csv, output_dir, seed=42, max_speakers=None):
    config = load_config()
    df = pd.read_csv(index_csv)
    
    speakers = df['speaker_id'].unique().tolist()
    print(f"Total Speakers in dataset: {len(speakers)}")
    
    np.random.seed(seed)
    np.random.shuffle(speakers)
    
    # Optional: limit speakers
    if max_speakers is None:
        max_speakers = config.get('training', {}).get('max_speakers', None)
    if max_speakers and max_speakers < len(speakers):
        speakers = speakers[:max_speakers]
        print(f"Limited to {max_speakers} speakers for fast training.")
    
    # 80/10/10 split
    n_train = int(len(speakers) * 0.8)
    n_val = int(len(speakers) * 0.1)
    
    train_speakers = set(speakers[:n_train])
    val_speakers = set(speakers[n_train:n_train+n_val])
    test_speakers = set(speakers[n_train+n_val:])
    
    print(f"Split: Train={len(train_speakers)}, Val={len(val_speakers)}, Test={len(test_speakers)}")
    
    train_df = df[df['speaker_id'].isin(train_speakers)]
    val_df = df[df['speaker_id'].isin(val_speakers)]
    test_df = df[df['speaker_id'].isin(test_speakers)]
    
    os.makedirs(output_dir, exist_ok=True)
    
    train_df.to_csv(os.path.join(output_dir, 'train.csv'), index=False)
    val_df.to_csv(os.path.join(output_dir, 'val.csv'), index=False)
    test_df.to_csv(os.path.join(output_dir, 'test.csv'), index=False)

    print(f"Train files: {len(train_df)}, Val files: {len(val_df)}, Test files: {len(test_df)}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--index_csv", type=str, default="dataset_index.csv")
    parser.add_argument("--output_dir", type=str, default=".")
    args = parser.parse_args()
    make_manifests(args.index_csv, args.output_dir)
