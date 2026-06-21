import torch
import torchaudio
import torch.nn.functional as F

def load_audio(filepath, target_sr=16000):
    """
    Loads audio, resamples to target_sr, and ensures mono.
    Returns: Tensor (1, T)
    """
    try:
        # Load with torchaudio, specifying soundfile backend if possible, or just let it try
        # On Windows, soundfile is often more reliable for wav
        waveform, sr = torchaudio.load(filepath, backend="soundfile")
    except Exception as e:
        # Fallback to soundfile directly if torchaudio fails
        try:
            import soundfile as sf
            data, sr = sf.read(filepath)
            # data: (Time, Channels) -> (Channels, Time)
            waveform = torch.from_numpy(data).float()
            if waveform.dim() == 1:
                waveform = waveform.unsqueeze(0)
            else:
                waveform = waveform.t()
        except Exception as e2:
            print(f"Error loading {filepath}: {e}; {e2}")
            return None

    # Resample if needed
    if sr != target_sr:
        resampler = torchaudio.transforms.Resample(sr, target_sr)
        waveform = resampler(waveform)

    # Convert to mono if stereo (average channels)
    if waveform.shape[0] > 1:
        waveform = torch.mean(waveform, dim=0, keepdim=True)
        
    return waveform

def crop_or_pad(waveform, target_len_samples):
    """
    Crops waveform to target_len_samples or pads with zeros if shorter.
    waveform: (1, T)
    Returns: (1, target_len_samples)
    """
    if waveform is None:
        return torch.zeros(1, target_len_samples)
        
    length = waveform.shape[1]
    
    if length >= target_len_samples:
        # Crop random segment
        start = torch.randint(0, length - target_len_samples + 1, (1,)).item()
        return waveform[:, start:start+target_len_samples]
    else:
        # Pad with zeros at the end
        padding = target_len_samples - length
        return F.pad(waveform, (0, padding))

def spec_to_wav(mag, phase, hop_length=160):
    """
    Reconstruct wav from mag and phase
    mag: (Freq, Time)
    phase: (Freq, Time)
    """
    complex_spec = torch.polar(mag, phase)
    wav = torch.istft(complex_spec, n_fft=512, hop_length=hop_length, length=None)
    return wav
