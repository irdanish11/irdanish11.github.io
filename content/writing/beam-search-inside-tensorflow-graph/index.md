---
title: "Beam search inside a TensorFlow graph: better sentence completions without a Python loop"
description: "Why greedy decoding wasn't good enough for work-order autocomplete, and how I built width-4 beam search from TensorFlow graph ops so it ships inside the SavedModel."
date: 2021-11-07
tags: ["nlp", "tensorflow", "seq2seq", "beam-search", "mlops"]
ShowToc: false
cover:
  image: "header.webp"
  alt: "A torch lighting up a search tree: two branches stay lit at each step, the rest are pruned, and the best path ends in a highlighted node"
  relative: true
---

When someone starts typing a maintenance request, say "the tap in the", a good autocomplete should finish the sentence the way a person would: "bathroom is leaking". If it offers a clumsy or generic ending, people ignore it, and the suggestion does nothing for them. At Urbanise I'm the machine-learning engineer behind that suggestion box. This post is about the latest change to it: replacing greedy decoding with beam search, built entirely from TensorFlow graph operations so that it runs inside the exported model rather than in Python at serving time.

## How we got here

The first version, from 2019, was a next-word LSTM with a three-word window. A Python loop called the model once per word and expanded a small tree of candidates to build sentences. It worked, but it forgot the start of a sentence after five or six words, it had no idea when a sentence should end, and every word meant another round trip through the model.

This year I rebuilt it in stages. In the spring the model learned an end-of-sentence token, so it knew when to stop. In July I moved to a sequence-to-sequence model: a GRU encoder reads the prefix the user has typed, and a GRU decoder with Bahdanau attention writes the rest of the sentence. It's trained on prefix → suffix pairs cut from historical work-order descriptions. The encoder–decoder follows the structure of TensorFlow's [neural machine translation with attention tutorial](https://www.tensorflow.org/text/tutorials/nmt_with_attention). The decoding is where I had to build my own.

Exporting the model as a TensorFlow graph made a large difference by itself. In my development measurements, running inference as a graph rather than a Python loop cut per-word latency from 200–300 ms to 1–3 ms, and a whole sentence from 2–4 seconds to 30–90 ms at worst. That set the constraint for everything that followed: whatever decoding I used had to stay inside the graph.

## Why greedy decoding wasn't enough

The simplest decoder is greedy: at each step, take the single most likely next word and move on. It's fast and deterministic, and inside a graph it's only a few lines. But it optimises the wrong thing. When I wrote up the options internally, the point I kept coming back to was that what we really care about is the best *complete* sentence, not the best next word.

{{< fig n="1" src="fig-1-greedy-vs-beam.svg" wide="true"
    title="Greedy decoding versus beam search"
    lead="The best next word doesn't always lead to the best sentence."
    alt="Illustrative probabilities. From the prefix 'the tap in the', greedy decoding takes the single most likely next word at each step and ends with a weaker complete sentence. Beam search keeps several partial sentences and picks the completion with the highest overall probability."
    note="The numbers are illustrative. A sentence's probability is the product of its word probabilities, so a slightly weaker first word can lead to a much stronger sentence." >}}

Sampling with a temperature (I use 0.9) gives variety, but it's random by design, so the same prefix can produce a different suggestion each time. For a form people use all day, I wanted completions that are both good and stable.

Beam search sits between the two. Instead of keeping one partial sentence, it keeps the *k* most probable ones at each step, extends each of them, and keeps the best *k* again. When a beam produces the end-of-sentence token, that sentence is finished. At the end you have several complete sentences, each with a score, so you can show the best one and offer the others as alternatives.

## Building it from graph operations

Writing beam search in Python is a short exercise. Writing it so that it compiles into a TensorFlow graph and exports in a SavedModel is a different problem, because every step has to be a tensor operation with shapes TensorFlow can reason about.

The decoder runs in a loop of at most 20 steps with a beam width of 4. At each step:

1. **Decode.** The attention decoder runs once for all *k* beams together, as a batch.
2. **Expand.** Each beam proposes its *k* most likely next words, which gives *k × k* candidates.
3. **Select.** Each candidate's score is its parent beam's probability times the new word's probability. The best *k* candidates that haven't ended survive.
4. **Gather.** Each survivor takes over the GRU state of the beam it came from. This is easy to forget: the decoder state has to move with the sentence it belongs to.
5. **Record.** The chosen tokens, and a pointer to each token's parent beam, go into `tf.TensorArray`s.

{{< fig n="2" src="fig-2-graph-loop.svg" wide="true"
    title="The beam-search loop inside the TensorFlow graph"
    lead="Everything from the prefix to the ranked sentences runs as one exported graph."
    alt="The prefix is vectorised and encoded once. A loop of at most 20 steps runs the attention decoder for the k beams, expands each beam into its k best next words, keeps the k best of the k×k candidates, gathers the decoder states of the survivors and writes tokens and parent pointers to TensorArrays. Finished sentences are rebuilt by walking the pointers back and returned sorted by confidence."
    note="The encoder runs once per request. The loop is compiled by `tf.function`, so serving never steps through Python." >}}

The select-and-gather step is the heart of it. Here is a simplified sketch of the idea, written for this post rather than copied from the production code:

```python
def select_survivors(beam_probs, next_word_probs, decoder_state, k):
    # beam_probs: [k] probability of each partial sentence
    # next_word_probs: [k, vocab] decoder output for each beam

    # Each beam proposes its k best next words: [k, k]
    child_probs, child_tokens = tf.math.top_k(next_word_probs, k=k)

    # Score every candidate sentence and keep the best k
    candidates = beam_probs[:, None] * child_probs
    flat = tf.reshape(candidates, [-1])
    best_probs, flat_index = tf.math.top_k(flat, k=k)

    # Which beam each survivor extends, and the word it adds
    parents = flat_index // k
    index = tf.stack([parents, flat_index % k], axis=1)
    tokens = tf.gather_nd(child_tokens, index)

    # Survivors inherit their parent beam's decoder state
    new_state = tf.gather(decoder_state, parents)
    return best_probs, tokens, parents, new_state
```

Two details made the difference between "works in eager mode" and "exports cleanly". The function is decorated with `@tf.function(experimental_relax_shapes=True)`. Inside the loop, `tf.autograph.experimental.set_loop_options(shape_invariants=...)` tells TensorFlow which tensors are allowed to change shape between iterations. Without that, the loop refuses to compile, because the arrays holding tokens and pointers grow at every step.

## The bug: sentences stitched from different beams

My first version produced fluent-looking nonsense. Every word in a suggestion was plausible on its own, but the sentence as a whole wasn't one the model had ever scored.

The cause was how I rebuilt sentences at the end. After each step, the surviving beams are re-ordered: the beam in slot 1 at step 3 might descend from the beam in slot 0 at step 2. I was reading the token table straight across, taking slot 1's word at every step. What I should have done is start from the finished beam and follow its parent pointers backwards.

{{< fig n="3" src="fig-3-backpointers.svg" wide="true"
    title="Rebuilding sentences from back-pointers"
    lead="The beam in a given slot at the last step isn't the same beam that sat in that slot earlier."
    alt="A table of tokens and parent pointers per step for four beams. Following the parent pointers from a finished beam backwards gives a coherent sentence. Reading each row straight across instead mixes words from different beams, which was the bug."
    note="Reading a row straight across stitches together words from different beams. Following the parent pointers gives the sentence the model actually scored." >}}

The fix is a short backward walk through the recorded arrays, also written as graph code:

```python
@tf.function
def backtrack(tokens, parents, beam):
    # tokens, parents: TensorArrays with one [k] vector per step
    steps = tokens.size()
    words = tf.TensorArray(tf.int32, size=steps)
    for t in tf.range(steps - 1, -1, -1):
        words = words.write(t, tokens.read(t)[beam])
        beam = parents.read(t)[beam]
    return words.stack()
```

It's an easy mistake to make and an easy one to miss, because each word on its own looks right. In beam search, the sentence lives in the pointers, not in the table.

## Three decoders, one training run

The weekly training job now exports three SavedModels from the same trained encoder–decoder: temperature sampling at 0.9, greedy decoding, and beam search with width 4. Each one carries its whole decoding procedure inside a `serving_default` signature, so the serving container just loads the graphs and calls them. The endpoint response includes all three: the greedy completion, a sampled one, and the beam-search sentences ranked by confidence.

{{< fig n="4" src="fig-4-serving.svg" wide="true"
    title="Three decoders exported from one training run"
    lead="One model, three ways to turn it into a sentence."
    alt="The weekly training job exports three SavedModels from the same trained encoder-decoder: temperature sampling at 0.9, greedy decoding, and beam search with width 4. The endpoint returns all three, with the beam-search sentences ranked by confidence."
    note="Keeping the decoders side by side keeps the response backward compatible and lets the application choose between them." >}}

Exporting all three costs very little, because they share the trained weights and differ only in the decoding graph. It also means the beam-search version could be added without breaking anything that already used the existing response fields.

## What I learned

Moving work into the graph pays off twice. The first time was speed: running the model as a graph instead of a Python loop took sentence latency from seconds to tens of milliseconds. The second was beam search itself. Because the whole procedure lives inside the SavedModel, no decoding logic lives in the serving code. It loads the graphs, calls them and adds their results to the response.

The cost is that you write a familiar algorithm in an unfamiliar way: shape invariants, tensor arrays, and gathers where you would normally write a list and a loop. The back-pointer bug was the price of that. Beam search is a simple idea, but in graph code every piece of bookkeeping the algorithm needs has to be explicit.

The beam-search decoder went into our production codebase this week, alongside the greedy and sampling decoders.
