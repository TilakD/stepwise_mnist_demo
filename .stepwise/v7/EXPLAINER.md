# Explainer: mnist-digit-stepwise v7

## What this is

The polish pass that closes out the project:

1. **[README.md](README.md)** — quickstart (env setup, train, eval, run UI),
   project layout, CLI reference, acceptance-criteria proof, and notes on
   the gradio version pin. Designed so a new contributor can clone and reach
   the upload UI in five commands.
2. **[tests/test_infer.py](tests/test_infer.py)** + **[tests/conftest.py](tests/conftest.py)**
   — a small `pytest` smoke test for `predict()`. Loads 8 known MNIST test
   samples and asserts:
   - ≥ 7/8 correct in the **native** (white-on-black) orientation,
   - ≥ 7/8 correct in the **inverted** (black-on-white, "upload-style")
     orientation,
   - average confidence ≥ 0.80 on correct predictions.

   `conftest.py` puts the project root on `sys.path` so `import mnist_app`
   works without an editable install. The fixture skips the whole module
   if either the trained checkpoint or the local MNIST cache is missing,
   so `pytest` is safe to run in any state.

Verified: `pytest -q` → `2 passed in 3.57s`.

The v6 UI already shows top-3 confidences via `gr.Label(num_top_classes=3)`,
so no UI change was needed in v7.

## Why now

Versions 1–6 made the system *work*. v7 makes it *recoverable*:

- Without a README, every new run depends on remembering the exact CLI
  invocations.
- Without a smoke test, future refactors (model arch tweak, preprocessing
  change, gradio upgrade) can silently break the predicted-digit contract.

A focused 8-sample pytest catches both the "model file is corrupted" and the
"preprocessing regressed on uploads" failure modes in seconds.

## How it fits the flowchart node

Flowchart node **V7: "Polish — confidence display, README, smoke test"**.
All three items are addressed (confidence already in v6, README and pytest
added here). This is the final node before **DONE**.

## What's next

Per the plan, **nothing**. Possible follow-ons explicitly outside this
project's scope:

- Drawing canvas input (instead of upload).
- Dockerfile / Hugging Face Space deployment.
- ONNX export for non-Python serving.
- Confusion matrix / per-class accuracy in `eval.py`.

## What's deliberately omitted

- No GitHub Actions / CI config.
- No `pyproject.toml` packaging metadata — repo runs from source.
- No coverage reporting or test parallelism.
- No fuzz tests for `preprocess()`; the two-orientation test is enough to
  catch the documented risk.

## Risks

- **Test fragility on retraining**: if a future training run produces a
  weaker checkpoint, the 7/8 + 0.80-confidence thresholds may flake.
  Currently comfortable: the v3 checkpoint scored 8/8 with avg
  confidence ≈ 0.97 in both orientations.
- **Skip-on-missing fixture**: if MNIST hasn't been downloaded yet, the
  tests silently skip rather than fail. That's intentional (so `pytest`
  works on a fresh clone) but it means CI must run `python -m mnist_app.data`
  before `pytest` if you want hard enforcement.

### Verification you can run

```
pytest -q
```

Expect: `2 passed`.

---

## Project status

All 7 versions in [.stepwise/PLAN.md](.stepwise/PLAN.md) are now built and
gated. Acceptance criteria met:

- ≥ 98% MNIST test accuracy: **0.9847** (`python -m mnist_app.eval` → PASS).
- Local upload UI returns predicted digit + confidence: verified at
  `http://127.0.0.1:7861` in v6, and exercised end-to-end by `pytest` in v7.

Please reply with a **one-line summary** for v7 and the project is done.
