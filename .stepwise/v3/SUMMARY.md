# Summary: v3

> you added a train.py, where it takes in parameters like number of epochs, batch size, learning rate etc and kickstarts the training. there is also a function which picks gpu if available, else pivots to cpu. There is a function where you train for one epoch as well. overall this is a model training code. Based on a test training run, you achieved 98% accuracy.

Note: the 98.47% in the smoke run is a side effect of training; **v4** is the dedicated evaluation step that will formally load the checkpoint and report test accuracy against the >=98% acceptance criterion.

Gate decision: **accepted** (2026-05-08).
