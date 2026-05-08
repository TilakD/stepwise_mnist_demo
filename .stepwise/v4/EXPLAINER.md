# Explainer: mnist-digit-stepwise v4

## What this is

Added [mnist_app/eval.py](mnist_app/eval.py): a standalone evaluation script
that loads `checkpoints/mnist_cnn.pt`, runs the test loader through the model
under `torch.no_grad()` with a tqdm bar, and reports test loss and accuracy.

- Reuses [mnist_app/data.py](mnist_app/data.py) for the MNIST test loader and
  [mnist_app/model.py](mnist_app/model.py) for `MnistCNN`.
- Reuses `pick_device` and the default checkpoint path from
  [mnist_app/train.py](mnist_app/train.py) — no duplication.
- CLI: `--ckpt`, `--batch-size`, `--device`, `--threshold` (default `0.98`).
- Exits **0** if `test_accuracy >= threshold`, **1** otherwise — usable in
  CI / pre-deploy checks.

Verified run on the v3 checkpoint:

```
test loss: 0.0468 | test accuracy: 0.9847 (9847/10000)
PASS: test accuracy 0.9847 >= threshold 0.9800
```

## Why now

v3 reported a test accuracy *during* training, but that's a mid-training
side effect, not a formal measurement. The acceptance criterion ("≥98% test
accuracy") needs an isolated script that loads only the saved checkpoint —
that proves the persisted weights, not just the live in-memory ones.

## How it fits the flowchart node

Flowchart node **V4: "Evaluation script — reach >=98% test acc"**. The file
implements that measurement and gates pass/fail on the threshold. The plan
allowed for tuning epochs/lr if v3 fell short; the v3 1-epoch checkpoint
already cleared 98%, so no retraining was needed.

## What's next

**v5 — Inference helper** (`mnist_app/infer.py`): a `predict(image) -> (digit, confidence)`
function that takes an arbitrary PIL/file/path image (PNG/JPG), converts to
grayscale, resizes to 28×28, applies MNIST normalization, **auto-inverts**
black-on-white uploads to match MNIST's white-on-black convention, and
returns the predicted digit plus softmax confidence.

## What's deliberately omitted

- No per-class accuracy, confusion matrix, or precision/recall — single
  scalar accuracy is what the acceptance criterion calls for.
- No re-training fallback inside this script. If a future checkpoint fails,
  the user re-runs `python -m mnist_app.train --epochs N`.
- No comparison across multiple checkpoints; this script evaluates one.

## Risks

- **Threshold is hard-coded at 0.98** unless overridden with `--threshold`.
  Lowering it silently would mask a regression — keep the default.
- **CUDA non-determinism**: re-running training may yield ±0.1% jitter, so
  borderline checkpoints could flip pass/fail. Current margin (98.47%) is
  comfortable.
- Loading a checkpoint produced by a future, incompatible `MnistCNN` arch
  change would error in `load_state_dict`; that's intended.

### Verification you can run

```
python -m mnist_app.eval
```

Expect: a tqdm eval bar and a final `PASS: test accuracy 0.98xx >= threshold 0.9800`
line, with exit code 0.

---

Please reply with a **one-line summary** covering: what changed, why now, and
how it fits the v4 flowchart node.
