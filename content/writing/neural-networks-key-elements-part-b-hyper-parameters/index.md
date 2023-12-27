---
title: "Introduction to Neural Networks and Their Key Elements (Part-B) — Hyper-Parameters"
description: "Parameters versus hyperparameters, and the ones that matter most when training a neural network: epochs, batch size, learning rate and its decay, momentum and weight initialization."
date: 2019-09-09
tags: ["machine-learning", "deep-learning", "neural-networks", "hyperparameters"]
ShowToc: false
cover:
  image: "header.webp"
  alt: "A human brain drawn as glowing blue circuit-board lines on a dark background"
  relative: true
---

*Originally published in Towards AI on Medium on 9 September 2019, as Chapter 2 (Part B) of my Deep Learning Series.*

In the [previous story (part A)](https://medium.com/towards-artificial-intelligence/deep-learning-series-chapter-2-part-a-18f742260e2a), we covered the structure of a neural network and its three main building blocks. This story walks through the elements that make neural networks so powerful and set them apart from other machine learning algorithms.

Last time we looked at units/neurons, weights/parameters and biases. Today's topic is hyper-parameters.

## Hyper-Parameters & Parameters:

Hyper-parameters are values you have to set by hand. If you picture an NN as a machine, its hyper-parameters are the knobs that change how the machine behaves. A hyper-parameter is a value your model needs but that we usually know very little about in advance. These values are mostly found through trial and error; there is no one-size-fits-all setting.

![Parameters & Hyperparameteres](parameters-hyperparameters.webp)

*Parameters & Hyperparameteres*

Until now, to keep things simple, we haven't explicitly separated parameters from hyperparameters, so let's look at the difference. In general, a parameter is a configuration variable internal to the model whose value can be estimated from the data.

A hyperparameter, by contrast, is a configuration variable external to the model whose value generally cannot be estimated from the data; the programmer sets it to tune the learning algorithm. Finding the best values takes a lot of experience and intuition, and they must be set before training starts so that the model trains better and faster.

We won't cover every hyperparameter in detail, but several deserve a brief mention, both at the level of the network's structure and topology (number of layers, number of neurons, their activation functions, and so on) and at the level of the learning algorithm (learning rate, momentum, epochs, batch size, and so on). Here are some of them:

1. Epochs
2. Batch Size
3. Learning Rate
4. Learning Rate Decay
5. Momentum
6. Initialization of parameter weights

## Epochs:

The number of epochs is how many times the entire training set passes through the neural network during training. A good rule of thumb is to keep increasing the number of epochs until accuracy on the validation data starts to drop while accuracy on the training data keeps rising; that is the point where the model may be starting to overfit.

## Batch Size:

As mentioned earlier, the training data can be split into mini-batches that are passed through the network one at a time. In TensorFlow, the batch size is the argument that sets how large these batches are when the training method (the function you use to train your NN) updates the gradient in each iteration. The best size depends on many factors, including how much memory the computer doing the calculations has.

## Learning Rate:

A gradient vector has both a direction and a magnitude. Gradient descent algorithms multiply the gradient's magnitude by a scalar called the learning rate (sometimes also called the step size) to decide where the next point will be.

![Big vs Small Learning Rate](learning-rate.webp)

*Big vs Small Learning Rate*

The right value for this hyperparameter depends heavily on the problem. In general, if it is too large, the algorithm takes huge steps, which can help it learn faster.

## Learning Rate Decay:

In general, though, the best learning rate is one that shrinks as the model gets closer to a solution. To get this effect there is another hyperparameter, the learning rate decay, which lowers the learning rate as the epochs go by. Learning moves quickly at the start with larger learning rates, and as training progresses the adjustments get smaller and smaller, helping training converge to the minimum of the loss function.

## Momentum:

In real, more complex cases, the loss function may have several local minima, like the one in the following figure:

![Cost Function with multiple minimums.](multiple-minima.webp)

*Cost Function with multiple minimums.*

Here the optimizer can easily get stuck in a local minimum, and the algorithm may conclude that it has reached the global minimum, giving suboptimal results. This happens because once we are stuck the gradient is zero, so strictly following the gradient can no longer get us out of the local minimum.

![Local vs Global Minima](local-global-minima.webp)

*Local vs Global Minima*

One fix is to restart the process from several random starting points, which raises the chance of reaching the global minimum.

Another, more common solution uses the momentum hyperparameter. Intuitively, each step forward takes a weighted average of the previous steps, gaining a bit of impetus to roll over the “bumps” instead of getting stuck in local minima. If the average of the previous steps was better, it may let us make the jump.

A plain average, however, turned out to be too drastic, because the gradients from much earlier steps may matter far less than the one from the step just before. That is why the previous gradients are weighted instead, and momentum is a constant between 0 and 1 used for this weighting. Algorithms that use momentum have been shown to work better in practice.

One variant is Nesterov momentum, a slightly different version of the momentum update that has recently gained popularity. It essentially slows the gradient down as it nears the solution.

## Initialization of parameter weights:

Weight initialization is not strictly a hyperparameter, but it matters as much as any of them, so it gets a short paragraph here. Weights should be initialized with small random values to break the symmetry between neurons. If two neurons start with exactly the same weights, they always receive the same gradient, so they keep the same values in later iterations and cannot learn different features.

Initializing the parameters randomly from a standard normal distribution is valid, but it can lead to vanishing gradients (the gradient values become so small that the model stops learning or learns very slowly) or exploding gradients (the algorithm gives the weights an excessively high importance).

That's all for today's post. [In the next story](https://medium.com/towards-artificial-intelligence/introduction-to-neural-networks-and-their-key-elements-part-c-activation-functions-layers-ea8c915a9d9), we'll take a deep look at [Activation Functions](https://medium.com/towards-artificial-intelligence/introduction-to-neural-networks-and-their-key-elements-part-c-activation-functions-layers-ea8c915a9d9) and their role in a deep neural network. Until then, enjoy deep learning!

To see my work you can follow me on [GitHub](https://github.com/irdanish11).
