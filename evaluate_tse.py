"""
Stage 5a — Evaluate TSE with SI-SNR improvement metric.
"""
import torch
import torchaudio
from torch.utils.data import DataLoader
from tqdm import tqdm
from src.utils.paths import load_config
from mix_generator import VoiceFilterDataset
from tse_model import TSEModel
import os

def si_snr(estimated, target):
    """
    Scale-Invariant Signal-to-Noise Ratio.
    estimated, target: (T,)
    """
    target = target - torch.mean(target)
    estimated = estimated - torch.mean(estimated)
    
    dot = torch.sum(target * estimated)
    s_target_energy = torch.sum(target ** 2) + 1e-8
    proj = dot * target / s_target_energy
    
    noise = estimated - proj
    
    si_snr_val = 10 * torch.log10(torch.sum(proj ** 2) / (torch.sum(noise ** 2) + 1e-8) + 1e-8)
    return si_snr_val

def evaluate(checkpoint_path=None):
    config = load_config()
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    
    # Load model
    model = TSEModel(config).to(device)
    if checkpoint_path and os.path.exists(checkpoint_path):
        model.load_state_dict(torch.load(checkpoint_path, map_location=device))
        print(f"Loaded checkpoint: {checkpoint_path}")
    else:
        print("WARNING: No checkpoint loaded, using random weights.")
    model.eval()
    
    # Data
    test_ds = VoiceFilterDataset("test.csv", config, split='test')
    test_loader = DataLoader(test_ds, batch_size=1, shuffle=False,
                             num_workers=config['training']['num_workers'])
    
    n_fft = config['data']['n_fft']
    hop = config['data']['hop_length']
    win = torch.hann_window(n_fft).to(device)
    
    si_snr_improvements = []
    
    for batch in tqdm(test_loader, desc="Evaluating"):
        mix_wav, target_wav, ref_wav, _ = batch
        mix_wav = mix_wav.to(device)
        target_wav = target_wav.to(device)
        ref_wav = ref_wav.to(device)
        
        # Remove channel dim: (B, 1, T) -> (B, T)
        if mix_wav.dim() == 3:
            mix_wav = mix_wav.squeeze(1)
            target_wav = target_wav.squeeze(1)
            ref_wav = ref_wav.squeeze(1)
        
        with torch.no_grad():
            mix_stft = torch.stft(mix_wav, n_fft=n_fft, hop_length=hop, window=win, return_complex=True)
            ref_stft = torch.stft(ref_wav, n_fft=n_fft, hop_length=hop, window=win, return_complex=True)
            
            mix_mag = torch.abs(mix_stft)
            mix_phase = torch.angle(mix_stft)
            ref_mag = torch.abs(ref_stft)
            
            est_mag, _, _ = model(mix_mag, ref_mag)
            
            # Reconstruct waveform
            est_stft = torch.polar(est_mag, mix_phase)
            est_wav = torch.istft(est_stft, n_fft=n_fft, hop_length=hop, window=win,
                                  length=mix_wav.shape[-1])
        
        # SI-SNR
        for i in range(mix_wav.shape[0]):
            baseline = si_snr(mix_wav[i].cpu(), target_wav[i].cpu())
            enhanced = si_snr(est_wav[i].cpu(), target_wav[i].cpu())
            improvement = enhanced - baseline
            si_snr_improvements.append(improvement.item())
    
    avg_improvement = sum(si_snr_improvements) / len(si_snr_improvements)
    print(f"\nSI-SNR Improvement: {avg_improvement:.2f} dB")
    print(f"Evaluated on {len(si_snr_improvements)} samples.")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", type=str, default=None)
    args = parser.parse_args()
    evaluate(args.checkpoint)
