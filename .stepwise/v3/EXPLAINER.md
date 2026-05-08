# Explainer: mnist-digit-stepwise v3

## What this is

Added [mnist_app/train.py](mnist_app/train.py): a CLI training script that
ties v1's data loaders to v2's `MnistCNN`.

- **Optimizer**: `torch.optim.Adam`, lr `1e-3` (configurable).
- **Loss**: `nn.CrossEntropyLoss` (consumes raw logits from the model).
- **Loop**: per epoch, `train_one_epoch` then `evaluate` on the test set.
  Both run inside `tqdm` bars with live `loss` / `acc` postfix.
- **Device**: `--device auto|cpu|cuda` (default auto-detects CUDA).
- **Checkpoint**: best-test-accuracy checkpoint saved to
  `checkpoints/mnist_cnn.pt` as a dict with `model_state_dict`, `epoch`,
  `test_acc`, and the run's `args`.
- **CLI flags**: `--epochs` (default 5), `--batch-size` (128), `--lr` (1e-3),
  `--seed` (42), `--ckpt`, `--device`.

Smoke-verified with 1 epoch: train acc 0.9439, **test acc 0.9847**, checkpoint
written to `checkpoints/mnist_cnn.pt`. (Final accuracy target is owned by v4.)

## Why now

v1 gave us batches and v2 gave us a model; the missing piece is the loop that
turns random weights into trained weights and persists them. Putting the loop
in its own file keeps the model module clean and lets v4 load the checkpoint
without re-running training.

## How it fits the flowchart node

Flowchart node **V3: "Training script with tqdm + checkpoint"**. The script
delivers exactly that: a tqdm-instrumented training loop that writes
`checkpoints/mnist_cnn.pt`. The inline test-set evaluation is here only to
decide which checkpoint to keep — it is *not* the formal eval (that's v4).

## What's next

**v4 — Evaluation script** (`mnist_app/eval.py`): loads the saved checkpoint,
computes test accuracy with a tqdm bar, and confirms the >=98% acceptance
criterion. If v3's default 5-epoch run misses the target, v4 also tunes
epochs/lr.

## What's deliberately omitted

- No data augmentation, LR scheduler, or early stopping.
- No TensorBoard / W&B logging.
- No mixed precision (`torch.cuda.amp`) — not needed for MNIST.
- No resume-from-checkpoint flag.
- The eval inside `train.py` is intentionally minimal; v4 owns the formal
  measurement and reporting.

## Risks

- **CUDA assumed available here**: training ran on `cuda`. CPU works too
  (slower); `--device cpu` forces it.
- **Checkpoint format**: stored as a dict, not raw `state_dict`. v4/v5 must
  load with `torch.load(...)["model_state_dict"]`.
- **Determinism**: `torch.manual_seed` is set, but DataLoader shuffling on
  CUDA is not bit-exact across runs — accuracy will jitter ~±0.1%.

### Verification you can run

```
python -m mnist_app.train --epochs 1
```

Expect: a tqdm bar per epoch, a final line like
`epoch 1/1 | train ... | test ... acc 0.98xx`, and
`checkpoints/mnist_cnn.pt` on disk.

---

Please reply with a **one-line summary** covering: what changed, why now, and
how it fits the v3 flowchart node.
