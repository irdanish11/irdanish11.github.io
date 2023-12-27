---
title: "Introduction to Neural Networks and Their Key Elements (Part-A)"
description: "How artificial neurons relate to biological ones, what problems neural networks solve, and the three building blocks of a basic network: units, weights and biases."
date: 2019-06-18
tags: ["machine-learning", "deep-learning", "neural-networks"]
ShowToc: false
cover:
  image: "header.webp"
  alt: "A biological neuron linked through an AI chip to a small artificial neural network, with the words Artificial Neural Network"
  caption: "From human neuron to an artificial neural network"
  relative: true
---

*Originally published in Towards AI on Medium on 18 June 2019, as Chapter 2 (Part A) of my Deep Learning Series.*

In my [previous story (Deep Learning Series Ch:1)](https://medium.com/towards-artificial-intelligence/deep-learning-series-chapter-1-introduction-to-deep-learning-d790feb974e2), I covered deep learning and gave a first look at neural networks. In this story we'll explore neural networks in more depth. Let's begin.

To understand neural networks (NNs), we first need a quick look at how biological neurons, the neurons in the human brain, are built and how they work, because NNs try to imitate the way the brain works.

![Naive comparison of biological or human neuron with artificial neuron](neuron-comparison.webp)

*Naive comparison of biological or human neuron with artificial neuron*

A neuron has a cell body, an axon, dendrites and axon terminals. The cell body holds the nucleus. The axon grows out of the cell body and usually splits into many smaller branches before ending at the nerve terminals. Dendrites also extend from the cell body and receive messages from other neurons. Synapses are the points where one neuron communicates with another; the dendrites are covered in synapses formed by the axon endings of other neurons. Neurons connect to one another and to tissues without actually touching: they leave tiny gaps called synapses. These gaps can be chemical or electrical, and they carry the signal from one neuron to the next.

That introduction should be enough to relate a human neuron to an artificial one. Now it's time to talk about artificial neural networks and artificial neurons.

Neural networks are a family of algorithms, loosely modeled on the human brain, that are designed to recognize patterns. They interpret sensory data through a kind of machine perception, labeling or clustering raw input. The patterns they recognize are numerical and held in vectors, so all real-world data, whether images, sound, text or time series, has to be translated into that form.

Neural networks help us cluster and classify. Think of them as a clustering and classification layer on top of the data you store and manage. They group unlabeled data by the similarities between example inputs, and they classify data when they have a labeled dataset to train on. (Neural networks can also extract features that other algorithms then use for clustering and classification, so deep neural networks can be seen as components of larger machine learning applications that involve reinforcement learning, classification and regression.)

What kinds of problems does deep learning solve, and more importantly, can it solve yours? To find out, ask yourself a few questions:

Which outcomes do I care about? Those outcomes are labels that can be applied to data: for example, spam or not spam in an email filter, good actor or bad actor in fraud detection, and angry or happy customer in customer relationship management.

Do I have data to go with those labels? In other words, can I find labeled data, or build a labeled dataset where spam is marked as spam, to teach an algorithm the correlation between labels and inputs?

For example, consider the following scenario:

Deep learning maps inputs to outputs by finding correlations. It is called a “universal approximator” because it can learn to approximate an unknown function `f(x) = y` between any input `x` and any output `y`, as long as the two are related at all (through correlation or causation, for example). While learning, a neural network searches for the right `f`, the correct way to transform `x` into `y`, whether that is `f(x) = 3x + 12` or `f(x) = 9x - 0.1`.

Next, we'll look at the architecture and some key elements of a neural network. We will go over:

1. Structure of simple Neural Network
2. Units/Neurons
3. Weights/Parameters/Connections
4. Biases
5. Hyper-Parameters
6. Activation Functions
7. Layers
8. Learning Process of a Neural Network/Feed Forward Propagation
9. Cost/Loss Function
10. Gradient Descent
11. Back Propagation

## Structure of simple Neural Network:

A useful way to think of an NN is as a composite function: you give it an input and it returns an output. The architecture of a basic NN is made of three parts:

- Units/Neurons
- Weights/Parameters/Connections
- Biases

These three parts are all you need to build the bare-bones architecture of an NN. Think of them as the bricks of a building: you arrange the bricks according to how you want the building to work, and vice versa. The cement can be thought of as the weights. However strong your weights are, the building will collapse if you don't have enough bricks for the problem at hand. Still, you can first get the building working with minimal accuracy (using as few bricks as possible) and then build on that architecture step by step to solve the problem.

## Units/Neurons:

Units are the least important of the three parts of an NN's architecture. They are functions that hold weights and biases and wait for data to arrive. Once the data comes in, they perform some computations and then, in most cases, apply an activation function to keep the result within a range.

![Unit / neuron](unit.webp)

Picture a unit as a box that holds the weights and the biases and is open at both ends. Data goes in one end and the modified data comes out the other. As data enters, the box multiplies it by the weights and then adds a bias to the result. That is a single unit, which can also be thought of as a function. The function looks like this, which is the template for a straight line:

![An example of linear regression](linear-regression.webp)

*An example of linear regression*

Now imagine having several of these units. You would compute multiple outputs for the same data point (input). These outputs are then passed to another unit, which computes the final output of the neural network.

## Weights/Parameters/Connections

Weights are the most important part of an NN. Together with the biases, they are the numbers the network has to learn in order to generalize to a problem. That is all you need to know for now.

![Weights](weights.webp)

## Biases:

Biases are what the NN “thinks” it should add after multiplying the data by the weights. These guesses start out wrong, of course, but the network learns the optimal biases as well.

![Biases](biases.webp)

That's enough for this story. The [next story](https://medium.com/towards-artificial-intelligence/introduction-to-neural-networks-and-their-key-elements-part-b-hyper-parameters-71f50958b7fc) covers the remaining elements of neural networks, such as [Hyper-Parameters and Activation Functions.](https://medium.com/towards-artificial-intelligence/introduction-to-neural-networks-and-their-key-elements-part-b-hyper-parameters-71f50958b7fc)

To see my work you can follow me on [GitHub](https://github.com/irdanish11).
