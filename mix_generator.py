import torch
from torch.utils.data import Dataset
import pandas as pd
import os
import random
import numpy as np
from src.utils.audio import load_audio, crop_or_pad
from src.utils.paths import load_config

class VoiceFilterDataset(Dataset):
    def __init__(self, manifest_csv, config, split='train'):
        self.config = config
        self.df = pd.read_csv(manifest_csv)
        self.split = split
        self.sample_rate = config['data']['sample_rate']
        self.duration = config['data']['duration']
        self.target_len = int(self.duration * self.sample_rate)
        
        # Group by speaker
        self.speakers = self.df['speaker_id'].unique()
        self.speaker_to_files = self.df.groupby('speaker_id')['filepath'].apply(list).to_dict()
        
    def __len__(self):
        return len(self.df)
    
    def __getitem__(self, idx):
        # 1. Target
        row = self.df.iloc[idx]
        target_path = row['filepath']
        target_spk = row['speaker_id']
        
        # 2. Reference (Same speaker, different file if possible)
        spk_files = self.speaker_to_files[target_spk]
        if len(spk_files) > 1:
            ref_path = random.choice(spk_files)
            # Try to find a different file, but don't loop forever
            for _ in range(5):
                if ref_path != target_path: break
                ref_path = random.choice(spk_files)
        else:
            ref_path = target_path
            
        # 3. Interferer (Different speaker)
        while True:
            int_spk = random.choice(self.speakers)
            if int_spk != target_spk: break
            
        int_files = self.speaker_to_files[int_spk]
        int_path = random.choice(int_files)
        
        # Load
        target_wav = load_audio(target_path, self.sample_rate)
        ref_wav = load_audio(ref_path, self.sample_rate)
        int_wav = load_audio(int_path, self.sample_rate)
        
        # Valid check (return zeros if failed)
        if target_wav is None: target_wav = torch.zeros(1, self.target_len)
        if ref_wav is None: ref_wav = torch.zeros(1, self.target_len)
        if int_wav is None: int_wav = torch.zeros(1, self.target_len)
        
        # Crop/Pad
        target_wav = crop_or_pad(target_wav, self.target_len)
        ref_wav = crop_or_pad(ref_wav, self.target_len)
        int_wav = crop_or_pad(int_wav, self.target_len)
        
        # Mixing
        # Random SNR between 0 and 5 dB
        snr_db = random.uniform(0, 5) if self.split == 'train' else 2.5
        
        # Calculate scaling factor
        # SNR = 10 * log10(P_signal / P_noise)
        # P_signal / P_noise = 10^(SNR/10)
        # P_noise = P_signal / 10^(SNR/10)
        # scale_noise = sqrt(P_noise / P_int_original)
        
        target_power = torch.mean(target_wav ** 2)
        int_power = torch.mean(int_wav ** 2)
        
        if int_power > 1e-8 and target_power > 1e-8:
            target_snr_linear = 10 ** (snr_db / 10)
            required_noise_power = target_power / target_snr_linear
            scale = torch.sqrt(required_noise_power / int_power)
            int_wav = int_wav * scale
        
        mix_wav = target_wav + int_wav
        
        # Peak Normalization to avoid clipping
        max_val = torch.max(torch.abs(mix_wav))
        if max_val > 1.0:
            mix_wav = mix_wav / max_val
            target_wav = target_wav / max_val
            # Reference is independent, usually normalized on its own
            
        return mix_wav, target_wav, ref_wav, target_spk

