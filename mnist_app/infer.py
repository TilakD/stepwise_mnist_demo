"""Single-image MNIST inference.

Exposes `predict(image)` which accepts a file path, bytes, or PIL Image,
preprocesses it to match the MNIST training distribution, and returns
`(digit, confidence, probabilities)`.

Key preprocessing steps:

1. Convert to grayscale (mode "L").
2. Auto-invert if the background is light (uploads are usually black ink on
   white paper; MNIST is white digit on black background).
3. Resize to 28x28 with bilinear interpolation.
4. Apply MNIST normalization (mean=0.1307, std=0.3081).

Run as a module on a file:

    python -m mnist_app.infer path/to/digit.png
"""

from __future__ import annotations

import argparse
import io
import sys
from pathlib import Path
from typing import Union

import numpy as np
import torch
from PIL import Image, ImageOps

from mnist_app.data import build_transform
from mnist_app.model import MnistCNN, NUM_CLASSES
from mnist_app.train import DEFAULT_CKPT, pick_device

ImageInput = Union[str, Path, bytes, Image.Image, np.ndarray]

_MODEL_CACHE: dict[tuple[str, str], MnistCNN] = {}
_TRANSFORM = build_transform()


def _to_pil(image: ImageInput) -> Image.Image:
    if isinstance(image, Image.Image):
        return image
    if isinstance(image, (str, Path)):
        return Image.open(image)
    if isinstance(image, (bytes, bytearray)):
        return Image.open(io.BytesIO(image))
    if isinstance(image, np.ndarray):
        return Image.fromarray(image)
    raise TypeError(f"unsupported image input type: {type(image).__name__}")


def _maybe_invert(gray: Image.Image) -> Image.Image:
    """Invert if the image looks like dark-ink-on-light-paper.

    MNIST is light digit on dark background (mean pixel ~33/255). If the mean
    is high, the upload is likely the inverse and we invert it.
    """
    arr = np.asarray(gray, dtype=np.float32)
    if arr.mean() > 127.0:
        return ImageOps.invert(gray)
    return gray


def preprocess(image: ImageInput) -> torch.Tensor:
    """Return a normalized (1, 1, 28, 28) tensor ready for `MnistCNN`."""
    pil = _to_pil(image).convert("L")
    pil = _maybe_invert(pil)
    pil = pil.resize((28, 28), Image.BILINEAR)
    tensor = _TRANSFORM(pil)  # (1, 28, 28)
    return tensor.unsqueeze(0)  # (1, 1, 28, 28)


def load_model(
    ckpt_path: Path | str = DEFAULT_CKPT,
    device: torch.device | str = "auto",
) -> MnistCNN:
    """Load (and cache) the trained MnistCNN on the requested device."""
    if isinstance(device, str):
        device = pick_device(device)
    ckpt_path = Path(ckpt_path)
    key = (str(ckpt_path.resolve()), str(device))
    if key in _MODEL_CACHE:
        return _MODEL_CACHE[key]

    if not ckpt_path.exists():
        raise FileNotFoundError(
            f"checkpoint not found: {ckpt_path} — run `python -m mnist_app.train` first"
        )
    payload = torch.load(ckpt_path, map_location=device)
    model = MnistCNN().to(device)
    model.load_state_dict(payload["model_state_dict"])
    model.eval()
    _MODEL_CACHE[key] = model
    return model


@torch.no_grad()
def predict(
    image: ImageInput,
    ckpt_path: Path | str = DEFAULT_CKPT,
    device: torch.device | str = "auto",
) -> tuple[int, float, list[float]]:
    """Predict the digit in `image`.

    Returns `(digit, confidence, probabilities)` where `probabilities` is a
    length-10 list summing to 1.0.
    """
    model = load_model(ckpt_path=ckpt_path, device=device)
    model_device = next(model.parameters()).device

    x = preprocess(image).to(model_device)
    logits = model(x)
    probs = torch.softmax(logits, dim=1).squeeze(0).cpu()
    digit = int(probs.argmax().item())
    confidence = float(probs[digit].item())
    assert len(probs) == NUM_CLASSES
    return digit, confidence, probs.tolist()


def _cli() -> int:
    p = argparse.ArgumentParser(description="Predict the digit in a single image.")
    p.add_argument("image", type=Path, help="Path to a PNG/JPG image of a single digit.")
    p.add_argument("--ckpt", type=Path, default=DEFAULT_CKPT)
    p.add_argument("--device", type=str, default="auto", choices=["auto", "cpu", "cuda"])
    args = p.parse_args()

    digit, conf, probs = predict(args.image, ckpt_path=args.ckpt, device=args.device)
    print(f"predicted digit: {digit} (confidence {conf:.4f})")
    ranked = sorted(enumerate(probs), key=lambda kv: kv[1], reverse=True)
    print("top-3:", ", ".join(f"{d}={p:.4f}" for d, p in ranked[:3]))
    return 0


if __name__ == "__main__":
    sys.exit(_cli())
