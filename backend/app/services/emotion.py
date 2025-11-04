import os
import numpy as np

import torch
import torch.nn as nn

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MODEL_PTH = os.path.join(BASE_DIR, "models", "emotional_etection_models", "emotional_CNN_LSTM_Attn_best.pth")

class CNN_LSTM_Attention(nn.Module):
    def __init__(self, in_channels: int, num_classes: int):
        super().__init__()
        self.cnn_small = nn.Sequential(
            nn.Conv1d(in_channels, 64, kernel_size=3, padding=1),
            nn.BatchNorm1d(64),
            nn.ReLU(),
            nn.Conv1d(64, 128, kernel_size=3, padding=1),
            nn.BatchNorm1d(128),
            nn.ReLU(),
        )
        self.cnn_large = nn.Sequential(
            nn.Conv1d(in_channels, 64, kernel_size=5, padding=2),
            nn.BatchNorm1d(64),
            nn.ReLU(),
            nn.Conv1d(64, 128, kernel_size=5, padding=2),
            nn.BatchNorm1d(128),
            nn.ReLU(),
        )
        self.lstm = nn.LSTM(input_size=256, hidden_size=128, batch_first=True, bidirectional=True)
        self.attention_fc = nn.Linear(256, 1)
        self.classifier = nn.Sequential(
            nn.Dropout(0.5),
            nn.Linear(256, 2),
        )

    def forward(self, x):
        x = x.permute(0, 2, 1)
        out_small = self.cnn_small(x)
        out_large = self.cnn_large(x)
        out = torch.cat([out_small, out_large], dim=1)
        out = out.permute(0, 2, 1)
        lstm_out, _ = self.lstm(out)
        attn = torch.softmax(self.attention_fc(lstm_out), dim=1)
        attn_out = torch.sum(lstm_out * attn, dim=1)
        return self.classifier(attn_out)

_emotion_model = None
_device = torch.device("cpu")

def load_emotion_model(window_size: int, channels: int):
    global _emotion_model
    if _emotion_model is None and os.path.exists(MODEL_PTH):
        model = CNN_LSTM_Attention(in_channels=channels, num_classes=2)
        state = torch.load(MODEL_PTH, map_location=_device)
        model.load_state_dict(state)
        model.eval()
        _emotion_model = model
    return _emotion_model

def predict_emotion(window: np.ndarray) -> tuple[int, float]:
    # window: (T, C)
    if window.ndim != 2:
        raise ValueError("window must be 2D (time, channels)")
    model = load_emotion_model(window.shape[0], window.shape[1])
    if model is None:
        return 0, 0.0
    x = torch.tensor(window, dtype=torch.float32).unsqueeze(0)
    with torch.no_grad():
        logits = model(x)
        probs = torch.softmax(logits, dim=1).cpu().numpy()[0]
        label = int(np.argmax(probs))
        conf = float(probs[label])
    return label, conf


