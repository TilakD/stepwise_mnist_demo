# Explainer: mnist-digit-stepwise v2

## What this is

Added [mnist_app/model.py](mnist_app/model.py) defining `MnistCNN`, a small
convolutional network for MNIST:

- `Conv(1→32, 3x3, pad 1) → ReLU`
- `Conv(32→64, 3x3, pad 1) → ReLU`
- `MaxPool 2x2 → Dropout(0.25)`
- `Flatten → Linear(64·14·14 → 128) → ReLU → Dropout(0.25)`
- `Linear(128 → 10)` (raw logits)

`forward()` returns logits — softmax/CrossEntropyLoss is applied later by the
training and inference code. Module also exposes `count_parameters(model)` and
a `__main__` smoke check that:

- prints the trainable parameter count,
- runs a forward pass on a dummy `(4, 1, 28, 28)` tensor,
- asserts logits shape `(4, 10)` and confirms softmax rows sum to 1.

Verified output: **1,625,866 trainable params**, forward pass OK.

## Why now

v1 produced batches of shape `(N, 1, 28, 28)`. The next thing missing is a
function that maps those batches to 10-way class logits. Defining the model
module in isolation (no training loop yet) keeps the architecture decision
reviewable on its own and lets v3 focus purely on the optimization loop.

## How it fits the flowchart node

Flowchart node **V2: "CNN model module"**. The file delivers exactly one
`nn.Module` plus a parameter count and shape check — no training, no I/O,
no checkpoints.

## What's next

**v3 — Training script with tqdm + checkpoint** (`mnist_app/train.py`):
wires `get_dataloaders()` (v1) to `MnistCNN` (v2) with `Adam` +
`CrossEntropyLoss`, runs an epoch loop with a tqdm progress bar showing
running loss/accuracy, and saves `checkpoints/mnist_cnn.pt`.

## What's deliberately omitted

- No training loop, optimizer, loss, or checkpoint here.
- No batch-norm, residual blocks, or learning-rate scheduling — kept simple
  so the 98% target is reached with plain Adam in a few epochs (revisit only
  if v4 falls short).
- No softmax inside `forward()` — `nn.CrossEntropyLoss` expects raw logits.

## Risks

- **Capacity**: 1.6M params is comfortably enough for MNIST; risk is overfit,
  mitigated by the two `Dropout(0.25)` layers.
- **Input contract**: model assumes inputs are already normalized to the
  MNIST mean/std produced by `mnist_app.data.build_transform()`. v5 inference
  must replicate this preprocessing exactly or accuracy will drop on uploads.

### Verification you can run

```
python -m mnist_app.model
```

Expect: `MnistCNN trainable parameters: 1,625,866` and
`forward pass OK: input=(4, 1, 28, 28) -> logits=(4, 10)`.

---

Please reply with a **one-line summary** covering: what changed, why now, and
how it fits the v2 flowchart node.
