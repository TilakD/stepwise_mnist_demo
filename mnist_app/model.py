"""MNIST CNN model.

A small Conv-Conv-FC convolutional network sized for MNIST. Designed to be
trainable to >=98% test accuracy on CPU within a few epochs.

Run as a module for a smoke check:

    python -m mnist_app.model
"""

from __future__ import annotations

import torch
from torch import nn
from torch.nn import functional as F

NUM_CLASSES = 10


class MnistCNN(nn.Module):
    """Small CNN: [Conv-ReLU-Conv-ReLU-MaxPool-Dropout] -> [FC-ReLU-Dropout-FC]."""

    def __init__(self, num_classes: int = NUM_CLASSES, dropout: float = 0.25) -> None:
        super().__init__()
        # Input: (N, 1, 28, 28)
        self.conv1 = nn.Conv2d(1, 32, kernel_size=3, padding=1)   # -> (N, 32, 28, 28)
        self.conv2 = nn.Conv2d(32, 64, kernel_size=3, padding=1)  # -> (N, 64, 28, 28)
        self.pool = nn.MaxPool2d(2, 2)                            # -> (N, 64, 14, 14)
        self.dropout1 = nn.Dropout(dropout)
        self.fc1 = nn.Linear(64 * 14 * 14, 128)
        self.dropout2 = nn.Dropout(dropout)
        self.fc2 = nn.Linear(128, num_classes)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = F.relu(self.conv1(x))
        x = F.relu(self.conv2(x))
        x = self.pool(x)
        x = self.dropout1(x)
        x = torch.flatten(x, 1)
        x = F.relu(self.fc1(x))
        x = self.dropout2(x)
        return self.fc2(x)  # raw logits


def count_parameters(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters() if p.requires_grad)


def _smoke_check() -> None:
    model = MnistCNN()
    n_params = count_parameters(model)
    print(f"MnistCNN trainable parameters: {n_params:,}")

    model.eval()
    dummy = torch.randn(4, 1, 28, 28)
    with torch.no_grad():
        logits = model(dummy)
    assert logits.shape == (4, NUM_CLASSES), f"unexpected logits shape {logits.shape}"
    print(f"forward pass OK: input={tuple(dummy.shape)} -> logits={tuple(logits.shape)}")
    probs = torch.softmax(logits, dim=1)
    print(f"softmax row sums: {probs.sum(dim=1).tolist()}")


if __name__ == "__main__":
    _smoke_check()
