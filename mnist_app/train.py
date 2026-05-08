"""MNIST training script.

Trains `MnistCNN` on MNIST with Adam + CrossEntropyLoss, shows a tqdm bar per
epoch with running loss/accuracy, and saves a checkpoint to
`checkpoints/mnist_cnn.pt`.

Run:

    python -m mnist_app.train --epochs 5 --batch-size 128 --lr 1e-3
"""

from __future__ import annotations

import argparse
from pathlib import Path

import torch
from torch import nn, optim
from tqdm import tqdm

from mnist_app.data import get_dataloaders
from mnist_app.model import MnistCNN, count_parameters

DEFAULT_CKPT = Path(__file__).resolve().parent.parent / "checkpoints" / "mnist_cnn.pt"


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Train MnistCNN on MNIST.")
    p.add_argument("--epochs", type=int, default=5)
    p.add_argument("--batch-size", type=int, default=128)
    p.add_argument("--lr", type=float, default=1e-3)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--ckpt", type=Path, default=DEFAULT_CKPT)
    p.add_argument("--device", type=str, default="auto", choices=["auto", "cpu", "cuda"])
    return p.parse_args()


def pick_device(choice: str) -> torch.device:
    if choice == "auto":
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")
    return torch.device(choice)


def train_one_epoch(
    model: nn.Module,
    loader,
    optimizer: optim.Optimizer,
    loss_fn: nn.Module,
    device: torch.device,
    epoch: int,
    epochs: int,
) -> tuple[float, float]:
    model.train()
    running_loss = 0.0
    correct = 0
    seen = 0
    bar = tqdm(loader, desc=f"epoch {epoch}/{epochs} train", leave=False)
    for images, labels in bar:
        images = images.to(device, non_blocking=True)
        labels = labels.to(device, non_blocking=True)

        optimizer.zero_grad(set_to_none=True)
        logits = model(images)
        loss = loss_fn(logits, labels)
        loss.backward()
        optimizer.step()

        batch_n = labels.size(0)
        running_loss += loss.item() * batch_n
        correct += (logits.argmax(dim=1) == labels).sum().item()
        seen += batch_n
        bar.set_postfix(loss=f"{running_loss / seen:.4f}", acc=f"{correct / seen:.4f}")
    return running_loss / seen, correct / seen


@torch.no_grad()
def evaluate(
    model: nn.Module,
    loader,
    loss_fn: nn.Module,
    device: torch.device,
) -> tuple[float, float]:
    model.eval()
    running_loss = 0.0
    correct = 0
    seen = 0
    bar = tqdm(loader, desc="eval", leave=False)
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
    return running_loss / seen, correct / seen


def main() -> None:
    args = parse_args()
    torch.manual_seed(args.seed)
    device = pick_device(args.device)
    print(f"device: {device}")

    train_loader, test_loader = get_dataloaders(batch_size=args.batch_size)
    model = MnistCNN().to(device)
    print(f"model params: {count_parameters(model):,}")

    optimizer = optim.Adam(model.parameters(), lr=args.lr)
    loss_fn = nn.CrossEntropyLoss()

    best_acc = 0.0
    args.ckpt.parent.mkdir(parents=True, exist_ok=True)

    for epoch in range(1, args.epochs + 1):
        train_loss, train_acc = train_one_epoch(
            model, train_loader, optimizer, loss_fn, device, epoch, args.epochs
        )
        val_loss, val_acc = evaluate(model, test_loader, loss_fn, device)
        print(
            f"epoch {epoch}/{args.epochs} | "
            f"train loss {train_loss:.4f} acc {train_acc:.4f} | "
            f"test loss {val_loss:.4f} acc {val_acc:.4f}"
        )

        if val_acc > best_acc:
            best_acc = val_acc
            torch.save(
                {
                    "model_state_dict": model.state_dict(),
                    "epoch": epoch,
                    "test_acc": val_acc,
                    "args": vars(args) | {"ckpt": str(args.ckpt)},
                },
                args.ckpt,
            )
            print(f"  saved checkpoint -> {args.ckpt} (test_acc={val_acc:.4f})")

    print(f"best test accuracy: {best_acc:.4f}")


if __name__ == "__main__":
    main()
