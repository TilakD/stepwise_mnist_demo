# Explainer: mnist-digit-stepwise v6

## What this is

Added [mnist_app/app.py](mnist_app/app.py) — a Gradio upload UI for the MNIST
classifier:

- `gr.Image(type="pil", image_mode="L", sources=["upload"])` as the input
  (forces upload-only, per the v6 plan node and acceptance criteria).
- `gr.Label(num_top_classes=3)` as the output, which renders a labeled
  confidence bar for the top-3 predicted digits.
- Handler `classify(image)` is a one-liner that calls `predict()` from
  [mnist_app/infer.py](mnist_app/infer.py) and returns
  `{ "0": p0, "1": p1, ... }` — exactly the `{label: probability}` shape
  `gr.Label` expects.
- `load_model()` is called at startup to warm the checkpoint cache so the
  first user request isn't slow.
- CLI: `python -m mnist_app.app [--host 127.0.0.1 --port 7860 --share]`.

Verified live: server bound to `http://127.0.0.1:7861`, `curl -sI` returned
`HTTP/1.1 200 OK`.

## Why now

Everything underneath — data, model, training, eval, single-image inference —
is in place and verified. v6 just exposes `predict()` over the smallest
possible HTTP UI. Keeping the UI as a thin shell over `infer.py` means there
is no business logic in the app file: any future UI swap (Streamlit, Flask,
Hugging Face Space) only has to re-implement the `classify()` adapter.

## How it fits the flowchart node

Flowchart node **V6: "Gradio upload UI wired to inference"**. The file
delivers exactly the `gr.Interface(image -> label)` wiring described in the
plan, and nothing else.

## What's next

**v7 — Polish**: README quickstart, a tiny `pytest` smoke test for `predict()`
that asserts ≥ N/M correct predictions on a handful of MNIST samples, and
optionally surface the top-3 explicitly in the UI copy. v6's `gr.Label`
already shows top-3 as a visual confidence bar.

## What's deliberately omitted

- No drawing canvas (per the original acceptance criteria — upload only).
- No examples gallery in the UI.
- No `share=True` by default. Use `--share` to enable a Gradio tunnel link.
- No authentication, rate limiting, or upload size cap beyond Gradio's
  defaults.

## Risks

- **Dependency drift**: gradio's API churns between minor versions. The
  initial pin `gradio==4.36.1` failed on import (`huggingface_hub`
  incompatibility) and on first request (`Jinja2` and gradio_client schema
  bugs). Settled on **`gradio==6.14.0`** (the only stable combination that
  worked end-to-end against the already-installed FastAPI/Starlette). One
  small API rename was needed: `allow_flagging="never"` →
  `flagging_mode="never"`. `requirements.txt` reflects the working pin.
- **Localhost only**: launches on `127.0.0.1`. Use `--host 0.0.0.0` to
  expose on a LAN, or `--share` for a temporary public Gradio tunnel.
- The handler runs synchronously on the request thread. MNIST inference is
  ~ms on GPU/CPU, so this is fine for a demo.

### Verification you can run

```
python -m mnist_app.app --port 7861
# in another shell:
curl -sI http://127.0.0.1:7861     # expect HTTP/1.1 200 OK
# or open the URL in a browser and upload a digit PNG/JPG.
```

---

Please reply with a **one-line summary** covering: what changed, why now, and
how it fits the v6 flowchart node.
