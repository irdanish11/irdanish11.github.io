---
title: "Boltzmann Machines: The state-of-the-art Deep Learning Technique to build Recommender systems. Part-1"
description: "What makes Boltzmann Machines different from other neural networks: undirected connections, no output layer, and energy-based models."
date: 2019-11-01
tags: ["machine-learning", "deep-learning", "unsupervised-learning", "recommender-systems"]
ShowToc: false
cover:
  image: "bm-network.webp"
  alt: "Boltzmann Machine: every node connected to every other node, with no arrows on the connections"
  relative: true
---

*Originally published in Towards AI on Medium on 1 November 2019. Based on my notes from the Deep Learning A–Z course.*

Have you ever wondered how YouTube finds out which videos you do like or which you don’t and then show the suggestions some of the videos that you may like. Even if we go to any online shopping website such as amazon, we often see that this product is recommended for you. On Netflix we see that this movie is recommended for you. So how this actually happens. This whole process is called recommender system. Which in itself are very broad and complex systems. There are several techniques and algorithms out there to build these recommender systems. In this story we will discuss one of the very popular technique (or one can also call it algorithm) used to build recommender systems. You might have guessed, we are going to talk about Boltzmann machines. So lets get started.

This will not be a single story as Boltzmann machines is a very vast topic. So we will take at least two or maybe three stories to cover every aspect of Boltzmann machines. So lets dive in the world of Boltzmann Machines.

One thing that all other neural networks (no matter that they are supervised or unsupervised networks) have in common except Boltzmann Machines is that they are all directed networks. Few of them are Feed Forward NN, CNN, Autoencoders and Self Organizing Maps they all are directed networks. Now what do we mean by directed network? That means information only flows only in forward direction that means from input side towards output side of the network.

Don’t confuse this concept with back propagation. One may say that in directed neural networks some of which are mentioned above, information flows in backward direction during propagation. So you should know that back-propagation is only for optimizing the performance of NN which happens only during training. And even in back-propagation information does not flow in backward direction as we only adjust the weights in the back-propagation. We will see that the story is totally different in Boltzmann Machines when we discuss the training of RBM’s.

But Boltzmann Machines are undirected networks. They don’t have any direction. That means information flows in all possible directions. As we can see from the figure that there are no arrows on the connections.

Now we are going to discuss some of the distinct features of Boltzmann Machines.

1. There is no output layer in the BM. And one can understand why is that. Because every node/unit is connected with every other node.
2. Boltzmann Machines are not deterministic deep learning models, they are more of a stochastic or generative models. That means that they generate data for us.
3. BM does not have any input/visible or hidden nodes. This algorithm doesn't discriminate between nodes. Sometimes one may listen that these are input/visible nodes and these are hidden nodes, but that is just said to develop an understanding.
4. In Boltzmann machines input/visible nodes are not static they also get updated during optimization. Every node generates information regardless of whether we call that node input or hidden node.

### Energy Based Models

![Example of Gas Molecules in a room](gas-molecules.webp)

*Example of Gas Molecules in a room. [Source: Wikipedia]*

One can skip this topic and can implement the Boltzmann Machine but this is very basic concept & it would make your understanding more clear about Boltzmann Machine if you want to dive deep into the world of Boltzmann Machines.

So we start off with the equation of Boltzmann distribution:

![Boltzmann distribution](boltzmann-distribution.webp)

*Boltzmann distribution*

Used in sampling distribution for Botzmann Machines.

- i,j: State of the system.
- **ϵ**: Energy of the system at a given state.
- Temperature.

So this equation tells us that higher the energy in a certain state, the probability of system being in that state would lower.

In Boltzmann Machines, energy is defined through the weights of synapses. Once the system is trained up or weights are set, then based on those weights, the system will try to find the lowest energy state for itself and the continuously try to be in the lowest energy state possible. That is why the systems are called energy based systems or energy based models.

To understand the concept we will consider the example of gas molecules in a room. As we know gas molecules are spread all across the room equally. That is what the system is in its lowest energy state. But statistically it is possible that all molecules end up in a single corner, but the probability of that state is very low i.e that the molecules will only end up in a corner if they have very high energy. Enough of Physics examples right!

Now lets move on to our main goal. Below is an example of energy function for RBM(Restricted Boltzamnn Machines) which we will cover in next story.

![Energy Function for RBM](rbm-energy.webp)

*Energy Function for RBM*

And then the probability of the system being in a certain state is given by:

![Probability of a state](state-probability.webp)

Where ‘Z’ is the value of sum of the energy functions for all the possible states. So we conclude discussion for today. In the next story we will discuss the Restricted Boltzamnn Machines and their optimization process.

I know, until now this might be very overwhelming for you, but I would recommend you to be patient by the end of this series(which will take almost 2 stories more) you will be able to completely understand the concept and the practical implementation of Boltzamnn Machines. So make sure to follow me for the upcoming stories in this series. With that being said see you in the next story.

To see my work you can follow me on [GitHub](https://github.com/irdanish11).
