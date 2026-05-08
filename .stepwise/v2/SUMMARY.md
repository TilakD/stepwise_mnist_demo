# Summary: v2

> so, model.py is all about the deep learning cnn model arch, it has convolution, pooling, dropout and fully connected layer at the end where image of size 32x32 gets into a 128 size single dim array. This gets to number of classes, mnist has 10 classes - numbers from 0 to 9.

Note: MNIST images are **28×28** (not 32×32). After one 2×2 max-pool the feature map is 14×14, so the flatten is `64·14·14 = 12544 → 128 → 10`.

Gate decision: **accepted** (2026-05-08).
