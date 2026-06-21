"""
Stage 5c — Speaker Identification on extracted audio.
Top-1, Top-5 accuracy and confusion matrix.
"""
import torch
import torch.nn.functional as F
import pandas as pd
import numpy as np
import os
from tqdm import tqdm
from src.utils.paths import load_config
from src.utils.audio import load_audio, crop_or_pad
from mix_generator import VoiceFilterDataset
from tse_model import TSEModel
from torch.utils.data import DataLoader

def identify(checkpoint_path=None, prototype_path="prototypes.pt", num_samples=500):
    config = load_config()
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    
    # 1. Load prototypes
    prototypes = torch.load(prototype_path, map_location=device)
    proto_speakers = list(prototypes.keys())
    proto_matrix = torch.stack([prototypes[s] for s in proto_speakers]).to(device)  # (N_spk, D)
    print(f"Loaded {len(proto_speakers)} prototypes.")
    
    # 2. Load TSE model
    tse = TSEModel(config).to(device)
    if checkpoint_path and os.path.exists(checkpoint_path):
        tse.load_state_dict(torch.load(checkpoint_path, map_location=device))
        print(f"Loaded TSE checkpoint: {checkpoint_path}")
    tse.eval()
    
    # 3. Load SpeechBrain ECAPA
    from speechbrain.inference.speaker import EncoderClassifier
    classifier = EncoderClassifier.from_hparams(
        source="speechbrain/spkrec-ecapa-voxceleb",
        savedir="pretrained_models/spkrec-ecapa-voxceleb",
        run_opts={"device": str(device)}
    )
    
    # 4. Test data
    test_ds = VoiceFilterDataset("test.csv", config, split='test')
    test_loader = DataLoader(test_ds, batch_size=1, shuffle=False,
                             num_workers=config['training']['num_workers'])
    
    n_fft = config['data']['n_fft']
    hop = config['data']['hop_length']
    win = torch.hann_window(n_fft).to(device)
    
    top1_correct = 0
    top5_correct = 0
    total = 0
    
    # For confusion matrix
    true_labels = []
    pred_labels = []
    
    for i, batch in enumerate(tqdm(test_loader, desc="Identifying", total=min(num_samples, len(test_ds)))):
        if i >= num_samples:
            break
            
        mix_wav, target_wav, ref_wav, spk_id = batch
        spk_id = spk_id[0]  # string
        
        # Skip if speaker not in prototypes
        if spk_id not in prototypes:
            continue
            
        mix_wav = mix_wav.to(device)
        ref_wav = ref_wav.to(device)
        
        if mix_wav.dim() == 3:
            mix_wav = mix_wav.squeeze(1)
            ref_wav = ref_wav.squeeze(1)

        with torch.no_grad():
            # TSE extraction
            mix_stft = torch.stft(mix_wav, n_fft=n_fft, hop_length=hop, window=win, return_complex=True)
            ref_stft = torch.stft(ref_wav, n_fft=n_fft, hop_length=hop, window=win, return_complex=True)
            
            mix_mag = torch.abs(mix_stft)
            mix_phase = torch.angle(mix_stft)
            ref_mag = torch.abs(ref_stft)
            
            est_mag, _, _ = tse(mix_mag, ref_mag)
            
            est_stft = torch.polar(est_mag, mix_phase)
            est_wav = torch.istft(est_stft, n_fft=n_fft, hop_length=hop, window=win,
                                  length=mix_wav.shape[-1])
            
            # Get embedding of extracted audio
            emb = classifier.encode_batch(est_wav)  # (1, 1, D)
            emb = emb.squeeze()  # (D,)
            emb = emb / (emb.norm() + 1e-8)
            
            # Cosine similarity with all prototypes
            sims = F.cosine_similarity(emb.unsqueeze(0), proto_matrix, dim=1)  # (N_spk,)
            
            # Top-1
            top1_idx = torch.argmax(sims).item()
            pred_spk = proto_speakers[top1_idx]
            
            # Top-5
            top5_indices = torch.topk(sims, min(5, len(proto_speakers))).indices.tolist()
            top5_spks = [proto_speakers[j] for j in top5_indices]
            
            if pred_spk == spk_id:
                top1_correct += 1
            if spk_id in top5_spks:
                top5_correct += 1
            
            true_labels.append(spk_id)
            pred_labels.append(pred_spk)
            total += 1
    
    if total > 0:
        print(f"\n=== Speaker Identification Results ===")
        print(f"Evaluated: {total} samples")
        print(f"Top-1 Accuracy: {top1_correct/total*100:.2f}%")
        print(f"Top-5 Accuracy: {top5_correct/total*100:.2f}%")
    else:
        print("No valid samples to evaluate.")
    
    # Save confusion data
    if true_labels:
        results = pd.DataFrame({'true': true_labels, 'pred': pred_labels})
        results.to_csv("identification_results.csv", index=False)
        print("Saved identification_results.csv")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", type=str, default=None)
    parser.add_argument("--prototypes", type=str, default="prototypes.pt")
    parser.add_argument("--num_samples", type=int, default=500)
    args = parser.parse_args()
    identify(args.checkpoint, args.prototypes, args.num_samples)
