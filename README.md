# MNIST Digit Classifier

A small PyTorch + Gradio demo: train a CNN on MNIST, then upload a handwritten
digit through a local web UI and see the predicted number with confidence.

Built incrementally with [StepWise](.stepwise/PLAN.md) — see
[.stepwise/JOURNAL.md](.stepwise/JOURNAL.md) for the per-version history,
[.stepwise/vN/EXPLAINER.md](.stepwise/) for the rationale behind each step,
and [CHAT_TRANSCRIPT.md](CHAT_TRANSCRIPT.md) for the full session that produced this repo.

## Why StepWise worked well here

This project was built in 7 small versions instead of one big push. A few things
that made the experience noticeably better than a typical "spec → implement"
flow:

- **Agile, not waterfall.** Each version delivered exactly *one* runnable
  capability (data loader → model → training → eval → inference → UI →
  polish). At every step the system was demoable, so we could course-correct
  before the next layer was built. Compare to a waterfall pass where all
  preprocessing/model/training/UI choices have to be right up-front.
- **`EXPLAINER.md` per version is gold.** Before asking for a sign-off, the
  agent wrote a short card answering: *what changed, why now, how it fits
  the flowchart node, what's next, what's omitted, what risks remain*.
  That single page is the best record of intent — far more useful than git
  log messages or a long design doc — and it was written *while* the code
  was fresh, not retroactively.
- **`SUMMARY.md` gates kept the human in the loop.** The developer had to
  type a one-line summary in their own words before the next version
  started. This caught two real misunderstandings in this repo
  ("falcon heavy" on v1, "inference" on v3 instead of training) before
  they could compound. It also doubles as a project glossary: each
  `SUMMARY.md` is the developer's own description of what that piece does.
- **Tiny diffs are easy to review.** Each gate exposed at most ~100 lines of
  new code. Reviewing a 100-line diff with a one-page explainer attached is
  a totally different experience from reviewing a 2,000-line PR.
- **Risks were declared in the plan and revisited at the right step.** The
  black-on-white-vs-white-on-black preprocessing risk was called out in
  `PLAN.md` on day one and resolved exactly when v5 needed it — not
  discovered by a confused user later.
- **Replanning is cheap.** Because the plan, the explainers, and the
  journal are all version-pinned, deciding "let's redo v6" doesn't
  invalidate anything else.

## Quickstart

```bash
# 1. Set up the environment (Python 3.12+).
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Download MNIST + verify the data loaders.
python -m mnist_app.data

# 3. Train (auto-uses CUDA if available; ~1 minute on GPU).
python -m mnist_app.train --epochs 5

# 4. Confirm the checkpoint clears the >=98% test-accuracy threshold.
python -m mnist_app.eval

# 5. Launch the upload UI and open the printed URL.
python -m mnist_app.app
```

Then open `http://127.0.0.1:7860` in a browser, click **Upload**, and drop in
a PNG/JPG of a handwritten digit. Black ink on white paper works — the app
auto-inverts to match MNIST's white-on-black convention.

## Project layout

```
mnist_app/
  data.py    # MNIST DataLoaders (train + test, normalized).
  model.py   # Small Conv-Conv-FC CNN (~1.6M params).
  train.py   # Adam + CrossEntropy loop with tqdm + best-checkpoint save.
  eval.py    # Loads checkpoint, reports test accuracy, exits 0/1 vs threshold.
  infer.py   # `predict(image) -> (digit, confidence, probs)`; auto-inverts uploads.
  app.py     # Gradio upload UI wired to `predict()`.
tests/
  test_infer.py  # Smoke test: classify a handful of MNIST samples in both
                 # native and inverted orientations.
```

## Tests

```bash
pip install pytest
pytest -q
```

The tests skip automatically if the trained checkpoint or the MNIST dataset
aren't present locally.

## Acceptance criteria

- Local upload UI accepts PNG/JPG of a single digit and shows the predicted
  class 0–9 with a confidence bar (top-3).
- Trained model reaches **≥98% test accuracy** on MNIST. Verified:
  `python -m mnist_app.eval` →
  `test accuracy: 0.9847 (9847/10000) — PASS`.

## CLI reference

```bash
python -m mnist_app.train --epochs 5 --batch-size 128 --lr 1e-3 \
                          --device auto --ckpt checkpoints/mnist_cnn.pt

python -m mnist_app.eval --ckpt checkpoints/mnist_cnn.pt --threshold 0.98

python -m mnist_app.infer path/to/digit.png

python -m mnist_app.app --host 127.0.0.1 --port 7860 [--share]
```

## Notes

- First `data.py` run downloads MNIST (~12 MB) into `./data/`.
- Checkpoints are written to `./checkpoints/mnist_cnn.pt`.
- `gradio==6.14.0` is the pinned version — earlier 4.x pins broke against
  the installed FastAPI/Starlette/huggingface_hub stack.
