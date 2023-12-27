---
title: "Introduction to Deep Learning"
description: "A brief introduction to deep learning without the mathematics: what it is, why it matters, where it is used and the main kinds of neural network behind it."
date: 2019-05-31
tags: ["machine-learning", "deep-learning", "neural-networks"]
ShowToc: false
cover:
  image: "header.webp"
  alt: "A neural network with input, hidden and output layers classifying pictures of a dog and a cat"
  caption: "Open-source licensed image, Source: Google"
  relative: true
---

*Originally published in Towards AI on Medium on 31 May 2019, as Chapter 1 of my Deep Learning Series.*

AI is advancing quickly, and deep learning is one of the main forces behind that progress. As a branch of machine learning, it keeps reshaping the world around us.

Deep learning powers everything from driverless cars to voice recognition. It has become a hot topic in both industry and research, and it touches almost every field connected to machine learning and artificial intelligence (AI). This is the first article in a deep learning series; upcoming articles will explain different deep learning models in detail.

## What is Deep learning?

![AI vs ML vs Deep Learning](ai-ml-dl.webp)

*AI vs ML vs Deep Learning*

Deep learning is a subfield of machine learning built on algorithms inspired by the structure and function of the brain, known as artificial neural networks. In other words, it imitates the way our minds work. Like the nervous system, these algorithms are made of neurons that connect to one another and pass information along. Deep learning belongs to a broader family of machine learning methods that learn representations of data instead of relying on task-specific algorithms. The learning can be supervised, semi-supervised or unsupervised.

![Deep Neural Networks](deep-neural-networks.webp)

*Deep Neural Networks*

Deep learning models are organized in layers, and a typical model has at least three. Each layer receives information from the layer before it and passes its result on to the next.

## Why should one know about Deep learning?

![Deep Learning vs Older Learning Algorithms](dl-vs-older-algorithms.webp)

*Deep Learning vs Older Learning Algorithms*

A major reason for the rise of deep learning is the sheer volume of data we work with today. Deep learning models keep improving as they get more data, whereas traditional machine learning models stop improving after a certain point.

AI and ML will affect nearly every industry, and deep learning plays a big part in that. Whether you are a health professional or a lawyer, there is a chance you could one day be replaced by a highly autonomous robot. The accuracy of deep learning has improved significantly over the years and is still advancing, so understanding how it works benefits all of us.

Deep learning is already used in a wide range of applications, including:

**Self-driving cars:** The self-driving car is the end goal of Advanced Driver Assistance Systems (ADAS): driver assistance developed to the point where there is no longer anyone to assist.

**Visual tasks:** Deep learning solves many of the visual tasks involved, such as recognizing lanes, pedestrians and traffic signals.\
Its importance to autonomous driving shows in the fact that Nvidia keeps long-term partnerships with car manufacturers and builds integrated, real-time operating systems for this purpose.

**Humanoids:** Deep learning is also making interaction between robots and people easier every day. Personal assistants such as Alexa and Siri already listen to our questions and respond intelligently.

**NLP and image processing:** Deep learning is behind the major advances in these fields. Given how fast robotics and deep learning are growing, autonomous robots are not far off. Google Duplex, Google's human-like virtual assistant, is a good example.

**Medical care:** Healthcare is adopting deep learning at a growing rate and using it to solve a variety of problems for patients, hospitals and the industry as a whole.

Research shows that deep neural networks trained on archived scans from millions of patients, collected by health systems, can produce radiology results with high reliability. These advances will soon reshape healthcare, with AI-based expert systems and autonomous robotic surgeons taking on work now done by doctors.

That should give you a sense of how widely deep learning is applied. Unless you plan to move to the woods, you will interact with it in some way sooner or later. Now let's look at how it works.

## Implementation of Deep learning

Deep learning is built on large artificial neural networks (also called neural networks, or NNs), so let's learn more about them.

### What’s an Artificial Neural Network

An artificial neural network is a set of interconnected artificial neurons, or nodes, each of which acts as a unit that processes information.

Like neurons in the human brain, these connected nodes pass information to one another.

The nodes communicate and share information: each one takes an input, performs an operation on it, and passes the result forward.

This operation is carried out by an activation function (a non-linearity), which turns the node's input into an output that other nodes can then use as their input.

![ANN](ann.webp)

*ANN*

Most connections between nodes carry weights, which are adjusted according to how well the network performs. When performance (or accuracy) is high, the weights stay as they are; when it is low, they are updated through a specific calculation.

The leftmost layer of neurons is the input layer, the rightmost is the output layer, and every layer in between is a hidden layer. In short, an artificial neuron receives inputs from other nodes, takes their weighted sum (the transfer function), applies the activation function to it, and passes the result on. A threshold called the bias is added to the weighted sum so that the neuron does not output zero.

![A Neuron](neuron.webp)

*A Neuron*

To learn more about neural networks, see [NEURAL NETWORKS](https://www.doc.ic.ac.uk/~nd/surprise_96/journal/vol4/cs11/report.html) by Christos Stergiou and Dimitrios Siganos.

### How are Neural Networks used for Deep learning

In deep learning, many neural network layers are connected in a feedforward or feedback arrangement so they can pass information to one another.

Feedforward: the simplest type of ANN. Its connections never form a cycle, so it has no loops. Input flows to the output in a single direction through a series of weights. Feedforward networks are widely used in pattern recognition. This arrangement is also described as bottom-up or top-down.

![Feed Forward](feed-forward.webp)

*Feed Forward*

Feedback (or recurrent): connections in a feedback network can run in both directions. The network's output is fed back into it, forming loops that improve performance.

These networks can become very complex, but they are more powerful than feedforward networks. Feedback networks are dynamic and are used for a wide range of problems.

Next, let's look at some specific types of ANN that are widely used in deep learning. Each will get its own detailed article later in the series.

1). Multilayer Perceptrons: the most basic neural networks, built from feedforward layers. They usually use non-linear activation functions (such as tanh or ReLU) and measure the loss with mean squared error (MSE) or log loss. The loss is backpropagated to adjust the weights and make the model more accurate. They often serve as one part of a larger deep learning network.

![Artificial Neural Network](mlp.webp)

*Artificial Neural Network*

2). Convolutional Neural Networks: Convolutional neural networks (ConvNets or CNNs) resemble ordinary neural networks, but their architecture is designed specifically for image input. Unlike a regular neural network, a ConvNet arranges the neurons in each layer in three dimensions: width, height and depth.

![CNN](cnn.webp)

*CNN*

Their multidimensional neuron structure makes them especially well suited to spatial data, object recognition and image analysis. CNNs are one of the main reasons deep learning has become so popular in recent years. Common uses include self-driving cars, drones, computer vision and text analytics.

3). Recurrent Neural Networks: RNNs build on feedforward networks but add recurrent memory loops that take input from previous and/or the same layers. Their connections form a directed graph along a sequence, which lets them model the time dimension and arbitrary sequences of events and inputs.

![RNN](rnn.webp)

*RNN*

Put simply, at any given moment the network keeps a memory of everything up to that point, which lets it predict what comes next. The most common type of RNN is the Long Short-Term Memory (LSTM) network. RNNs are used for tasks such as next-word prediction and learning grammar.

This post gave a short introduction to the vast field of deep learning. I left out the mathematical details of these concepts; each one will be covered in its own detailed article.

Read the next chapter of the Deep Learning Series: [Introduction to Neural Networks and their Key elements](https://medium.com/towards-artificial-intelligence/deep-learning-series-chapter-2-part-a-18f742260e2a).

To see my work you can follow me on [GitHub](https://github.com/irdanish11).
