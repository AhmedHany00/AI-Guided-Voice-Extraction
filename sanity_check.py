import os
import torch
import torchaudio
from src.utils.paths import load_config
from mix_generator import VoiceFilterDataset
import soundfile as sf
import numpy as np

def main():
    config = load_config()
    os.makedirs("sanity_output", exist_ok=True)
    
    # Check if manifests exist
    if not os.path.exists("train.csv"):
        print("train.csv not found. Please run make_manifests.py first.")
        return

    print("Initializing Dataset...")
    ds = VoiceFilterDataset("train.csv", config, split='train')
    print(f"Dataset Size: {len(ds)}")
    
    # Get one sample
    mix, target, ref, spk = ds[0]
    print(f"Sample 0 -> Mix: {mix.shape}, Target: {target.shape}, Ref: {ref.shape}, Spk: {spk}")
    
    # Save Audio
    sf.write("sanity_output/mix.wav", mix.squeeze().numpy(), config['data']['sample_rate'])
    sf.write("sanity_output/target.wav", target.squeeze().numpy(), config['data']['sample_rate'])
    sf.write("sanity_output/ref.wav", ref.squeeze().numpy(), config['data']['sample_rate'])
    
    print("Saved mix.wav, target.wav, ref.wav to sanity_output/")

if __name__ == "__main__":
    main()
