---
title: "A Brief Summary of the Math Behind RNN (Recurrent Neural Networks)"
description: "An intuition for how recurrent neural networks work: why order matters, the many-to-one setup, the hidden-state equations and backpropagation through time."
date: 2019-05-22
tags: ["machine-learning", "deep-learning", "rnn", "mathematics"]
ShowToc: false
cover:
  image: "header.webp"
  alt: "A feedforward network unrolled across time steps t1 to t, next to a recurrent network in which each time step's hidden unit feeds the next"
  relative: true
---

*Originally published in Towards AI on Medium on 22 May 2019.*

Machine learning, deep learning and artificial neural networks are generating a lot of buzz right now. Many programmers are keen to use the fancy frameworks but have little interest in what actually happens under the hood. So today we'll look at recurrent neural networks and the basic math behind them, the math that lets them do things other neural networks can only dream of.

![RNN (Recurrent Neural Networks)](rnn-animation.webp)

*RNN (Recurrent Neural Networks)*

This post aims to build an intuition for how recurrent neural networks work and how they are structured.

A neural network usually takes an independent variable X (or a set of independent variables) and a dependent variable y, and learns the mapping between them; this is called training. Once training is done, we give it a new independent variable and it predicts the dependent variable.

**But what if the order of the data matters? What if the order of all the independent variables matters?**

Let me show you visually.

![Ants illustration](ants-1.webp)

Think of each ant as an independent variable. If one ant wanders off in a different direction, it doesn't affect the other ants, right? But what if the order of the ants matters?

![Ants illustration](ants-2.webp)

Then, if one ant goes missing or breaks away from the group, it affects all the ants that follow.

![Ants illustration](ants-3.webp)

So which kinds of data in machine learning depend on order?

1. Natural language data, where the order of words matters
2. Speech data
3. Time series data
4. Video/Music Sequences data
5. Stock markets data

etc….

So how do RNNs handle data where the whole order matters? *Let's use natural text data as an example to explain RNNs.*

Say I am running sentiment analysis on user reviews of a movie:

*“This movie is good”* → Positive\
*“This movie is bad”* → negative

We can classify these with a simple “bag of words” model and predict positive or negative. But wait…

What if the review is *“This movie is not good”*?

The BOW model might call this positive, but it isn't.

An RNN understands the sentence and predicts that it is negative.

## How??????

First, let's agree that the order of the text matters here. Cool? Okay.

RNNs come in the following forms:

1\. One to Many

The RNN takes a single input, say an image, and generates a sequence of words.

![One to Many](one-to-many.webp)

2\. Many to One

The RNN takes a sequence of words as input and produces a single output.

![Many to One](many-to-one.webp)

3\. Many to Many

![Many to Many](many-to-many.webp)

For now, we'll focus on the second model, “Many to One”. An RNN's input is treated as a series of time steps.

For example: input(X) = [“this”, “movie”, “is”, “good”]

The time step for “this” is x(0), for “movie” x(1), for “is” x(2), and for “good” x(3).

Now let's dive into the math of RNNs.

First, let's see what an RNN cell contains. I'll assume you already know feedforward neural networks (FFNNs); here is a quick summary:

![Feed-Forward Neural Network with Single Neuron In Hidden Layer](ffnn-single-neuron.webp)

*Feed-Forward Neural Network with Single Neuron In Hidden Layer*

![Feed-Forward Neural Network with Single Hidden Layer](ffnn-single-hidden-layer.webp)

*Feed-Forward Neural Network with Single Hidden Layer*

A feedforward neural network has an input X, hidden layers H and an output y. We can add as many hidden layers as we like, but each hidden layer has its own weights (W), and each neuron's weights with respect to the input are different too.

Above, Wh0 and Wh1 are the weights of two different layers, while Wh00, Wh01 and so on are the individual weights of each neuron with respect to the input.

Because there are time steps, an RNN cell contains a set of feedforward neural networks. An RNN has sequential input, sequential output, multiple time steps and multiple hidden layers.

Unlike an FFNN, an RNN computes hidden layer values not only from the input but also from the previous time step, and the hidden layer weights (W) are shared across time steps. Here is the full picture of an RNN and its math.

![Complete RNN picture](rnn-complete.webp)

In the picture, we compute the hidden layer values for time step t:

Ht = Activation function(input \* weights of Hidden Layer (H)+ W \* Ht-1)

Yt = SoftMax(weights of Hidden Layer (H)\* Ht)

Ht-1 is the previous time step, and as I said, the W's are the same for every time step. The activation function can be tanh, ReLU, sigmoid, and so on.

![Different Activation Functions](activation-functions.webp)

*Different Activation Functions*

We computed only Ht above; the other time steps are computed the same way.

Steps:

1. Calculate **Ht-1** from **U** and **X**
2. Calculate **yt-1** from **Ht-1** and **V**
3. Calculate **Ht** from **U,X,W,** and **Ht-1**
4. Calculate **yt** from **V** and **Ht** and so on…

Note :

1. **U** and **V** are weight vectors, different for every time step.
2. We can also compute the hidden layer for all time steps first and then compute the Y values.
3. The weight vectors start out random.

Once the forward pass is done, we calculate the error and propagate it back through the network with backpropagation. We use [Cross entropy](https://ml-cheatsheet.readthedocs.io/en/latest/loss_functions.html) as the [cost function](https://towardsdatascience.com/machine-learning-fundamentals-via-linear-regression-41a5d11f5220) (I'll assume you know it and won't go into detail; if you don't, follow the links to learn more).

***BPTT ( Back propagation through time )***

If you know how an ordinary neural network works, the rest is fairly easy. If not, here is my article on **Artificial Neural Networks.**

We need to calculate the following terms:

1. how much does the ***total error*** change with respect to the ***output (hidden and output units)?*** (or how much is a change in ***output***)
2. how much does the ***output*** change with respect to ***weights (U, V, W)***? (or how much is a change in ***weights***)

Because the W's are shared across all time steps, we have to go all the way back to make an update.

![BPTT in RNN](bptt.webp)

*BPTT in RNN*

Backpropagation in an RNN works the same way as in an ordinary artificial neural network, except that each time step depends on the previous one, so we have to traverse all the way back.

We apply the chain rule, which looks like this:

![Chain Rule](chain-rule.webp)

*Chain Rule*

Because the W's are the same at every time step, the chain rule expands further and further.

Richard Socher's [Recurrent Neural Network](http://cs224d.stanford.edu/lectures/CS224d-Lecture7.pdf) lecture slides show a similar but slightly different way of working out the equations.

![Richard Socher lecture equations](socher-equations.webp)

Here, **Et** is equivalent to our **J( θ)**.

U, V and W are updated with an optimization algorithm such as gradient descent (see my story on **GD**).

Coming back to our sentiment problem, here is the RNN for it:

![RNN for sentiment problem](rnn-sentiment.webp)

We feed in word vectors or one-hot encoded vectors for each word, then run the forward pass and BPTT. Once training is done, we can give the model new text to predict. It learns patterns such as “not” + positive word = negative. I hope that makes sense.

The problem with RNNs: vanishing and exploding gradients

Because the W's are shared across all time steps, the signal becomes either too weak or too strong as backpropagation goes back through time adjusting the weights. This causes the vanishing or exploding gradient problem.

To avoid this, we use either GRUs or LSTMs, which I will cover in upcoming posts.

To see my work you can follow me on [GitHub](https://github.com/irdanish11).
