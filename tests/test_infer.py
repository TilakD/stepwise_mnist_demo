"""Smoke tests for `mnist_app.infer.predict`.

Verifies that the trained checkpoint correctly classifies a small batch of
real MNIST test samples in both their native (white-on-black) orientation
and the inverted (black-on-white, "upload-style") orientation.

Skipped automatically if the checkpoint or the MNIST dataset are missing.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from PIL import ImageOps

from mnist_app.infer import predict
from mnist_app.train import DEFAULT_CKPT

SAMPLE_INDICES = [0, 1, 2, 7, 42, 100, 250, 999]
MIN_CORRECT = 7  # out of 8 in each orientation
MIN_CONFIDENCE = 0.80


@pytest.fixture(scope="module")
def mnist_test_set():
    if not Path(DEFAULT_CKPT).exists():
        pytest.skip(f"checkpoint missing: {DEFAULT_CKPT} — run `python -m mnist_app.train`")
    try:
        from torchvision import datasets
    except ImportError:
        pytest.skip("torchvision not installed")
    try:
        return datasets.MNIST(root="data", train=False, download=False)
    except RuntimeError:
        pytest.skip("MNIST data not on disk — run `python -m mnist_app.data` first")


def _evaluate(images_and_labels) -> tuple[int, int, float]:
    correct = 0
    total = 0
    confidences: list[float] = []
    for img, label in images_and_labels:
        digit, confidence, _ = predict(img)
        total += 1
        if digit == label:
            correct += 1
            confidences.append(confidence)
    avg_conf = sum(confidences) / max(len(confidences), 1)
    return correct, total, avg_conf


def test_predict_native_orientation(mnist_test_set) -> None:
    samples = [mnist_test_set[i] for i in SAMPLE_INDICES]
    correct, total, avg_conf = _evaluate(samples)
    assert correct >= MIN_CORRECT, f"only {correct}/{total} correct on native MNIST"
    assert avg_conf >= MIN_CONFIDENCE, f"avg confidence {avg_conf:.3f} below {MIN_CONFIDENCE}"


def test_predict_inverted_orientation(mnist_test_set) -> None:
    samples = [(ImageOps.invert(img), label) for img, label in (mnist_test_set[i] for i in SAMPLE_INDICES)]
    correct, total, avg_conf = _evaluate(samples)
    assert correct >= MIN_CORRECT, f"only {correct}/{total} correct on inverted (upload-style) MNIST"
    assert avg_conf >= MIN_CONFIDENCE, f"avg confidence {avg_conf:.3f} below {MIN_CONFIDENCE}"
