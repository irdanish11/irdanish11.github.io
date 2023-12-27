---
title: "An Introduction to Dropout for Regularizing Deep Neural Networks"
description: "Why switching off random neurons during training stops a network from memorising its data: the intuition, the arithmetic of inverted dropout, how to use it in Keras and the settings that work in practice."
date: 2019-09-13
tags: ["machine-learning", "deep-learning", "regularization", "dropout", "keras"]
ShowToc: false
cover:
  image: "header.webp"
  alt: "A fully connected neural network next to the same network after dropout, with crossed-out units and their connections removed"
  caption: "Figure from Srivastava et al., Dropout: A Simple Way to Prevent Neural Networks from Overfitting (2014)"
  relative: true
---

*Originally published in Towards AI on Medium on 13 September 2019.*

If you have trained a neural network on a small dataset, you have probably seen this: training accuracy keeps climbing, validation accuracy stalls, and then it starts to fall. The network has stopped learning the problem and started memorising the examples, noise included. That is overfitting, and the bigger the network compared with the data, the faster it happens.

Dropout is one of the simplest ways to fight it. It costs almost nothing to add, it is one line in most frameworks, and it works on nearly every kind of network. In this post I want to explain why it works, what it actually does to the numbers, and how to use it without guessing.

## The idea: never let a neuron count on its neighbours

During training, dropout switches off a random subset of neurons at every step. A switched-off neuron outputs zero for that step, so nothing downstream can use it, and it gets no weight update from that batch. On the next step a different random subset is switched off.

![Dropout illustration](dropout.webp)

Why would breaking your own network help? Think of a team where any member might be absent on a given day. Nobody can build their work around one particular colleague always being there, so everyone has to be useful on their own. Without dropout, neurons can do the opposite: a few of them learn to fix each other's mistakes in very specific ways, and those fragile partnerships fit the training data and nothing else. The paper that introduced dropout calls this *co-adaptation*. Random absences make it impossible.

There is a second way to look at it. Every random mask gives you a slightly different, thinner network, and all of them share the same weights. Training with dropout is like training a huge number of these thinned networks at once, each on a few batches. At test time you use the full network, which behaves roughly like the average of all of them. Averaging many models is a well known way to reduce overfitting; dropout gets most of the benefit while training only one.

## What it does to the numbers

Say a layer keeps each neuron with probability `p` (so it drops a fraction `1 - p`). If a neuron's output is normally around 1.0, then during training it is 1.0 with probability `p` and 0 otherwise, so its average contribution is only `p`. At test time nothing is dropped, so every neuron contributes its full value and the next layer suddenly receives larger inputs than it ever saw during training.

There are two ways to fix that mismatch:

1. Train normally, then multiply the weights by `p` at test time. This is how the original paper describes it.
2. Divide the surviving outputs by `p` during training, so their average already matches what the next layer will see at test time. Then you leave the network alone at inference.

The second option, usually called *inverted dropout*, is what Keras and PyTorch do, because it keeps inference code free of special cases. In NumPy it is only a few lines:

```python
import numpy as np

def dropout(activations, keep_prob=0.8, training=True):
    if not training:
        return activations                      # inference: use every neuron as is
    mask = np.random.rand(*activations.shape) < keep_prob
    return activations * mask / keep_prob       # drop, then scale the survivors up
```

One thing that trips people up: papers usually talk about the probability of *keeping* a unit, while Keras's `Dropout(rate)` takes the fraction to *drop*. `Dropout(0.2)` keeps 80% of the units. Always check which convention a library uses.

## Using it in Keras

In Keras you add a `Dropout` layer after the layer whose outputs you want to thin out:

```python
import tensorflow as tf
from tensorflow.keras import layers

model = tf.keras.Sequential([
    layers.Dropout(0.2, input_shape=(784,)),   # light dropout on the inputs
    layers.Dense(512, activation="relu"),
    layers.Dropout(0.5),
    layers.Dense(512, activation="relu"),
    layers.Dropout(0.5),
    layers.Dense(10, activation="softmax"),    # no dropout after the output layer
])
model.compile(optimizer="adam",
              loss="sparse_categorical_crossentropy",
              metrics=["accuracy"])
```

You don't have to switch it off yourself. `fit` runs the model in training mode, so units are dropped; `evaluate` and `predict` run it in inference mode, so they are not. If you call the model directly, `model(x, training=True)` gives you the training behaviour.

For recurrent layers, don't put a `Dropout` layer between time steps. `LSTM` and `GRU` have their own arguments: `dropout` for the inputs and `recurrent_dropout` for the connections from one time step to the next, and the two often work best at different values.

## Settings that work in practice

These are the rules of thumb I start with, before tuning anything:

- **Rates.** Drop about half the units in hidden layers (`Dropout(0.5)`) and far fewer on the inputs (`Dropout(0.1)` to `Dropout(0.2)`). The paper's experiments found keeping around 50% of hidden units close to optimal for many networks, and keeping 80% or more of the inputs.
- **Make the network wider.** Dropout removes capacity during training, so a layer that was just big enough without dropout will be too small with it. A rough rule from the paper: if a layer needs `n` units without dropout, give it about `n / p` units with it. At `p = 0.5`, a 100-unit layer becomes 200.
- **Train for longer.** Each step only updates part of the network, so training is noisier and takes more epochs to converge. Watch the validation curve rather than a fixed epoch count.
- **Cap the weights.** With dropout, weights tend to grow to make up for the missing units, which can make training unstable. A max-norm constraint keeps each unit's incoming weights below a limit; values of 3 to 4 are typical. In Keras that is `kernel_constraint=tf.keras.constraints.MaxNorm(3)` on the `Dense` layer.
- **Expect less from it on big datasets.** Dropout helps most when data is scarce compared with the size of the model. With a lot of data, overfitting is less of a problem and the extra training time may not pay off.
- **Measure, don't guess.** If the defaults don't help, try a handful of rates on a validation set, for example 0.1 to 0.6 in hidden layers. How much the results move also tells you how sensitive your model is.

## Where it came from

Dropout was introduced by Geoffrey Hinton and colleagues in 2012 in [Improving neural networks by preventing co-adaptation of feature detectors](https://arxiv.org/abs/1207.0580), and described in full by Nitish Srivastava and colleagues in [Dropout: A Simple Way to Prevent Neural Networks from Overfitting](http://jmlr.org/papers/v15/srivastava14a.html) (JMLR, 2014). The second paper is very readable and has the experiments behind most of the numbers above. Dropout was also part of AlexNet, the network in [ImageNet Classification with Deep Convolutional Neural Networks](http://papers.nips.cc/paper/4824-imagenet-classification-with-deep-convolutional-neural-networks) (2012), where the authors report that without it the network overfit badly.

## Summary

- Dropout switches off random neurons at every training step, so no neuron can rely on specific others, and the network learns features that hold up on new data.
- You can think of it as training many thinned networks that share weights, then averaging them at test time.
- Modern libraries use inverted dropout: survivors are scaled up during training, so inference needs no changes.
- Start with 0.5 on hidden layers and 0.1 to 0.2 on inputs, make layers wider, train longer and consider a max-norm constraint.

To see my work you can follow me on [GitHub](https://github.com/irdanish11).
