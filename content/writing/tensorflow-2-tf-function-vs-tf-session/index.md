---
title: "Learning TensorFlow 2: Use tf.function and Forget About tf.Session"
description: "How tf.function replaces graphs and sessions in TensorFlow 2: what tracing is, when a function gets retraced, how AutoGraph rewrites Python control flow, and why creating variables inside a tf.function fails."
date: 2020-07-08
tags: ["machine-learning", "tensorflow", "autograph", "python"]
ShowToc: false
cover:
  image: "header.webp"
  alt: "TensorFlow logo"
  relative: true
---

*Originally published on Medium on 8 July 2020.*

If you learned TensorFlow 1.x, you remember the ritual: build a graph, create a session, initialise the variables, then call `sess.run` and hope you fed the right placeholders. TensorFlow 2 threw most of that away. Code runs eagerly, line by line, like NumPy. When you want the speed of a graph back, you put `@tf.function` on a Python function.

That decorator looks like a free speed-up, and most of the time it is. But it changes *when* your Python code runs, and if you don't know that, it will surprise you. This post covers what `tf.function` does, the rules that decide when it re-runs your code, and the one mistake that almost everyone makes on their first day with it.

## From sessions to functions

Here is a small computation, `y = w * x + b`, in TensorFlow 1.x style:

```python
import tensorflow.compat.v1 as tf
tf.disable_eager_execution()

x = tf.placeholder(tf.float32, shape=[3])
w = tf.Variable(2.0)
b = tf.Variable(1.0)
y = w * x + b

with tf.Session() as sess:
    sess.run(tf.global_variables_initializer())
    print(sess.run(y, feed_dict={x: [1.0, 2.0, 3.0]}))   # [3. 5. 7.]
```

Nothing is computed when `y` is defined; that line only adds nodes to a graph. The work happens inside `sess.run`.

The same thing in TensorFlow 2:

```python
import tensorflow as tf

w = tf.Variable(2.0)
b = tf.Variable(1.0)

def affine(x):
    return w * x + b

print(affine(tf.constant([1.0, 2.0, 3.0])))   # tf.Tensor([3. 5. 7.], ...)
```

No placeholders, no session, no initialiser. You call a function and get a result. The cost is speed: every operation goes back through the Python interpreter, and TensorFlow can't optimise across operations it sees one at a time.

Adding `@tf.function` gets the graph back:

```python
@tf.function
def affine(x):
    return w * x + b
```

The function is called exactly the same way, but now TensorFlow turns it into a graph the first time you call it and runs that graph afterwards. Your function plays the role the graph and the session used to play together.

For a computation this small you won't notice a difference, and sometimes the graph version is even slower. The gains show up in heavy, repetitive work like a training step.

## Tracing: your Python runs once, the graph runs every time

The first time you call a `tf.function`, TensorFlow *traces* it. It runs your Python code with symbolic tensors and records every TensorFlow operation it sees into a graph. Later calls skip the Python and run the recorded graph.

You can see this with two kinds of print:

```python
@tf.function
def square(x):
    print("Python print, x =", x)
    tf.print("tf.print, x =", x)
    return x * x

square(tf.constant(2))
square(tf.constant(3))
```

Output:

```text
Python print, x = Tensor("x:0", shape=(), dtype=int32)
tf.print, x = 2
tf.print, x = 3
```

The Python `print` ran once, during tracing, and printed a symbolic tensor rather than a value. `tf.print` is a TensorFlow operation, so it became part of the graph and runs on every call. The same goes for any Python side effect: appending to a list, incrementing a Python counter, reading a global. It happens when the function is traced, not when it runs.

## When does it trace again?

TensorFlow keeps one graph per *input signature*. For tensor arguments, the signature is the dtype and shape. For plain Python values, it is the value itself.

```python
square(tf.constant(2))     # traces: int32 scalar
square(tf.constant(3))     # reuses that graph
square(tf.constant(2.0))   # traces again: float32 is a new signature
square(2)                  # traces again: Python int 2
square(3)                  # traces again: Python int 3 is a different value
```

The last two lines are the trap. Pass a Python number that changes on every call, a step counter or a learning rate for example, and you build a new graph every time, which is far slower than not using `tf.function` at all. The fix is to pass tensors (`tf.constant(step)`), or to fix the signature up front:

```python
@tf.function(input_signature=[tf.TensorSpec(shape=[None], dtype=tf.float32)])
def normalise(v):
    return (v - tf.reduce_mean(v)) / tf.math.reduce_std(v)
```

With an `input_signature`, any float32 vector, of any length, uses the same graph.

## AutoGraph: Python control flow inside a graph

A graph can't contain a Python `if` or `while`. If the condition depends on a tensor, the branch has to be decided while the graph runs, not while it's traced. AutoGraph handles this for you. When a function is traced, it rewrites `if`, `while` and `for` statements that depend on tensors into graph operations: `tf.cond` and `tf.while_loop`.

Here is a function that counts the steps of the Collatz sequence, written as plain Python:

```python
@tf.function
def collatz_steps(n):
    steps = tf.constant(0)
    while n > 1:
        if n % 2 == 0:
            n = n // 2
        else:
            n = 3 * n + 1
        steps += 1
    return steps

print(collatz_steps(tf.constant(27)).numpy())   # 111
```

Because `n` is a tensor, the `while` becomes a `tf.while_loop` and the `if` becomes a `tf.cond`, so the loop runs inside the graph. If you're curious, `print(tf.autograph.to_code(collatz_steps.python_function))` shows the code AutoGraph generates.

AutoGraph only converts control flow that depends on tensors. A condition on a Python value is evaluated once, during tracing, and simply decides which code ends up in the graph. Call `collatz_steps(27)` with a Python int and the loop runs in Python while the function is traced, and only the final number goes into the graph.

## The trap: creating variables inside a tf.function

This is the mistake almost everyone makes. Here is a function that keeps a running total:

```python
@tf.function
def add_to_total(x):
    total = tf.Variable(0.0)
    total.assign_add(x)
    return total

add_to_total(tf.constant(1.0))
```

It fails:

```text
ValueError: tf.function-decorated function tried to create variables on non-first call.
```

(That is the wording in TensorFlow 2.2. Newer releases say "tf.function only supports singleton tf.Variables created on the first call" instead; it is the same error.)

In eager code this function is fine: it creates a variable, uses it and throws it away. But a `tf.Variable` in a graph is a persistent object that lives outside any single call. TensorFlow doesn't guarantee how many times it will run your Python while tracing, and when a function creates variables it traces it more than once to make sure no new ones appear. Our function creates a fresh variable every time it runs, so the second trace fails. And even if it worked, a total that starts again from zero on every call is useless.

The rule: **create variables once, outside the function, and only use them inside it.** There are two clean ways to do that.

Pass the variable in as an argument:

```python
total = tf.Variable(0.0)

@tf.function
def add_to(var, x):
    var.assign_add(x)
    return var.read_value()

add_to(total, tf.constant(1.0))
add_to(total, tf.constant(2.0))
print(total.numpy())   # 3.0
```

Or keep the state in an object, creating variables in `__init__` and using them in a decorated method. `tf.Module` is the base class made for this (Keras layers and models work the same way):

```python
class RunningTotal(tf.Module):
    def __init__(self):
        self.total = tf.Variable(0.0)

    @tf.function
    def __call__(self, x):
        self.total.assign_add(x)
        return self.total.read_value()

counter = RunningTotal()
counter(tf.constant(1.0))
counter(tf.constant(2.0))
print(counter.total.numpy())   # 3.0
```

The class version scales better: the state travels with the object, you can have several independent counters, and `tf.Module` keeps track of the variables for saving and checkpointing. Both versions pass tensors rather than Python floats, so neither builds a new graph per call.

## What to remember

- `@tf.function` turns a Python function into a graph the first time you call it. It replaces both the graph and the session from TensorFlow 1.x.
- Your Python code runs only while the function is traced. Use `tf.print` for anything you want to see on every call, and keep Python side effects out of decorated functions.
- A new input signature means a new trace. Pass tensors, not changing Python numbers, or set an `input_signature`.
- AutoGraph turns `if`, `while` and `for` on tensors into graph control flow. Conditions on Python values are decided once, while tracing.
- Create `tf.Variable`s once, outside the function, in a `tf.Module` or a Keras layer, and only use them inside the decorated function.

To see my work you can follow me on [GitHub](https://github.com/irdanish11).
