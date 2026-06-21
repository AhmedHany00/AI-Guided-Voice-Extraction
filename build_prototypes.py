"""
Stage 5b — Build speaker prototypes from clean training utterances.
Uses pretrained SpeechBrain ECAPA-TDNN.
"""
import torch
import pandas as pd
import os
from tqdm import tqdm
from src.utils.paths import load_config
from src.utils.audio import load_audio, crop_or_pad

def build_prototypes(train_csv, output_path, max_per_speaker=5):
    config = load_config()
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    
    # Load SpeechBrain ECAPA-TDNN
    from speechbrain.inference.speaker import EncoderClassifier
    classifier = EncoderClassifier.from_hparams(
        source="speechbrain/spkrec-ecapa-voxceleb",
        savedir="pretrained_models/spkrec-ecapa-voxceleb",
        run_opts={"device": str(device)}
    )
    
    df = pd.read_csv(train_csv)
    speakers = df['speaker_id'].unique()
    sr = config['data']['sample_rate']
    target_len = int(config['data']['duration'] * sr)
    
    prototypes = {}
    
    for spk in tqdm(speakers, desc="Building Prototypes"):
        spk_files = df[df['speaker_id'] == spk]['filepath'].tolist()
        
        # Limit utterances per speaker
        if len(spk_files) > max_per_speaker:
            spk_files = spk_files[:max_per_speaker]
        
        embeddings = []
        for fpath in spk_files:
            wav = load_audio(fpath, sr)
            if wav is None:
                continue
            wav = crop_or_pad(wav, target_len)
            # SpeechBrain expects (Batch, Time)
            wav = wav.squeeze(0).unsqueeze(0).to(device)
            with torch.no_grad():
                emb = classifier.encode_batch(wav)  # (1, 1, D)
                emb = emb.squeeze()  # (D,)
            embeddings.append(emb.cpu())
        
        if embeddings:
            mean_emb = torch.stack(embeddings).mean(dim=0)
            mean_emb = mean_emb / (mean_emb.norm() + 1e-8)
            prototypes[spk] = mean_emb
    
    # Save
    torch.save(prototypes, output_path)
    print(f"Saved {len(prototypes)} speaker prototypes to {output_path}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--train_csv", type=str, default="train.csv")
    parser.add_argument("--output", type=str, default="prototypes.pt")
    parser.add_argument("--max_per_speaker", type=int, default=5)
    args = parser.parse_args()
    build_prototypes(args.train_csv, args.output, args.max_per_speaker)
