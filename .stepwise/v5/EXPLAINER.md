# Explainer: mnist-digit-stepwise v5

## What this is

Added [mnist_app/infer.py](mnist_app/infer.py) — single-image inference for
the trained checkpoint. The headline API is:

```python
from mnist_app.infer import predict
digit, confidence, probs = predict("my_digit.png")
```

`predict()` accepts a file path, raw `bytes`, a `numpy.ndarray`, or a
`PIL.Image.Image`, and returns `(digit, confidence, probabilities)` where
`probabilities` is a length-10 list summing to 1.0.

Preprocessing pipeline (`preprocess()`):

1. Convert to grayscale (`L` mode).
2. **Auto-invert** if the mean pixel value is `> 127` — this flips
   typical "black ink on white paper" uploads to MNIST's "white digit on
   black background" convention.
3. Resize to `28×28` (bilinear).
4. Apply the same `ToTensor + Normalize(0.1307, 0.3081)` transform v1 uses
   for training. Same transform = no train/serve skew.

Other niceties:

- `load_model()` caches the loaded model per `(ckpt, device)` so repeated
  `predict()` calls don't re-load weights.
- CLI: `python -m mnist_app.infer path/to/digit.png` prints the predicted
  digit, confidence, and a top-3 ranking.

Smoke-verified on 5 MNIST test samples, each in both orientations:

```
label=7 | mnist-style pred=7 (1.000) | upload-style pred=7 (1.000)
label=2 | mnist-style pred=2 (1.000) | upload-style pred=2 (1.000)
label=1 | mnist-style pred=1 (0.999) | upload-style pred=1 (0.999)
label=9 | mnist-style pred=9 (0.904) | upload-style pred=9 (0.904)
label=4 | mnist-style pred=4 (0.999) | upload-style pred=4 (0.999)
ALL MATCH: True
```

The auto-invert branch produced **identical predictions and confidences**
to the MNIST-native orientation — exactly what we want for real uploads.

## Why now

v4 confirmed the model is accurate on MNIST tensors that the data loader
emits. Real users won't hand us preprocessed tensors — they'll upload a
PNG/JPG. v5 is the small adapter layer between "raw image bytes" and
"the model's expected input distribution". Putting it in its own module
means the upcoming Gradio UI (v6) is just a thin wrapper around
`predict()` with no preprocessing logic of its own.

## How it fits the flowchart node

Flowchart node **V5: "Inference helper — image to predicted digit"**.
The file delivers exactly the `predict(image) -> (digit, confidence)`
contract listed in the plan, plus the auto-invert step explicitly called
out as a v1-stage risk in `PLAN.md`.

## What's next

**v6 — Gradio upload UI** (`mnist_app/app.py`): a Gradio `Interface` whose
input is an image upload widget and whose output is the predicted label
plus a confidence-bar visualization. The handler will be a one-liner that
calls `predict()`.

## What's deliberately omitted

- No bounding-box detection / digit cropping. We trust the user to upload
  one centered digit (which is also MNIST's assumption).
- No multi-digit OCR.
- No data augmentation at inference (no TTA).
- No batched inference helper — Gradio sends one image at a time.
- No image-quality warnings (e.g., "image is mostly empty"). The UI in v6
  can add that later if useful.

## Risks

- **Auto-invert heuristic**: a *thresholding-on-mean* rule can be fooled
  by e.g. a digit drawn on a 50%-gray background. For typical phone-camera
  photos of paper or canvas-drawing UIs, mean-pixel `> 127` is a robust
  signal; if real uploads ever fail, expose `--no-auto-invert` rather than
  changing the heuristic silently.
- **Resize loss**: down-sampling a high-res photo to 28×28 with bilinear
  loses thin strokes. Users should crop tightly around the digit; v6's UI
  copy can hint at this.
- **Module-level transform**: `_TRANSFORM` is built at import time. That's
  intentional (cheap, avoids per-call allocation) and safe because the
  transform has no learnable state.

### Verification you can run

```
# 1. Predict on a saved MNIST sample
python - <<'PY'
from torchvision import datasets
from PIL import ImageOps
from mnist_app.infer import predict
img, label = datasets.MNIST(root="data", train=False, download=False)[0]
img.save("/tmp/d.png"); ImageOps.invert(img).save("/tmp/d_inv.png")
print("mnist-style:", predict("/tmp/d.png"))
print("upload-style:", predict("/tmp/d_inv.png"))
print("label was:", label)
PY
```

Expect both calls to return the same digit (matching `label`) with high
confidence.

---

Please reply with a **one-line summary** covering: what changed, why now, and
how it fits the v5 flowchart node.
