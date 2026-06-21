"""
Stage 4 — Train VoiceFilter TSE Model.
"""
import os
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from tqdm import tqdm
from src.utils.paths import load_config
from mix_generator import VoiceFilterDataset
from tse_model import TSEModel

def train():
    config = load_config()
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")
    
    # Data
    train_ds = VoiceFilterDataset("train.csv", config, split='train')
    val_ds = VoiceFilterDataset("val.csv", config, split='val')
    
    train_loader = DataLoader(train_ds, batch_size=config['training']['batch_size'],
                              shuffle=True, num_workers=config['training']['num_workers'])
    val_loader = DataLoader(val_ds, batch_size=config['training']['batch_size'],
                            shuffle=False, num_workers=config['training']['num_workers'])
    
    # Model
    model = TSEModel(config).to(device)
    optimizer = optim.Adam(model.parameters(), lr=config['training']['learning_rate'])
    criterion = nn.MSELoss()
    
    n_fft = config['data']['n_fft']
    hop = config['data']['hop_length']
    
    epochs = config['training']['epochs']
    checkpoint_dir = config['training']['checkpoint_dir']
    os.makedirs(checkpoint_dir, exist_ok=True)
    
    best_val_loss = float('inf')
    
    for epoch in range(epochs):
        model.train()
        train_loss = 0.0
        
        pbar = tqdm(train_loader, desc=f"Epoch {epoch+1}/{epochs}")
        for batch_idx, batch in enumerate(pbar):
            mix_wav, target_wav, ref_wav, spk_ids = batch
            
            # (B, 1, T) -> (B, T)
            mix_wav = mix_wav.squeeze(1).to(device)
            target_wav = target_wav.squeeze(1).to(device)
            ref_wav = ref_wav.squeeze(1).to(device)
            
            win = torch.hann_window(n_fft).to(device)
            
            mix_stft = torch.stft(mix_wav, n_fft=n_fft, hop_length=hop, window=win, return_complex=True)
            target_stft = torch.stft(target_wav, n_fft=n_fft, hop_length=hop, window=win, return_complex=True)
            ref_stft = torch.stft(ref_wav, n_fft=n_fft, hop_length=hop, window=win, return_complex=True)
            
            mix_mag = torch.abs(mix_stft)
            target_mag = torch.abs(target_stft)
            ref_mag = torch.abs(ref_stft)
            
            est_mag, mask, d_vec = model(mix_mag, ref_mag)
            
            loss = criterion(est_mag, target_mag)
            
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            
            train_loss += loss.item()
            pbar.set_postfix({'loss': f"{train_loss / (batch_idx + 1):.4f}"})
            
        avg_train = train_loss / len(train_loader)
        
        # Validation
        val_loss = validate(model, val_loader, criterion, device, n_fft, hop)
        print(f"Epoch {epoch+1}: Train={avg_train:.4f}, Val={val_loss:.4f}")
        
        # Checkpoint
        torch.save(model.state_dict(), os.path.join(checkpoint_dir, f"tse_epoch_{epoch+1}.pt"))
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            torch.save(model.state_dict(), os.path.join(checkpoint_dir, "tse_best.pt"))
            print(f"  -> New best model saved!")

def validate(model, loader, criterion, device, n_fft, hop):
    model.eval()
    total_loss = 0.0
    win = torch.hann_window(n_fft).to(device)
    with torch.no_grad():
        for batch in loader:
            mix_wav, target_wav, ref_wav, _ = batch
            mix_wav = mix_wav.squeeze(1).to(device)
            target_wav = target_wav.squeeze(1).to(device)
            ref_wav = ref_wav.squeeze(1).to(device)
            
            mix_stft = torch.stft(mix_wav, n_fft=n_fft, hop_length=hop, window=win, return_complex=True)
            target_stft = torch.stft(target_wav, n_fft=n_fft, hop_length=hop, window=win, return_complex=True)
            ref_stft = torch.stft(ref_wav, n_fft=n_fft, hop_length=hop, window=win, return_complex=True)
            
            mix_mag = torch.abs(mix_stft)
            target_mag = torch.abs(target_stft)
            ref_mag = torch.abs(ref_stft)
            
            est_mag, _, _ = model(mix_mag, ref_mag)
            loss = criterion(est_mag, target_mag)
            total_loss += loss.item()
    return total_loss / len(loader)

if __name__ == "__main__":
    train()
