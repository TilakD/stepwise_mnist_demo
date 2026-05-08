"""MNIST data loading.

Downloads MNIST via torchvision and exposes train/test DataLoaders using
the standard MNIST normalization (mean=0.1307, std=0.3081).

Run as a module for a smoke check:

    python -m mnist_app.data
"""

from __future__ import annotations

from pathlib import Path
from typing import Tuple

import torch
from torch.utils.data import DataLoader
from torchvision import datasets, transforms
from tqdm import tqdm

# Standard MNIST channel statistics.
MNIST_MEAN = (0.1307,)
MNIST_STD = (0.3081,)

DEFAULT_DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def build_transform() -> transforms.Compose:
    """Return the canonical MNIST transform: ToTensor + Normalize."""
    return transforms.Compose(
        [
            transforms.ToTensor(),
            transforms.Normalize(MNIST_MEAN, MNIST_STD),
        ]
    )


def get_dataloaders(
    batch_size: int = 128,
    data_dir: Path | str = DEFAULT_DATA_DIR,
    num_workers: int = 0,
    download: bool = True,
) -> Tuple[DataLoader, DataLoader]:
    """Return (train_loader, test_loader) for MNIST."""
    data_dir = Path(data_dir)
    data_dir.mkdir(parents=True, exist_ok=True)
    transform = build_transform()

    train_set = datasets.MNIST(
        root=str(data_dir), train=True, download=download, transform=transform
    )
    test_set = datasets.MNIST(
        root=str(data_dir), train=False, download=download, transform=transform
    )

    train_loader = DataLoader(
        train_set,
        batch_size=batch_size,
        shuffle=True,
        num_workers=num_workers,
        pin_memory=False,
    )
    test_loader = DataLoader(
        test_set,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=False,
    )
    return train_loader, test_loader


def _smoke_check() -> None:
    """Iterate one epoch worth of batches with a tqdm bar to verify wiring."""
    train_loader, test_loader = get_dataloaders(batch_size=256)
    print(
        f"train batches: {len(train_loader)} | test batches: {len(test_loader)} | "
        f"train samples: {len(train_loader.dataset)} | test samples: {len(test_loader.dataset)}"
    )

    # Pull a single batch to confirm shapes.
    images, labels = next(iter(train_loader))
    assert images.shape[1:] == (1, 28, 28), f"unexpected image shape {images.shape}"
    assert labels.dtype == torch.int64, f"unexpected label dtype {labels.dtype}"
    print(f"sample batch: images={tuple(images.shape)} labels={tuple(labels.shape)}")

    # Walk the test loader fully with a progress bar (cheap, ~40 batches).
    total = 0
    for images, _ in tqdm(test_loader, desc="test loader smoke"):
        total += images.size(0)
    print(f"iterated {total} test samples successfully")


if __name__ == "__main__":
    _smoke_check()
