+++
date = '2025-08-21'
draft = false
title = 'Transformers'
math = true
+++

A Transformer is a neural network architecture introduced in the 2017 paper "Attention Is All You Need". It processes a whole sequence at once instead of reading tokens one by one like an RNN. That parallelism made it practical to train much larger language models, and it is the base of most of them today.

### The main pieces

Text is first split into tokens and turned into vectors called embeddings. Because the architecture has no recurrence, a positional vector is added so the model knows where each token sits in the sequence.

The original paper had an encoder and a decoder. The encoder reads the input and builds a representation of it. The decoder generates output one token at a time while attending to the encoder output. Many modern language models use only decoder layers, stacked many times.

Each layer has two sublayers: an attention mechanism and a position-wise feed-forward network. Residual connections and layer normalization wrap both of them.

### Self-attention

For every token the model computes three vectors: a Query, a Key and a Value. The Query is compared with the Keys of all tokens. The resulting scores decide how much of each Value is mixed into the output for that token.

The scaled dot-product form is:

$$\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^T}{\sqrt{d_k}}\right)V$$

The factor $\sqrt{d_k}$ keeps the scores from growing too large, which would push the softmax into a region with very small gradients. For a full walkthrough of Q, K and V, see the post on <a href='https://dhamejanishivam.github.io/blogs/posts/self_attention/'>self-attention</a>.

A small implementation in NumPy looks like this:

```python
import numpy as np

def attention(Q, K, V):
    scores = Q @ K.T / np.sqrt(K.shape[-1])
    scores = scores - scores.max(axis=-1, keepdims=True)
    weights = np.exp(scores)
    weights = weights / weights.sum(axis=-1, keepdims=True)
    return weights @ V
```

Subtracting the maximum score before the exponential does not change the result. It stops `np.exp` from overflowing when the scores are large.

### Multi-head attention

Instead of one attention function, the model runs several in parallel. Each head gets its own learned projections for Q, K and V, so it can focus on a different relationship in the sequence. The outputs are concatenated and projected once more. This is called multi-head attention.

### Generating text

A language model turns the final hidden state into logits, one score per token in its vocabulary. A softmax turns those scores into probabilities, and one token is sampled. The chosen token is appended to the input and the process repeats.

Sampling controls matter here. Temperature changes how peaked the distribution is. Top-p, also called nucleus sampling, restricts sampling to the smallest set of tokens whose combined probability reaches p. Lower values make output more predictable, higher values make it more varied.

The model can only see tokens inside its context window. Once a conversation is longer than that window, the earliest tokens are no longer available to it.

### Why this architecture won

Training does not depend on the order of tokens, so the work can be spread across many processors. Attention connects any two positions directly, which makes long-range dependencies easier to learn than in an RNN. Those two properties are the main reason Transformers scale well.

## References

[1] . Vaswani et al. : <a href='https://arxiv.org/abs/1706.03762'>Attention Is All You Need</a>

[2] . Jay Alammar : <a href='https://jalammar.github.io/illustrated-transformer/'>The Illustrated Transformer</a>

[3] . Hugging Face : <a href='https://huggingface.co/learn/llm-course/chapter1/6'>How Transformers work</a>
