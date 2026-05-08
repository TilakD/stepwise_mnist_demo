"""MNIST evaluation script.

Loads a trained checkpoint and reports test-set accuracy and loss.
Confirms the >=98% acceptance criterion.

Run:

    python -m mnist_app.eval --ckpt checkpoints/mnist_cnn.pt
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import torch
from torch import nn
from tqdm import tqdm

from mnist_app.data import get_dataloaders
from mnist_app.model import MnistCNN
from mnist_app.train import DEFAULT_CKPT, pick_device

ACCEPTANCE_THRESHOLD = 0.98


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Evaluate MnistCNN checkpoint on MNIST test set.")
    p.add_argument("--ckpt", type=Path, default=DEFAULT_CKPT)
    p.add_argument("--batch-size", type=int, default=256)
    p.add_argument("--device", type=str, default="auto", choices=["auto", "cpu", "cuda"])
    p.add_argument(
        "--threshold",
        type=float,
        default=ACCEPTANCE_THRESHOLD,
        help="Minimum test accuracy required to exit 0.",
    )
    return p.parse_args()


def load_model(ckpt_path: Path, device: torch.device) -> tuple[MnistCNN, dict]:
    if not ckpt_path.exists():
        raise FileNotFoundError(
            f"checkpoint not found: {ckpt_path} — run `python -m mnist_app.train` first"
        )
    payload = torch.load(ckpt_path, map_location=device)
    model = MnistCNN().to(device)
    model.load_state_dict(payload["model_state_dict"])
    model.eval()
    return model, payload


@torch.no_grad()
def evaluate_test(
    model: nn.Module, loader, loss_fn: nn.Module, device: torch.device
) -> tuple[float, float, int, int]:
    running_loss = 0.0
    correct = 0
    seen = 0
    bar = tqdm(loader, desc="evaluating")
    for images, labels in bar:
        images = images.to(device, non_blocking=True)
        labels = labels.to(device, non_blocking=True)
        logits = model(images)
        loss = loss_fn(logits, labels)

        batch_n = labels.size(0)
        running_loss += loss.item() * batch_n
        correct += (logits.argmax(dim=1) == labels).sum().item()
        seen += batch_n
        bar.set_postfix(loss=f"{running_loss / seen:.4f}", acc=f"{correct / seen:.4f}")
    return running_loss / seen, correct / seen, correct, seen


def main() -> int:
    args = parse_args()
    device = pick_device(args.device)
    print(f"device: {device}")

    model, payload = load_model(args.ckpt, device)
    train_epoch = payload.get("epoch", "?")
    train_acc = payload.get("test_acc", float("nan"))
    print(
        f"loaded checkpoint: {args.ckpt} (saved at epoch {train_epoch}, "
        f"train-time test_acc={train_acc:.4f})"
    )

    _, test_loader = get_dataloaders(batch_size=args.batch_size)
    loss_fn = nn.CrossEntropyLoss()

    test_loss, test_acc, correct, seen = evaluate_test(model, test_loader, loss_fn, device)
    print(
        f"test loss: {test_loss:.4f} | test accuracy: {test_acc:.4f} "
        f"({correct}/{seen})"
    )

    if test_acc >= args.threshold:
        print(f"PASS: test accuracy {test_acc:.4f} >= threshold {args.threshold:.4f}")
        return 0
    print(
        f"FAIL: test accuracy {test_acc:.4f} < threshold {args.threshold:.4f} "
        "— train more epochs or tune lr."
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
