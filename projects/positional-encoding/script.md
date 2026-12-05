---
title: Positional Encoding in Transformers
topic: self-attention permutation invariance, token embeddings, linear position indices, vector addition, sinusoidal frequency spectrum, absolute vs relative positions, multidimensional coordinate geometry
audience: undergraduate computer science
aspect: 16:9
language: en
---

<!-- HOW THIS FILE WORKS
     Each "## N - Title" block is one section.
     The "> ANIM:" line is the brief `prompt2render scenes` storyboards against scenekit.
     Everything else is what YOU say. Write it in your own voice.

     Aim ~140 spoken words per minute; ~13 min total = ~1820 words
     across 8 section(s). This outline was AI-suggested -- add, remove or rename sections freely,
     and every section still needs real narration before you build.
-->

## 1 - Why is order invisible to self-attention?
> ANIM: A diagram showing identical attention output vectors for the shuffled sentences 'The cat sat' and 'Sat cat the' using token embeddings for the input array ['The', 'cat', 'sat'].

How does a transformer know the difference between the sentences The cat sat and Sat cat the? The core mechanism of self-attention computes dot products between queries and keys across all input tokens simultaneously, without regard to where those tokens appear in the sequence. Because the attention operation is fundamentally a set operation, it treats the input array containing The, cat, and sat as an unordered bag of vectors. When you shuffle the input tokens, the mathematical operations inside the self-attention heads produce identical output vectors for every token, just reordered to match the new positions. The network calculates relationships based entirely on semantic content rather than linear sequence order. This creates a severe limitation for language understanding, where word order completely changes meaning. Without extra information added to the inputs, the model cannot distinguish between a sentence and its scrambled permutation because the attention mechanism itself possesses no inherent notion of sequence.

## 2 - The permutation invariance problem
> ANIM: A matrix multiplication block diagram demonstrating that swapping input rows of the embedding matrix for ['The', 'cat', 'sat'] merely permutes the output rows identically without changing feature relationships.

We can formalize this limitation using linear algebra. Consider the embedding matrix for our input array containing The, cat, and sat, where each row represents a token vector. When we pass this matrix through the self-attention layers, multiplying by the weight matrices for queries, keys, and values, the entire operation is permutation equivariant. If you permute the input rows of the embedding matrix by swapping them before computing attention, the resulting output rows are permuted in the exact same way. The internal feature relationships and dot product similarities remain completely unchanged. The transformer computes the same subspaces and attention weights regardless of row ordering. This mathematical property means the network lacks a positional reference frame. To break this permutation invariance, we must inject explicit positional information directly into the token representations before they ever enter the self-attention layers.

## 3 - Why simple integer indices fail
> ANIM: A number line showing tokens ['The', 'cat', 'sat'] mapped to integer positions [1, 2, 3] alongside a scaling graphic highlighting how large absolute values corrupt semantic embedding magnitudes.

A straightforward way to fix this is to assign a linear position index to each token in our sequence. We can map our input array containing The, cat, and sat to simple integer positions one, two, and three, and append these numbers as an extra feature dimension. However, this naive approach introduces massive scaling problems. As sequences grow longer, the absolute integer values become arbitrarily large. When these large position values are added directly to the semantic token embeddings, they completely dominate the vector magnitudes. The original semantic information encoded in the embedding dimensions gets drowned out by the massive numerical scale of the position integers. Furthermore, a model trained on sequences of a certain length will fail when encountering longer sequences with much larger integer values. We need a bounding method that provides precise positional context without distorting the underlying semantic feature magnitudes.

## 4 - Injecting position via vector addition
> ANIM: A visual equation showing a token embedding vector of dimension d_model added element-wise to a positional encoding vector of the exact same shape for the word 'cat' at position index 2.

Instead of appending raw integers, we can inject position by adding a dedicated positional vector directly to the token embedding. Consider the word cat from our sequence, represented as a continuous token embedding vector of dimension d model. We generate a positional encoding vector of the exact same shape, matching that dimension d model, specifically computed for position index two. To combine them, we perform an element-wise vector addition. We add each coordinate of the positional vector to the corresponding coordinate of the token embedding vector. This preserves the original vector dimensionality while blending the static semantic features with explicit coordinate information. The transformer receives a single combined vector that holds both the identity of the word and its exact location in the sequence, allowing the subsequent self-attention layers to process both types of information simultaneously through standard matrix operations.

## 5 - The sinusoidal encoding formula
> ANIM: A mathematical breakdown panel displaying sine and cosine functions alternating across even and odd dimensions with varying wavelengths for positions 0, 1, and 2.

To construct these positional vectors without arbitrary scaling limits, we use a continuous function based on sines and cosines across multiple frequencies. For any given position index, such as position zero, one, or two, we calculate the encoding values using alternating trigonometric functions. Even dimensions are assigned sine functions, while odd dimensions are assigned cosine functions. Each successive dimension pairs with a dramatically different wavelength, forming a geometric progression across the vector space. Lower dimensions cycle through high frequency waves that change rapidly between adjacent positions, while higher dimensions use very long wavelengths that change slowly across distant positions. This multi-frequency spectrum allows the model to capture both local neighbor relationships and global sequence structures. Because trigonometric functions are bounded between negative one and one, these positional values never explode in magnitude, protecting the delicate semantic representations established by the token embeddings.

## 6 - Visualizing the positional encoding matrix
> ANIM: A 2D heatmap grid representing a positional encoding table with 128 dimensions and 50 positions, highlighting the characteristic alternating stripe barcode pattern.

We can visualize the entire system as a two dimensional matrix where each row corresponds to a position and each column corresponds to a dimension. If we build a positional encoding table with one hundred twenty eight dimensions and fifty positions, a distinct visual pattern emerges across the grid. The lower dimensions display rapid, high frequency stripes that alternate quickly down the rows, while the higher dimensions show much broader, slow moving bands. This characteristic alternating stripe barcode pattern arises directly from the multi-frequency sinusoidal formulas. Every single position in the table receives a completely unique vector signature across the one hundred twenty eight columns. When this grid is added to our input embeddings, every single token slot carries a globally distinct coordinate profile that the self-attention mechanism can easily read and interpret during its internal matrix projections.

## 7 - Relative distances and linear properties
> ANIM: A geometric vector plot showing how dot products between sinusoidal position vectors encode relative offsets independently of absolute starting positions.

Beyond merely marking absolute locations, sinusoidal positional encodings possess a remarkable mathematical property regarding relative distances. Because of trigonometric identity rules, the dot product between a position vector at index and another position vector at a shifted index depends only on the relative distance between them, rather than their absolute starting positions. When the transformer computes attention scores using these combined vectors, the positional components interact in a way that naturally exposes how far apart two tokens are. If word cat appears a certain number of steps away from another word, the dot product calculation yields a consistent geometric signal regardless of where those words sit inside a longer document. This allows the network to generalize its understanding of syntax and proximity to sequence lengths it has never seen during training, maintaining stable relative relationships throughout the entire attention process.

## 8 - Summary and next frontiers
> ANIM: A split-screen comparison table summarizing static sinusoidal PE versus learned embeddings and a concluding text prompt asking how modern architectures handle infinite sequence lengths with Rotary Position Embedding.

Static sinusoidal encodings provide a robust, mathematically principled way to inject sequence order without introducing trainable parameters. While many modern models have shifted toward learned positional embeddings or dynamic approaches, understanding this foundational vector addition remains essential for analyzing how attention architectures handle sequence data. Yet, as models scale to process massive contexts, relying solely on additive absolute positions reveals limitations in handling extremely long texts. This brings us to a crucial architectural evolution. How can we modify the attention mechanism itself to encode relative positions directly inside the query and key rotations without relying on additive table lookups?

