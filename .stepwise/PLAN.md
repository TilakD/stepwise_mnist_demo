# StepWise Plan: mnist-digit-stepwise

Generated: 2026-05-08

## Task Mode

`greenfield`

## Discovery Summary

- Goal: MNIST handwritten digit classifier with an upload UI (user uploads an image, sees predicted digit + confidence).
- Stack: **PyTorch** for the model, **Gradio** for the upload UI.
- Model: small **CNN trained from scratch** on MNIST inside this repo (reproducible, CPU-friendly).
- Acceptance for the final version: local app accepts PNG/JPG upload of a handwritten digit, displays predicted class 0-9 with confidence, and the trained model reaches **>= 98% test accuracy** on MNIST.
- Constraints: progress bar (tqdm) required in any script; CPU must be sufficient; keep increments small per StepWise (`max_versions = 8`, `atomic_bundle_max = 3`).

## Flowchart

```mermaid
flowchart TD
    A[Understand request] --> V1[v1: Project skeleton + data loader]
    V1 --> V2[v2: CNN model module]
    V2 --> V3[v3: Training script with tqdm + checkpoint]
    V3 --> V4[v4: Evaluation script - reach >=98% test acc]
    V4 --> V5[v5: Inference helper - image to predicted digit]
    V5 --> V6[v6: Gradio upload UI wired to inference]
    V6 --> V7[v7: Polish - confidence display, README, smoke test]
    V7 --> DONE[Done]
```

## Versions

| Version | Title | Flowchart node | Scope | Status | Atomic bundle |
| ------- | ----- | -------------- | ----- | ------ | ------------- |
| v1 | Project skeleton + data loader | V1 | `pyproject`/`requirements.txt`, package layout (`src/mnist_app/`), `data.py` that downloads MNIST via `torchvision` and exposes train/test `DataLoader`s; runnable `python -m mnist_app.data` smoke check | done | no |
| v2 | CNN model module | V2 | `model.py` with a small Conv-Conv-FC CNN (`nn.Module`), parameter count printout, forward-pass shape check | done | no |
| v3 | Training script with tqdm + checkpoint | V3 | `train.py`: optimizer, loss, epoch loop with tqdm progress bar, saves `checkpoints/mnist_cnn.pt` | done | no |
| v4 | Evaluation script | V4 | `eval.py`: loads checkpoint, computes test accuracy with tqdm; tune epochs/LR until >=98% | done | no |
| v5 | Inference helper | V5 | `infer.py`: `predict(image) -> (digit, confidence)`; handles PNG/JPG, grayscale conversion, resize to 28x28, MNIST normalization, invert-if-needed | done | no |
| v6 | Gradio upload UI | V6 | `app.py`: Gradio `Interface` with image upload input and label output; `python -m mnist_app.app` launches local server | done | no |
| v7 | Polish | V7 | Confidence bar in UI, top-3 predictions, `README.md` quickstart, tiny pytest smoke test for `predict()` | done | no |

## Alignment Checklist

- [x] Flowchart approved.
- [x] Version split approved (7 versions, within `max_versions = 8`).
- [x] Risks acknowledged.

## Risks

- **Preprocessing mismatch**: user-uploaded digits often have white background + black ink, while MNIST is black bg + white ink. v5 must detect and invert; otherwise accuracy on real uploads will look poor despite high test accuracy.
- **Accuracy target**: 98% is comfortable for a small CNN but may need 5-10 epochs; v3/v4 may iterate.
- **Dataset download**: first run requires internet to fetch MNIST via `torchvision.datasets.MNIST`.
- **Gradio version drift**: pin a known-good Gradio version in v1 requirements.

## Deliberately Omitted

- Drawing canvas input (upload only, per acceptance).
- GPU/training acceleration, mixed precision, LR schedulers beyond basics.
- Model export (ONNX), Dockerfile, deployment.
- Data augmentation beyond what's needed to hit 98%.
- Authentication, multi-user, or persistence of uploads.
