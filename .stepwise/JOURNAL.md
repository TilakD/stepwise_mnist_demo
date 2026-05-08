# StepWise Journal: mnist-digit-stepwise

Generated: 2026-05-08

Append decisions in chronological order.

## Entries

- 2026-05-08: StepWise initialized.
- 2026-05-08: PLAN.md written (greenfield, 7 versions, PyTorch + Gradio, target >=98% test acc). Approved by developer.
- 2026-05-08: v1 built — `mnist_app/` package, `requirements.txt`, `mnist_app/data.py` with `get_dataloaders()` + tqdm smoke check. `python -m mnist_app.data` ran successfully (60k/10k samples, batch shape (N,1,28,28)). Minor deviation from plan: package placed at top-level `mnist_app/` instead of `src/mnist_app/` to avoid needing an editable install.
- 2026-05-08: v1 gate **accepted** — developer summary correctly identified data folder, `mnist_app/data.py`, PyTorch DataLoaders, and the foundational role for batching/training.
- 2026-05-08: v2 built — `mnist_app/model.py` with `MnistCNN` (Conv32→Conv64→Pool→Dropout→FC128→Dropout→FC10, 1,625,866 params). Smoke check confirmed forward pass `(4,1,28,28) -> (4,10)`.
- 2026-05-08: v2 gate **accepted** — developer summary correctly described conv/pool/dropout/FC arch and 10-class output. Minor factual note: MNIST is 28x28 (not 32x32); flatten is 64·14·14.
- 2026-05-08: v3 built — `mnist_app/train.py` with Adam + CrossEntropyLoss, tqdm-instrumented train/eval loop, best-checkpoint save to `checkpoints/mnist_cnn.pt`. Smoke run (1 epoch, CUDA) reached test acc 0.9847. Awaiting developer summary.
- 2026-05-08: v3 gate **accepted** — developer summary correctly described CLI args, device picker, per-epoch train function, and noted the 98% smoke result.
- 2026-05-08: v4 built — `mnist_app/eval.py` loads checkpoint and runs formal test-set evaluation with tqdm; exits 0/1 against `--threshold` (default 0.98). Run on v3 checkpoint: 9847/10000 = 0.9847, PASS. Awaiting developer summary.
- 2026-05-08: v4 gate **accepted** — developer summary correctly identified checkpoint loading, test-set validation, and acceptance threshold.
- 2026-05-08: v5 built — `mnist_app/infer.py` with `predict(image) -> (digit, confidence, probs)`. Accepts path/bytes/PIL/ndarray, auto-inverts upload-style images, reuses MNIST normalization. Smoke check on 5 samples × both orientations: all correct, identical confidences MNIST-style vs inverted. Awaiting developer summary.
- 2026-05-08: v5 gate **accepted** — developer summary correctly identified checkpoint load, single-image inference, and confidence output.
- 2026-05-08: v6 built — `mnist_app/app.py` Gradio UI wiring upload `gr.Image` → `gr.Label` via `predict()`. Dependency churn: original `gradio==4.36.1` pin failed on huggingface_hub import + Jinja2/gradio_client request bugs. Settled on `gradio==6.14.0` with `flagging_mode` API rename. Verified: server returns `HTTP/1.1 200 OK` on `http://127.0.0.1:7861`. Awaiting developer summary.
- 2026-05-08: v6 gate **accepted** — developer summary correctly identified Gradio app, local browser upload, backend inference, and result visualization.
- 2026-05-08: v7 built — `README.md` quickstart + project layout + CLI reference; `tests/test_infer.py` + `tests/conftest.py` smoke test asserting >=7/8 correct in native + inverted orientations with avg confidence >=0.80. `pytest -q` → 2 passed in 3.57s. Awaiting developer summary.
- 2026-05-08: v7 gate **accepted** — developer summary correctly identified README content (install/run/structure) and addition of tests.
- 2026-05-08: **PROJECT COMPLETE.** All 7 planned versions built and gated. Acceptance criteria met: test acc 0.9847 (>=0.98), local Gradio upload UI returning digit + confidence, pytest smoke tests passing on native + inverted images.
