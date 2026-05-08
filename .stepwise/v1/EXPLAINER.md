# Explainer: mnist-digit-stepwise v1

## What this is

The walking skeleton: a `mnist_app/` Python package plus a pinned `requirements.txt`,
with a single working module `mnist_app.data` that downloads MNIST via `torchvision`
and exposes `get_dataloaders(batch_size, data_dir)` returning train/test
`DataLoader`s under the canonical normalization (mean=0.1307, std=0.3081).

Running `python -m mnist_app.data` performs a smoke check that:

- builds both DataLoaders (60k train / 10k test),
- pulls one batch and asserts shape `(N, 1, 28, 28)` and `int64` labels,
- iterates the full test loader behind a `tqdm` progress bar.

Also added: `.gitignore` (ignores `data/`, `checkpoints/`, `__pycache__/`, `.venv/`).

## Why now

Nothing else (model, training, UI) can be built or verified without a reliable,
normalized data path. v1 isolates the one piece every later version depends on,
and proves the environment is wired (PyTorch + torchvision + tqdm installed and
importable, MNIST reachable from this network).

## How it fits the flowchart node

Flowchart node **V1: "Project skeleton + data loader"**. The package layout +
`data.py` are exactly that node, no more.

Note: the plan sketched `src/mnist_app/`; I used a top-level `mnist_app/` package
so `python -m mnist_app.data` works without an editable install. Functionally
identical for our purposes.

## What's next

**v2 — CNN model module** (`mnist_app/model.py`): a small Conv-Conv-FC `nn.Module`,
parameter count printout, and a forward-pass shape check on a dummy `(1, 1, 28, 28)`
tensor.

## What's deliberately omitted

- No model, no training loop, no evaluation, no inference, no UI.
- No data augmentation (added later only if needed to hit 98% in v4).
- No `pyproject.toml` / packaging metadata; not required to run yet.
- No tests beyond the `__main__` smoke check.

## Risks

- **First-run download**: requires internet; verified working against the
  `ossci-datasets.s3.amazonaws.com` MNIST mirror (the original `yann.lecun.com`
  URL 404s — torchvision falls back automatically).
- **Pinned versions**: `torch==2.3.1`, `torchvision==0.18.1`, `gradio==4.36.1`.
  Change cautiously; downstream versions assume these.

### Verification you can run

```
source .venv/bin/activate
python -m mnist_app.data
```

Expect: `train batches: 235 | test batches: 40 ...` and a tqdm bar finishing
`iterated 10000 test samples successfully`.

---

Please reply with a **one-line summary** covering: what changed, why now, and
how it fits the v1 flowchart node.
