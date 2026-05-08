# Chat Transcript — MNIST Digit Classifier (StepWise)

Session date: 2026-05-08
Workspace: `/home/tilakd/mnist-digit-stepwise`
Workflow: StepWise (Discover → Decompose → Align → Build-loop with per-version gates)

---

## Phase 1 — Discovery

**User:**
> Follow the StepWise workflow defined in `.github/instructions/stepwise.instructions.md` and `.stepwise/skills/`.
>
> Goal: Build an MNIST digit classifier with a small upload UI. A user uploads a handwritten digit image and sees the predicted number.
>
> Phase 1: Discovery — ask up to 3 clarifying questions.
> Phase 2: Decomposition — write `.stepwise/PLAN.md` with a Mermaid flowchart and version table.
> Stop after the plan and wait for my alignment.
> Do not write any implementation code yet.

**Assistant — clarifying questions:**
1. Stack? → **PyTorch + Gradio**
2. Model? → **Train a small CNN from scratch on MNIST in this repo**
3. Acceptance? → **Local app: upload PNG/JPG of a digit, see predicted 0-9 + confidence; >=98% test accuracy**

---

## Phase 2 — Decomposition

Wrote [.stepwise/PLAN.md](.stepwise/PLAN.md): greenfield, 7 versions, Mermaid flowchart `V1 → V2 → V3 → V4 → V5 → V6 → V7 → DONE`, risks (preprocessing mismatch / accuracy / dataset download / gradio drift), explicitly omitted (drawing canvas, Docker, ONNX, etc.).

**User:** `approved`

---

## Phase 3 — Build-loop

### v1 — Project skeleton + data loader (node V1)

**Built:**
- `requirements.txt` (pinned torch/torchvision/tqdm/gradio/pillow/numpy)
- `mnist_app/__init__.py`, `mnist_app/data.py` (`get_dataloaders()` + tqdm smoke check)
- `.gitignore`

**Verified:** `python -m mnist_app.data` → 60k train / 10k test, batch shape `(N, 1, 28, 28)`, tqdm bar OK.

**Deviation logged:** package placed at top-level `mnist_app/` (not `src/mnist_app/`) so `python -m` works without an editable install.

**Gate:**
- First summary: *"this code all about launching falcon heavy!"* → **rejected**, re-explained.
- Second summary: *"so, you have created a data folder and mnist data, basically images and labels are present there. There is also mnist_app, where you have created data.py, where the data loaders are present from pytorch. this is used to batch and load data for training and testing — this is foundational step for model training in pytorch."* → **accepted**.

### v2 — CNN model module (node V2)

**Built:** `mnist_app/model.py` with `MnistCNN`:
`Conv(1→32) → Conv(32→64) → MaxPool → Dropout → FC(→128) → Dropout → FC(→10)`, returns raw logits.

**Verified:** **1,625,866** trainable params, forward pass `(4,1,28,28) → (4,10)` OK.

**Gate accepted:** developer summary correctly described conv/pool/dropout/FC arch and 10-class output. Minor correction noted in SUMMARY: MNIST is **28×28** (not 32×32); flatten is `64·14·14`.

### v3 — Training script with tqdm + checkpoint (node V3)

**Built:** `mnist_app/train.py` — Adam + CrossEntropyLoss, tqdm-instrumented per-epoch train/eval, best-checkpoint save to `checkpoints/mnist_cnn.pt`. CLI flags: `--epochs --batch-size --lr --seed --ckpt --device`.

**Verified:** 1-epoch smoke run on CUDA → train acc 0.9439, **test acc 0.9847**, checkpoint written.

**Gate:**
- First summary mistakenly described inference → re-explained that v3 is the *training* script (not inference).
- Second summary correctly identified CLI args, GPU/CPU device picker, per-epoch train function → **accepted**.

### v4 — Evaluation script (node V4)

**Built:** `mnist_app/eval.py` — loads checkpoint, runs tqdm test-set eval, exits 0/1 against `--threshold` (default `0.98`).

**Verified:** **9847/10000 = 98.47%** → `PASS: test accuracy 0.9847 >= threshold 0.9800`, exit 0. **Acceptance criterion met.**

**Gate accepted:** *"evaluations script is taking the trained checkpoint and validating it on the test set. you have set an acceptance threshold as well."*

### v5 — Inference helper (node V5)

**Built:** `mnist_app/infer.py` exposing `predict(image) -> (digit, confidence, probs)`.
- Accepts file path / `bytes` / `PIL.Image` / `numpy.ndarray`.
- Auto-inverts when mean pixel `> 127` (handles black-ink-on-white-paper uploads vs. MNIST's white-on-black).
- Resizes to 28×28 + applies the same `Normalize(0.1307, 0.3081)` transform as training (no train/serve skew).
- `load_model()` caches by `(ckpt, device)`.
- CLI prints predicted digit + top-3.

**Verified:** 5 MNIST samples × 2 orientations:
```
label=7 | mnist-style pred=7 (1.000) | upload-style pred=7 (1.000)
label=2 | mnist-style pred=2 (1.000) | upload-style pred=2 (1.000)
label=1 | mnist-style pred=1 (0.999) | upload-style pred=1 (0.999)
label=9 | mnist-style pred=9 (0.904) | upload-style pred=9 (0.904)
label=4 | mnist-style pred=4 (0.999) | upload-style pred=4 (0.999)
ALL MATCH: True
```

**Gate accepted:** *"this is an inference code where the trained and validated ckpt is loaded into memory, a new image is inferenced and we get the output labels with confidence score."*

### v6 — Gradio upload UI (node V6)

**Built:** `mnist_app/app.py` — `gr.Interface(fn=classify, inputs=gr.Image(...sources=["upload"]), outputs=gr.Label(num_top_classes=3))`. `classify()` is a one-line wrapper around `predict()`. Warms the model at startup. CLI: `--host --port --share`.

**Dependency churn (logged in JOURNAL):**
- `gradio==4.36.1` failed at import — `huggingface_hub` 1.x removed `HfFolder`.
- `gradio==4.44.1` failed at first request — `Jinja2` template cache + `gradio_client` schema bug (`'bool' is not iterable`).
- Settled on **`gradio==6.14.0`** with one API rename: `allow_flagging="never"` → `flagging_mode="never"`. `requirements.txt` updated.

**Verified:** server bound to `http://127.0.0.1:7861`, `curl -sI` → `HTTP/1.1 200 OK`.

**Gate accepted:** *"an app was developed using gradio. It works locally, where we can upload an image through web browser and inference happens in the backend, results are visualized back to the user."*

### v7 — Polish (node V7)

**Built:**
- `README.md` — quickstart (5 commands), project layout, CLI reference, acceptance proof, gradio-pin note.
- `tests/test_infer.py` — 8-sample pytest smoke test asserting ≥7/8 correct + avg confidence ≥0.80 in both native and inverted orientations. Skips cleanly if checkpoint or MNIST data are missing.
- `tests/conftest.py` — puts repo root on `sys.path` so `import mnist_app` works without an editable install.

**Verified:** `pytest -q` → **2 passed in 3.57s**.

**Gate accepted:** *"you added a readme containing instructions on how to install, how to run the app, the structure of the repo etc. you also added tests."*

---

## Final scoreboard

| v | Node | Deliverable | Status |
|---|---|---|---|
| v1 | V1 | `mnist_app/data.py` — MNIST DataLoaders | ✅ |
| v2 | V2 | `mnist_app/model.py` — `MnistCNN` (1.6M params) | ✅ |
| v3 | V3 | `mnist_app/train.py` — Adam + tqdm + checkpoint | ✅ |
| v4 | V4 | `mnist_app/eval.py` — formal eval, 98.47% PASS | ✅ |
| v5 | V5 | `mnist_app/infer.py` — `predict()` + auto-invert | ✅ |
| v6 | V6 | `mnist_app/app.py` — Gradio upload UI (HTTP 200) | ✅ |
| v7 | V7 | `README.md` + `tests/test_infer.py` (2 passed) | ✅ |

**Acceptance criteria met**
- ≥ 98% MNIST test accuracy → **98.47%**
- Local upload UI returns predicted digit 0–9 + confidence
- Smoke tests pass on both MNIST-native and upload-style (inverted) images

**Run it:**
```bash
python -m mnist_app.app
# open http://127.0.0.1:7860 and upload a digit
```

Per-version rationale: [.stepwise/v1/](.stepwise/v1/) … [.stepwise/v7/](.stepwise/v7/)
Decision log: [.stepwise/JOURNAL.md](.stepwise/JOURNAL.md)
Plan source of truth: [.stepwise/PLAN.md](.stepwise/PLAN.md)

---

## Notable observations from this session

- **Gates worked as intended.** Two summaries were rejected (v1 "falcon heavy", v3 "inference" mix-up). Re-explaining and asking for a corrected one-liner caught both before they polluted later versions.
- **Plan held.** No version slipped its scope, no new versions were inserted, no replanning was needed. Only meaningful drift was the gradio version pin in v6.
- **Risks called in the plan paid off.** The "preprocessing mismatch (white-on-black vs black-on-white)" risk is exactly what `_maybe_invert()` in v5 solves and what `tests/test_infer.py` guards against.
- **Smoke checks at every step caught issues fast** — gradio dependency hell in v6 surfaced in seconds rather than being discovered later by the user.
