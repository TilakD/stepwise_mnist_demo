"""Gradio upload UI for the MNIST digit classifier.

Run:

    python -m mnist_app.app

Then open the printed local URL (default http://127.0.0.1:7860) and upload
a PNG/JPG of a single handwritten digit.
"""

from __future__ import annotations

import argparse

import gradio as gr
import numpy as np
from PIL import Image

from mnist_app.infer import load_model, predict
from mnist_app.model import NUM_CLASSES


def classify(image: Image.Image | np.ndarray | None) -> dict[str, float]:
    """Gradio handler: image -> {label: probability} for the Label component."""
    if image is None:
        return {}
    _, _, probs = predict(image)
    return {str(d): float(p) for d, p in enumerate(probs)}


def build_interface() -> gr.Interface:
    return gr.Interface(
        fn=classify,
        inputs=gr.Image(
            type="pil",
            image_mode="L",
            label="Upload a handwritten digit (PNG/JPG)",
            sources=["upload"],
        ),
        outputs=gr.Label(num_top_classes=3, label="Prediction"),
        title="MNIST Digit Classifier",
        description=(
            "Upload an image of a single handwritten digit (0-9). "
            "Black ink on white paper works — the app auto-inverts to match MNIST."
        ),
        flagging_mode="never",
    )


def main() -> None:
    p = argparse.ArgumentParser(description="Launch the MNIST Gradio app.")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=7860)
    p.add_argument("--share", action="store_true", help="Create a public Gradio share link.")
    args = p.parse_args()

    # Warm the model so the first request isn't slow.
    load_model()

    demo = build_interface()
    demo.launch(server_name=args.host, server_port=args.port, share=args.share)


if __name__ == "__main__":
    main()
