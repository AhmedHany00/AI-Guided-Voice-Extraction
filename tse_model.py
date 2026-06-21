"""
VoiceFilter-style TSE Model.
- ReferenceEncoder: lightweight CNN+LSTM -> d-vector from reference spectrogram
- MaskPredictor: Bi-LSTM -> soft mask from (mix_spec + d-vector)
- TSEModel: combines both + applies mask
"""
import torch
import torch.nn as nn

class ReferenceEncoder(nn.Module):
    """
    Lightweight encoder: reference spectrogram -> speaker embedding.
    Input: (B, Freq, Time)   Output: (B, EmbedDim)
    """
    def __init__(self, input_dim=257, embed_dim=128):
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv2d(1, 32, 3, 1, 1), nn.BatchNorm2d(32), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(32, 64, 3, 1, 1), nn.BatchNorm2d(64), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(64, 128, 3, 1, 1), nn.BatchNorm2d(128), nn.ReLU(), nn.MaxPool2d(2),
        )
        self.lstm = nn.LSTM(128 * (input_dim // 8), embed_dim, batch_first=True)
        self.fc = nn.Linear(embed_dim, embed_dim)

    def forward(self, x):
        # x: (B, F, T) -> (B, 1, F, T)
        x = x.unsqueeze(1)
        x = self.conv(x)
        # (B, C, Fr, Tr) -> (B, Tr, C*Fr)
        b, c, fr, tr = x.shape
        x = x.permute(0, 3, 1, 2).reshape(b, tr, c * fr)
        _, (h, _) = self.lstm(x)
        x = self.fc(h.squeeze(0))
        return torch.nn.functional.normalize(x, p=2, dim=1)


class MaskPredictor(nn.Module):
    """Predicts T-F mask from mixed spec + speaker embedding."""
    def __init__(self, input_dim=257, embed_dim=128, hidden_dim=256, num_layers=2):
        super().__init__()
        self.lstm = nn.LSTM(input_dim + embed_dim, hidden_dim,
                            num_layers=num_layers, batch_first=True, bidirectional=True)
        self.fc = nn.Linear(hidden_dim * 2, input_dim)

    def forward(self, mix_spec, ref_embed):
        # mix_spec: (B, F, T), ref_embed: (B, E)
        b, f, t = mix_spec.shape
        x = mix_spec.permute(0, 2, 1)                          # (B, T, F)
        ref_exp = ref_embed.unsqueeze(1).expand(b, t, -1)       # (B, T, E)
        x = torch.cat([x, ref_exp], dim=2)                      # (B, T, F+E)
        x, _ = self.lstm(x)
        mask = torch.sigmoid(self.fc(x))                         # (B, T, F)
        return mask.permute(0, 2, 1)                             # (B, F, T)


class TSEModel(nn.Module):
    def __init__(self, config):
        super().__init__()
        n_fft = config['data']['n_fft']
        freq_bins = n_fft // 2 + 1
        embed_dim = config['model']['embed_dim']
        lstm_hidden = config['model']['lstm_hidden']
        self.ref_encoder = ReferenceEncoder(input_dim=freq_bins, embed_dim=embed_dim)
        self.mask_predictor = MaskPredictor(input_dim=freq_bins, embed_dim=embed_dim, hidden_dim=lstm_hidden)

    def forward(self, mix_mag, ref_mag):
        """mix_mag, ref_mag: (B, F, T) -> est_mag: (B, F, T)"""
        d_vector = self.ref_encoder(ref_mag)
        mask = self.mask_predictor(mix_mag, d_vector)
        return mix_mag * mask, mask, d_vector
