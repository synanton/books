# About This Companion {#about}

**Author:** Andrei Minin  
**Contact:** [aminin@synanton.org](mailto:aminin@synanton.org)  
**Series:** Ontology and Knowledge Graph Engineering in Practice  
**Publication:** Companion to Volumes I–IV  
**Status:** Technical draft  
**Edition:** 0.5 · 27 December 2026  
**Build date:** 2026-12-27

A visual explanation of text and multimodal tokenization, Transformer architecture, QKV, attention, KV Cache, MQA/GQA, optimization, attention-head specialization, distillation, pruning, and fine-tuning of specialized SLMs through a railway sorting-yard analogy.

This edition is a technical draft. It is not a substitute for the cited standards, project documentation, or human review. Source and implementation claims retain the evidence labels used in the chapters.

---

## About the Book

This book explains large and small language models through one continuous engineering analogy: an automated railway sorting yard. Text arrives at the yard as a sequence of railcars. The yard breaks down the train, assigns standardized identifiers to the cars, analyzes the relationships between them, uses memory of earlier cars, and produces the next car.

The analogy is there for intuition, but it does not replace the mathematics. Every image in the book is mapped to a real Transformer component, and wherever the metaphor stops working, that is stated explicitly.

The book is written for engineers, architects, applied ML researchers, and developers of specialized small language models (SLMs). Prior exposure to linear algebra is helpful, but the formulas are introduced gradually.

Technical terminology follows the conventions used in current research papers, model documentation, and implementation code. Terms such as *attention*, *embedding*, *fine-tuning*, and *throughput* are retained in their established English form where this improves precision and consistency.

### What the reader will be able to do

- explain the data path from text to tokens, vectors, and Transformer layers;
- explain how tokenizer vocabularies are trained, evaluated, and adapted for domain-specific models, and how multimodal inputs are represented;
- compare modality-specific representation budgets without mixing text tokens, image patches, audio frames, and video tokens into one score;
- analyze Q, K, V, Self-Attention, MHA, MQA, and GQA;
- estimate KV Cache size and understand the memory and speed trade-offs;
- distinguish optimization of computation from optimization of storage;
- design a specialization workflow: distillation, pruning, fine-tuning, quantization;
- describe how attention-head specialization emerges during training and detect it experimentally without attributing unverified roles to heads;
- build a reproducible development process for a domain SLM.

---

# Part I. The Yard and the Incoming Train

## 1. The Rail Yard as a Model of an LLM Transformer

Picture a large railway sorting yard. Trains made up of railcars arrive. The cars are registered, receive internal codes, are matched against other cars, are routed to several parallel processing tracks, and then the results are assembled into a decision about the next action.

In this analogy:

| In the yard | In a language model |
|---|---|
| A railcar with cargo | Token |
| Car number and record card | Token ID and embedding |
| Position of the car in the train | Positional information |
| Dispatcher's assessment of links | Attention |
| Dispatcher's request | Query (Q) |
| Search label | Key (K) |
| Content retrieved by label | Value (V) |
| Several dispatcher posts | Attention heads |
| Several sequential yard sections | Transformer layers |
| Dispatchers' logs | KV Cache |
| Additional cargo processing | Feed-Forward Network (FFN) |
| Bypass track that preserves the original cargo | Residual connection |
| Final choice of the next car | Next-token prediction |

This is not a literal execution diagram. A model has no physical yard, separate dispatchers, or conscious understanding; all operations are numerical tensor transformations on computing hardware. The analogy models the information flow of a decoder-only Transformer—from tokens to embeddings, attention, feed-forward layers, and next-token prediction—not every component of a production LLM system such as data pipelines, serving infrastructure, safety filters, or evaluation.

### 1.1 Why the analogy is useful

It separates four questions that are often conflated:

1. **Representation:** how is text encoded as numbers?
2. **Interaction:** how does one token use information from other tokens?
3. **Transformation:** how does the network change the representation of information?
4. **Memory and execution:** what is stored between generation steps, and what does it cost?

We will return to the same yard throughout the book, changing the scale of observation — from a single railcar to the whole train and to several parallel yards.

## 2. How Tokens Are Created: From Text to Vocabulary

Before sorting begins, text must be split into the units a model works with. This process is called tokenization. But tokenization is more than slicing a string: a tokenizer also defines a vocabulary, segmentation rules, special markers, and fallback behavior. Those choices shape the model's context budget, cost, and ability to represent domain language.

Analogy: a long freight item cannot always be carried in one standard railcar. The packing system splits the cargo into standardized units, and the set of allowed unit types is fixed before regular train operations begin. Importantly, the boundaries of those units are determined not by human linguistic grammar but by the tokenizer algorithm and its learned vocabulary.

### 2.1 What exactly is a token?

A token is an integer address for a piece of text as represented by a specific tokenizer. Depending on the tokenizer, a token can correspond to:

- a character or a byte;
- a whole word;
- a subword fragment;
- punctuation or a symbol;
- a whitespace marker attached to a fragment;
- a special control token such as beginning-of-sequence, end-of-sequence, or a role separator.

A token is not necessarily a word or a linguistic unit. The same string can be split differently by different tokenizers, and a tokenizer may split a single word into several tokens or merge characters across a word boundary.

For example, the phrase:

> The client requested a refund.

may become a few word-level tokens, or a longer sequence of subword pieces, depending on the tokenizer. Technical strings such as `POL-2026-000184`, `rfc7231`, `/api/v1/claims`, or an OCR-damaged word are often split into many pieces.

Whitespace is part of tokenization. Some tokenizers attach a leading space to a word (visible in byte-level vocabularies as a marker such as `Ġ`, or as the SentencePiece space marker U+2581), while others treat spaces as separate symbols. This matters for code, tables, and structured documents where indentation and line breaks carry information.

A tokenizer's vocabulary also contains special tokens: beginning and end of message, role separators, tool markers, task boundaries, padding, or unknown-token markers. Their exact semantics depend on the chat template and architecture of a specific model. Do not assume that all models use the same markers or the same dialogue structure.

Each token has an integer identifier in the range of the vocabulary size \(V\):

\[
x = [t_1,t_2,\ldots,t_n], \qquad t_i \in \{0,\ldots,V-1\}
\]

where \(n\) is the sequence length and \(t_i\) is the Token ID at position \(i\). An ID is an index into the embedding table, not a numerical score of meaning: Token ID 500 is not "five times larger" than Token ID 100.

### 2.2 From raw text to a training corpus

A tokenizer vocabulary is learned from a training corpus. The corpus is therefore a design decision, not a neutral sample.

Typical preparation steps:

- collect representative documents from the target domain and languages;
- decode text consistently, usually as UTF-8;
- apply Unicode normalization (for example NFC or NFKC) when the downstream pipeline expects normalized strings;
- define how whitespace, line breaks, and control characters are handled;
- remove boilerplate, duplicates, corrupted pages, and low-quality OCR fragments;
- keep a separate evaluation set so tokenizer decisions are not tuned directly on test documents.

Corpus composition strongly influences the resulting vocabulary. A tokenizer trained mostly on English web text will allocate many tokens to common English fragments and relatively few to German compounds, Cyrillic morphology, financial identifiers, or OCR noise. A multilingual or domain-specific corpus produces different merge decisions and a different token budget.

Quality matters more than raw volume. Repeated headers, navigation menus, or synthetic boilerplate can dominate pair counts without improving coverage of the real task. For a document-processing SLM, the corpus should reflect actual tables, legal wording, identifiers, numbers, and noisy scans, not only clean prose.

### 2.3 How a tokenizer vocabulary is created

There are several major families of subword tokenizers. They differ in how they propose units, score them, and handle unknown input, but all of them trade vocabulary size against sequence length.

**BPE (Byte Pair Encoding).** Start with a corpus represented as smaller units (characters or bytes, often with an end-of-word marker). Count adjacent pairs, select a frequent pair, merge it into a new token, and repeat until reaching a target vocabulary size. This is the classic data-driven merge procedure used by many subword tokenizers.

**WordPiece.** Also starts from small units and builds a vocabulary by merging pairs, but selects merges according to a learned scoring procedure (historically based on corpus likelihood) rather than raw frequency alone. WordPiece vocabularies often mark continuation pieces with a prefix such as `##`. It is closely associated with BERT-style models.

**Unigram Language Model.** Starts from a large candidate vocabulary and estimates token probabilities. It then iteratively removes tokens that are least useful for explaining the corpus likelihood, keeping a compact vocabulary that supports multiple possible segmentations. SentencePiece popularized this approach, often using a dedicated whitespace marker (U+2581).

**Byte-level tokenization and fallback.** Byte-level BPE operates on bytes rather than Unicode characters. Because every byte sequence can be represented, it can avoid a hard unknown token for arbitrary text, including emoji, rare scripts, and corrupted OCR output. The cost is that unusual text may fragment into many bytes. Other tokenizers use explicit unknown tokens or byte/character fallback for out-of-vocabulary input.

A simplified BPE construction loop looks like this:

1. Represent every training word as a sequence of initial units (characters or bytes), with an end-of-word marker.
2. Count all adjacent unit pairs across the corpus.
3. Select a frequent pair.
4. Merge that pair into a new vocabulary token everywhere it appears.
5. Repeat steps 2–4 until the target vocabulary size or compression threshold is reached.

![BPE vocabulary construction: frequent adjacent units are merged iteratively](assets/diagrams/bpe-vocab.svg){#fig-bpe-vocab}

**Worked example (simplified).** Suppose the corpus contains `low` (5 times), `lower` (2 times), and `lowest` (3 times), with `_` marking end of word. Initially the words are represented as `l o w _`, `l o w e r _`, and `l o w e s t _`. The pair `(l,o)` occurs 10 times, so it is merged into `lo`; then `(lo,w)` occurs 10 times, so it becomes `low`. Later merges might combine `low` with `e` or absorb the end marker, depending on the counts and tie-breaking rules. Exact counts depend on the corpus and implementation details; the illustration is about the procedure, not a specific library's merge table.

### 2.4 Tokenizer training versus model training

Tokenizer training and language-model training are separate processes that are often confused.

- **Tokenizer training** creates the vocabulary and encoding rules. It analyzes text, builds units or merges, and produces files such as a vocabulary, merge table, or SentencePiece model. It does not train the Transformer's weights.
- **Model training** learns embeddings and contextual representations using token IDs produced by the tokenizer. The tokenizer is normally fixed while the model is trained.
- **Changing the tokenizer later** changes the meaning of existing token IDs. It requires resizing or replacing the embedding matrix and output layer, initializing embeddings for new tokens, and usually retraining or carefully fine-tuning the model.

A tokenizer and a checkpoint are therefore a pair. A model trained with one vocabulary cannot simply be switched to a different tokenizer without adapting its input embeddings, output projection, and evaluation pipeline. For reproducibility, record the tokenizer files, vocabulary size, special-token configuration, and tokenizer version alongside the checkpoint.

### 2.5 From token to embedding

Once text has been tokenized, the model converts Token IDs into vectors by looking up rows in an embedding matrix:

\[
E \in \mathbb{R}^{V \times d_{model}}
\]

For each Token ID \(t_i\), the corresponding row is retrieved:

\[
x_i = E[t_i]
\]

![Text-to-embedding pipeline: text becomes tokens, token IDs, and embedding vectors](assets/diagrams/token-to-embedding.svg){#fig-token-to-embedding}

Embeddings are learned parameters. They are usually initialized randomly (or with a small-scale distribution), and may be tied to the output layer in some models. During model training, gradients update the rows for tokens that occur in the training data; rarely seen tokens receive less signal and may remain poorly trained.

Token IDs do not encode semantic similarity. The fact that two IDs are numerically close says nothing about their meaning; similarity lives in the learned vector geometry and in contextual representations. A token's final representation also changes with context: the same token ID can represent different roles in different sentences after passing through attention and FFN layers. Chapter 3 adds positional information and the dimensionality of the input tensor; §5 opens the attention mechanism that makes representations contextual.

### 2.6 Why tokenization differs across languages and domains

Tokenizers are corpus-dependent, so they behave differently across languages and document types:

- **English versus morphologically rich languages.** Languages with rich inflection, compounding, or long word forms (for example German, Finnish, Turkish, or Russian) may produce more subword fragments under an English-heavy vocabulary.
- **Rare and compound words.** A word outside the frequent vocabulary may split into several pieces; a compound may be partly recognized and partly fragmented.
- **Numbers, dates, currency, and identifiers.** Digits are often split inconsistently, and punctuation inside identifiers can create many short tokens. This directly affects invoice, policy, and claims processing.
- **Programming languages and structured data.** Code, JSON, CSV, and tables contain indentation, repeated punctuation, and long identifiers; tokenization can consume context quickly.
- **OCR errors, tables, and document artifacts.** Broken characters, merged words, and table separators create noisy token sequences that were absent from clean training text.
- **Multilingual and mixed-script documents.** A single document may contain several languages or scripts, exposing differences in coverage and fallback behavior.

![Tokenization across domains: English words, compounds, identifiers, numbers, and OCR noise fragment differently](assets/diagrams/tokenization-across-domains.svg){#fig-tokenization-across-domains}

Consequently, the same text can require different numbers of tokens in different models. Token counts are properties of the tokenizer-corpus pair, not an absolute measure of text length.

### 2.7 Tokenization efficiency and model economics

Tokenization directly affects model capacity and serving cost:

- **Context-window capacity.** A 4096-token window fits fewer clauses, tables, or evidence passages if the tokenizer fragments domain text heavily.
- **Prefill computation.** More tokens require more prefill work and attention computation before generation starts.
- **KV Cache memory.** Cached K/V memory grows with the number of context tokens; see §8.1 for the memory formula.
- **Latency and throughput.** Longer sequences increase time to first token and consume more memory bandwidth during decoding.
- **Cost per accepted result.** For a document-processing SLM, compare total token cost and latency against the rate of accepted correct assertions, not against token count alone; see §11.2.

Useful metrics include tokens per character, tokens per document, average and p95 sequence length, and the fraction of documents that exceed the context budget. These measurements should be taken on the target corpus, not only on generic web text.

![Tokenizer efficiency comparison: the same excerpt can produce different sequence lengths under different tokenizers](assets/diagrams/tokenizer-efficiency.svg){#fig-tokenizer-efficiency}

### 2.8 Designing a tokenizer for a domain-specific SLM

A custom tokenizer is not automatically an improvement. Decide systematically:

- **When the existing tokenizer is sufficient.** If the target language is well covered and the main domain terms already split into reasonable subwords, keep the pretrained tokenizer and invest in data, retrieval, and fine-tuning first.
- **When a domain-specific vocabulary may help.** Stronger cases include a new script or language, very long repeated technical identifiers, highly structured code-like documents, or a context budget dominated by predictable domain strings.
- **Adding tokens versus training a new tokenizer.** Adding a small set of reserved or domain tokens to an existing vocabulary preserves most of the pretrained representation, while training a new tokenizer from scratch invalidates the original token-ID mapping and requires substantial retraining.
- **Vocabulary size trade-offs.** Larger vocabularies reduce sequence length but increase the embedding and output-layer parameter count, can make each softmax step more expensive, and may leave many tokens undertrained. Smaller vocabularies are compact but fragment text more.
- **Embedding initialization for new tokens.** New rows should be initialized thoughtfully — for example from related subword pieces or mean embeddings — and then trained, while monitoring whether the base model's original behavior is preserved.
- **Risks of tokenizer incompatibility.** A mismatched tokenizer, special-token set, chat template, or normalization rule can silently degrade a pretrained model even when shapes appear valid.

Before changing a tokenizer, establish a baseline with the original tokenizer and a clear evaluation protocol. Treat tokenizer adaptation as a controlled experiment with an ablation, not as a default first step.

### 2.9 A reproducible tokenizer comparison experiment

To make the evaluation concrete, the book includes a small reproducible corpus and a runnable script under `books/companions/llm-explained-visually/experiments/`. The corpus is illustrative rather than production-representative, but it exercises the same decisions you would make on a real corpus.

**Setup.** The committed corpus has four training documents (1,424 characters) and five held-out evaluation documents (1,641 characters) covering policy prose, CSV rows, ontology registry JSON, identifiers, OCR noise, and multilingual text. The experiment compares five pretrained tokenizers — GPT-2 BPE, BERT-cased WordPiece, Qwen3-0.6B, and the OpenAI `cl100k_base` and `o200k_base` BPE encodings — with two small domain tokenizers (BPE and Unigram) trained only on the four training documents. All inputs are Unicode NFC-normalized before encoding, no special tokens are added during measurement (`add_special_tokens=False` for Hugging Face/tokenizers and `disallowed_special=()` for tiktoken), and the corpus files and manifest have recorded SHA-256 checksums. Results were collected with Python 3.12.3, `tokenizers` 0.23.3, `transformers` 5.27.1, `tiktoken` 0.14.0, and `huggingface_hub` 2.8.0; exact Hugging Face revision hashes, tokenizer metadata, corpus checksums, and commands are stored in the results JSON.

Install the optional experiment dependencies (see `experiments/README.md`) and run from the repository root:

```bash
python3 books/companions/llm-explained-visually/experiments/run_tokenizer_experiment.py
```

The script writes full per-document and per-probe details to `experiments/tokenizer_experiment_results.json`. The main aggregate results on the held-out evaluation set are:

| Tokenizer | Vocab | Eval tokens | Tokens/char | Short-token rate | Max doc tokens | Share of 4096 context |
|---|---:|---:|---:|---:|---:|---:|
| `tiktoken:o200k_base` | 200,019 | 456 | 0.2779 | 0.305 | 147 | 11.13% |
| `tiktoken:cl100k_base` | 100,277 | 475 | 0.2895 | 0.295 | 147 | 11.60% |
| `Qwen/Qwen3-0.6B` | 151,643 | 520 | 0.3169 | 0.444 | 189 | 12.70% |
| GPT-2 | 50,257 | 555 | 0.3382 | 0.400 | 162 | 13.55% |
| `bert-base-cased` | 28,996 | 607 | 0.3699 | 0.323 | 169 | 14.82% |
| `domain_unigram_512` | 255 | 997 | 0.6076 | 0.690 | 292 | 24.34% |
| `domain_bpe_512` | 435 | 1,069 | 0.6514 | 0.665 | 281 | 26.10% |

The short-token rate is the fraction of encoded tokens whose decoded piece has at most one character, a simple proxy for fragmentation. Tokens/char is total encoded tokens divided by Unicode NFC characters; context share is `100 * eval tokens / 4096`, i.e. how much of one 4096-token context would hold the whole held-out corpus. Per-document counts, standard deviations, and 2000-resample document-level bootstrap 95% CIs (seed 0) are recorded in the JSON.

**What the numbers show.**

- The same evaluation text needs 456 tokens under `o200k_base` and 555 under GPT-2, a 22% difference in sequence length and context consumption from the tokenizer alone (11.1% versus 13.6% of a 4096-token window) on this fixed corpus. With only five heterogeneous documents, the document-level bootstrap intervals are wide and overlapping (o200k `0.278 [0.201, 0.425]`; GPT-2 `0.338 [0.241, 0.506]` tokens/char), so treat the 22% as an exact observation about this corpus, not a population estimate.
- Structured rows and identifiers are where fragmentation concentrates. `csv_eval.csv` needs 147 tokens under both OpenAI encodings, 169 under BERT-cased, and 189 under Qwen3; its short-token rate is 63.9% under `o200k_base` and 87.3% under Qwen3. The identifier `POL-2026-000184` takes 7 tokens under `o200k_base`, `cl100k_base`, and GPT-2, 9 under BERT-cased, and 13 under Qwen3.
- Multilingual coverage differs sharply: the Russian word "Страхование" takes 3 tokens under `o200k_base`, 13 under GPT-2, and 22 under the tiny domain BPE. A tokenizer's training mixture matters more than the raw vocabulary size.
- The small domain tokenizers trained on only 1,424 characters actually perform worse on the held-out set: their effective vocabularies end at 255 and 435 tokens, they fragment heavily, and they do not cover OCR or multilingual examples. This is the expected outcome when a tokenizer is trained on too little or unrepresentative text. A domain tokenizer is a hypothesis to test on a representative corpus, not a default improvement.
- These results measure compression and fragmentation only. They do not show downstream quality or reasoning ability; the corpus is intentionally small so the script and results can be inspected and rerun. Two consecutive runs produced byte-identical results JSON after fixing the thread environment for the tokenizer trainers (`TOKENIZERS_PARALLELISM=false`, `RAYON_NUM_THREADS=1`).

To turn the experiment into a decision for your own domain, replace `corpus/manifest.json` with representative documents, keep the train/eval split disjoint, rerun the script, and then compare downstream task metrics from §19 and §20 on the candidate tokenizers. The protocol is: select representative slices (clean prose, tables, identifiers, numbers, OCR noise, multilingual); compare candidates under the same normalization and special-token settings; measure token count, tokens per character, fragmentation, and context consumption; verify decode round-trips; and only then test downstream accuracy, evidence localization, structured-output validity, and cost per accepted result.

### 2.10 Limitations and common misconceptions

- Fewer tokens do not automatically mean a better model. Fragmentation can be harmless, and a tokenizer that compresses text may still harm task accuracy.
- Larger vocabularies are not always better: they increase parameters, softmax cost, and the risk of undertrained tokens.
- Token boundaries do not necessarily correspond to semantic boundaries. A token is an optimization artifact, not a linguistic concept.
- Tokenizer efficiency does not guarantee better reasoning or better domain generalization.
- A tokenizer change can break compatibility with pretrained weights and must be treated as a model-level change.
- Aggressive Unicode normalization or whitespace rules can erase distinctions that matter for legal text, identifiers, or code.

> **Where the metaphor breaks.** Railcars have real physical labels and loading rules; tokens are integer indices produced by a statistical vocabulary. A shorter train in the yard has a fixed meaning, while fewer tokens in a language model only describe the encoding — not the quality of the result.

### 2.11 Notation used in this book

The same symbols recur across chapters. Unless a section states otherwise:

- \(n\) — sequence length; \(B\) — batch size; \(V\) — vocabulary size.
- \(d_{model}\) — model hidden width; \(h\) — number of query heads.
- \(d_k\) or \(d_{head}\) — dimension of one attention head.
- \(H_{kv}\) — number of key/value heads.
- \(L\) — number of Transformer layers.
- \(N_{ctx}\) — number of cached context tokens; \(b\) — bytes per cache element.
- \(X \in \mathbb{R}^{n \times d_{model}}\) — input token representations.
- \(E \in \mathbb{R}^{V \times d_{model}}\) — embedding table.
- \(W_Q, W_K, W_V, W_O\) — learned projection matrices.
- \(Q, K, V\) — query, key, and value matrices; \(A\) — attention weights; \(M\) — causal mask.
- \(T\) — distillation temperature (only in the distillation section).

### 2.12 Beyond text: multimodal tokenization

Text is the primary focus of this book, but modern omni models also process images, audio, and video. Those modalities are converted into sequences that a Transformer can consume, yet they are not tokenized by a text vocabulary. It is useful to see where the analogy holds and where it breaks.

![From modalities to model representations: text, image, audio, and video are encoded and projected into a shared representation space](assets/diagrams/modalities-to-representations.svg){#fig-modalities-representations}

#### 2.12.1 Image tokenization

An image is a pixel array rather than a sequence of words. A common vision Transformer (ViT) approach splits the image into a grid of non-overlapping patches — for example, a 224×224 image with 16×16 patches produces a 14×14 grid of 196 patches. Each patch is flattened and linearly projected into a vector of the model's hidden width, giving a sequence of visual embeddings; positional embeddings preserve the patch layout.

![Image patches and visual embeddings: patches are flattened, projected, and added to the visual token sequence](assets/diagrams/image-patches.svg){#fig-image-patches}

The visual sequence may be produced directly by a ViT-style encoder or by a separate vision encoder whose outputs are projected into the language model's representation space through a connector (an MLP, query-based resampler, or cross-attention adapter). High-resolution images are often handled by cropping or tiling into multiple patches/views, so one image can produce a variable number of visual tokens depending on resolution, patch size, and the number of crops. Visual patch embeddings are continuous projected vectors, not entries in the text tokenizer's vocabulary; their count is determined by geometry and encoder settings rather than subword merges.

#### 2.12.2 Audio tokenization

Audio arrives as a waveform: samples at a fixed rate (for example 16 kHz or 24 kHz), often resampled, normalized, and chunked before encoding. Many speech encoders compute spectrograms or mel-filterbank frames over short windows with a frame hop, then transform the frame sequence with a Conformer/Transformer or similar encoder. The encoder may downsample frames into a lower-rate sequence of continuous audio representations.

Audio can also be represented as discrete audio tokens, for example through a neural audio codec or vector quantization; this is useful for audio generation and for treating audio as a token sequence. Speech-to-text systems pass encoded audio through a connector into a language model that generates text tokens. Text-to-speech systems reverse the path: text or language-model activations condition an audio decoder or codec to produce discrete audio tokens and then a waveform. Audio inputs may be accompanied by speaker, language, or task markers represented as special embeddings or control tokens. As with images, audio tokens/frames are not directly interchangeable with text subword tokens.

#### 2.12.3 Video tokenization

Video is a sequence of frames, optionally with one or more audio tracks. A model samples frames at a chosen frame rate, encodes each sampled frame into visual patches/tokens (or uses a video encoder), and adds temporal information through timestamps, temporal positional embeddings, or pooling. Audio, when present, is encoded separately and synchronized with visual frames through timestamps.

Frame rate and resolution dominate context consumption: a 10-second clip sampled at 1 fps with 196 visual tokens per frame contributes 1,960 visual tokens; at 2 fps it contributes 3,920; a 30-second clip at 1 fps contributes 5,880 before any temporal pooling or audio tokens. Longer videos quickly exceed a moderate context window, so practical systems combine frame sampling, spatial pooling, token merging, and hierarchical encoders.

#### 2.12.4 Unified multimodal sequences

In one common unified-sequence design, text tokens, projected visual patch embeddings, audio representations, and video-frame representations are mapped to a compatible hidden width and processed in shared Transformer blocks. Modality markers and structural tokens (for example `<image>`, `</image>`, `<audio>`, `</audio>`, speaker markers, or timestamp fields) indicate boundaries and task semantics. Text and non-text representations can be interleaved in one context, as in the schematic below. This is one architectural pattern, not a requirement for every multimodal model: other systems use cross-attention between modality-specific encoders and a language model, resamplers or latent bottlenecks, modality-specific Transformer blocks, or combinations of these approaches.

![Interleaved multimodal sequence: text tokens mixed with image/audio markers and non-text representation blocks](assets/diagrams/interleaved-multimodal.svg){#fig-interleaved-multimodal}

A unified sequence does not imply identical tokenization mechanisms. Text uses discrete vocabulary IDs and embeddings; image patches are projected continuous vectors; audio may be continuous frames or discrete codec tokens; video combines sampled visual patches, temporal metadata, and possibly audio. The Transformer operates on the common vector width, while each modality keeps its own encoder, positional scheme, and marker conventions.

### 2.13 Tokenization in omni models

Omni models make these representation paths concrete. They are useful examples, not a substitute for each system's documentation:

| Model | Modalities and role | Why it is useful here |
|---|---|---|
| GPT-4o | Text, image, and audio input/output in one model; described in its system card | Illustrates a unified multimodal assistant and modality-specific safety evaluation |
| Qwen2.5-Omni | Text, image, audio, and video input with text and speech output; described in its technical report | Useful architectural example of audio input and speech-generation pathways alongside a language model |
| Gemini | Multimodal input and long-context processing; described in Gemini technical reports | Connects multimodal representations to long-context and mixed-modality reasoning discussions |

At a high level, these systems must convert each input modality into representations their downstream components can process. Depending on the model, the path may include modality-specific encoders, learned tokenizers or audio codecs, projection layers, resamplers, shared Transformer blocks, cross-attention, and specialized decoders. Do not infer that every named model uses all of these components, or that it uses the same internal design: public technical descriptions expose different levels of detail, and implementations evolve between releases. For domain SLM design, budget each modality's representation length explicitly rather than assuming text-token counts describe the whole input.

#### 2.13.1 A separate multimodal representation-budget exercise

The text-tokenizer experiment in §2.9 should not be merged with a universal multimodal score: text tokens, image patches, audio frames, and video-frame tokens are different units. Instead, the experiments directory includes a small, separate parameterized script, `experiments/run_multimodal_token_budget.py`, with results in `experiments/multimodal_token_budget_results.json`.

| Modality | What to measure | Example from the parameterized exercise |
|---|---|---|
| Text | Subword token count, fragmentation, tokens/character | §2.9: 456–607 tokens for the 1,641-character held-out corpus |
| Images | Visual tokens or patches per image | 224×224 with 16×16 patches: 196; 448×448 with 14×14 patches: 1,024; 896×896 with 14×14 patches: 4,096 |
| Audio | Representation length, duration, processing rate | 30 s at an illustrative 25 tokens/s: 750 encoder tokens; at 50 tokens/s: 1,500 |
| Video | Frames sampled, visual tokens, temporal coverage | 10 s at 1 fps with 196 tokens/frame: 1,960 visual tokens; at 2 fps: 3,920; 30 s at 1 fps: 5,880 |

The script makes its assumptions explicit (patch geometry, encoder token rate, frame sampling) and labels cross-modal values as not directly comparable. Use it to estimate context and memory budgets for your own encoders, then evaluate task quality separately.

#### 2.13.2 How multimodal representations enter attention

Once modality-specific inputs have been encoded, the model still needs mechanisms for information exchange. In a shared-sequence design, self-attention can operate over positions containing text and non-text vectors, subject to the model's attention mask and modality-specific positional or temporal information. A text position may therefore receive information from visual or audio positions when the architecture and mask permit it. In a cross-attention design, queries from one stream attend to keys and values from another stream; the streams need not be flattened into one interleaved sequence. Some architectures combine both patterns.

The key distinction is between **representation** and **interaction**: image patches, audio frames, or codec tokens describe how a modality enters the model; self-attention and cross-attention describe how information is exchanged after encoding. Chapter 3 discusses embeddings and positional information; Chapter 5 develops Q, K, V and self-attention. The head-specialization discussion in Chapters 15–16 and its GPT-2 experiment study text-only behavior, so their findings should not be read as evidence that multimodal models develop the same head patterns or causal roles. Those require model-specific multimodal probes and interventions.

## 3. Embeddings and Positional Information

After tokenization, the sequence of IDs enters an embedding table — a learned matrix:

\[
E \in \mathbb{R}^{V \times d_{model}}
\]

For each Token ID, a row vector of dimension \(d_{model}\) is retrieved:

\[
x_i = E[t_i]
\]

A vector is not a dictionary definition. It is a learned representation that the network gradually adjusts so that it is useful for the computations that follow.

Rail-yard analogy: every car has a standardized record card. The card does not contain a human story about the cargo; it contains a numeric code that the downstream processing stages know how to transform.

### 3.1 Position matters

If you feed the model the same tokens in a different order, the meaning can change. Therefore a Transformer must receive information about position.

Positional encoding options:
- absolute learned positional embeddings;
- sinusoidal positional encoding;
- relative positional representations;
- RoPE (Rotary Positional Embeddings), applied to the Q and K representations in architectures that use it;
- other model-specific schemes.

In RoPE, position affects the rotation of coordinate pairs in the Q and K vectors. This helps attention account for relative distances and token order.

Importantly, position is not necessarily added to the embedding in the same way in all modern models.

### 3.2 Dimensions

If the sequence length is \(n\) and the model width is \(d_{model}\), the input tensor typically has shape:

\[
X \in \mathbb{R}^{n \times d_{model}}
\]

The batch dimension is added separately. For batched inference, the shape is often \([B,n,d_{model}]\).

## 4. One Transformer Block: The Route Through the Yard

A Transformer is not a single attention operation. It is a sequence of blocks that alternate mechanisms for token interaction with positional and element-wise transformations.

A simplified decoder-only Transformer block:

![Decoder-only Transformer block: attention, normalization, feed-forward network, and residual paths](assets/diagrams/transformer-block.svg){#fig-transformer-block}

Depending on the model family, Pre-LN or another normalization scheme is used. Modern implementations may also include RMSNorm, gated FFN variants, RoPE, different attention variants, and additional optimizations.

### 4.1 Decoder-only model

Many generative LLMs use a decoder-only architecture. Each token can attend to previous tokens but not to future positions in the current sequence.

This is called causal or autoregressive attention.

### 4.2 Layers as sequential yard sections

Let the model have \(L\) Transformer layers. The output of one block becomes the input of the next:

\[
X^{(0)} \rightarrow X^{(1)} \rightarrow \cdots \rightarrow X^{(L)}
\]

Each layer transforms the contextual representations. This is not a set of independent yards, each looking only at the original text: later layers receive representations already transformed by earlier layers.

---

# Part II. Dispatch and Memory

## 5. Attention: How Railcars Find Each Other

Self-attention lets each token compute which information from other positions in the sequence is useful for its current representation.

For each token, three projections are created:

\[
Q=XW_Q, \qquad K=XW_K, \qquad V=XW_V
\]

where \(W_Q, W_K, W_V\) are learned parameter matrices.

![Paths from token representations through the Q, K, and V projections to scaled dot-product attention](assets/diagrams/attention-qkv.svg){#fig-attention-qkv}

Analogy:
- Query — what the current car "looks for" in the other cars;
- Key — the features by which other cars can be matched against that request;
- Value — the content that is aggregated when a match is found.

The metaphor is limited: there is no literal lookup in a catalogue inside the model. These are matrix operations on vectors.

### 5.1 Scaled dot-product attention

First, compatibility scores are computed:

\[
S=\frac{QK^T}{\sqrt{d_k}}
\]

Softmax then turns the scores into weights:

\[
A=softmax(S)
\]

The final representation is:

\[
O=AV
\]

In full:

\[
Attention(Q,K,V)=softmax\left(\frac{QK^T}{\sqrt{d_k}}\right)V
\]

Dividing by \(\sqrt{d_k}\) stabilizes the scale of the dot products, especially as the key dimension grows.

### 5.2 What the weights mean

If the attention weight for position \(j\) is large, its Value affects the output for the current position more strongly. But this does not prove that the model "considers" that position causally important, nor can we read a complete explanation of a decision from a single attention map.

Attention weights are a diagnostic signal, not a universal explanation of the model.

> **Where the metaphor breaks.** Dispatchers in a yard look up records and route cars; attention is a differentiable weighted average over learned vectors. A large weight means a larger contribution to the average, not an explicit rule or an audit trail.

## 6. QKV and Multi-Head Attention

In Multi-Head Attention, several attention heads perform separate projections. Each head has its own Q, K, and V spaces.

\[
head_i=Attention(XW_Q^i,XW_K^i,XW_V^i)
\]

The outputs are concatenated:

\[
MHA(X)=Concat(head_1,\ldots,head_h)W_O
\]

Analogy: several dispatcher teams analyze the train in parallel. Each gets its own feature set and can learn to account for different relationships. However, do not assign head 1 "grammar", head 2 "time", and head 3 "entities" in advance: such specialization is not guaranteed and must be investigated experimentally.

### 6.1 Head dimension

Often:

\[
d_{head}=d_{model}/h
\]

but the architecture may define other relationships. The number of query heads, KV heads, and head dimension are independent architectural parameters.

In particular, GQA and MQA decouple the KV head count and KV head dimension from the query head count. The formula \(d_{head}=d_{model}/h\) is a common MHA convention, not a universal law.

### 6.2 Why multiple heads

Multiple heads give the model several parallel subspaces for processing relationships. After concatenation and the output projection, their results are mixed.

More heads do not always mean better. What matters is model width, head dimension, data, optimization, and hardware implementation.

## 7. Causal Masking and One-Token-at-a-Time Generation

An autoregressive model must predict the next token without using future tokens as a hint.

For position \(i\), only positions \(j \le i\) are allowed. Future positions are masked before softmax.

The causal mask matrix has a lower-triangular structure. Forbidden positions are assigned a very large negative value (in the idealized notation, \(-\infty\)):

\[
A=softmax\left(\frac{QK^T}{\sqrt{d_k}}+M\right)
\]

where \(M_{ij}=0\) for allowed positions and \(-\infty\) for forbidden ones.

### 7.1 Next-token prediction

At the last position, the model produces logits over the full vocabulary:

\[
z = hW_{vocab}+b
\]

Some implementations omit the bias term \(b\), but the shape of the operation is the same.

Softmax is then applied:

\[
P(t_{next}|context)=softmax(z)
\]

The decoder chooses the next token according to a decoding strategy:
- greedy decoding;
- temperature sampling;
- top-k;
- nucleus/top-p;
- beam search in settings where it is appropriate (mainly encoder–decoder tasks such as translation).

After a token is chosen, it is appended to the context, and the loop repeats.

Rail-yard analogy: after processing the train, the system selects the next car to continue the sequence. But unlike a real yard, the model does not choose a route on a physical map — it chooses a token from a probability distribution.

> **Where the metaphor breaks.** The yard dispatches cars according to explicit rules and routes. Next-token prediction is sampling from a learned distribution; the "decision" exists only as numerical probabilities, and there is no hidden planner choosing a route.

## 8. KV Cache, MQA and GQA

During generation, the model repeatedly attends to previous context. Without caching, it would have to recompute keys and values for already processed tokens.

The KV Cache stores K and V from previous positions for every layer. When a new token is added, the model computes its new K and V and appends them to the cache.

![KV Cache growth during prefill and autoregressive decode steps](assets/diagrams/kv-cache.svg){#fig-kv-cache}

### 8.1 KV Cache memory formula

For a standard dense KV cache, the approximate memory for one request is:

\[
Memory \approx 2 \cdot L \cdot N_{ctx} \cdot H_{kv} \cdot d_{head} \cdot b
\]

where:
- 2 — Key and Value;
- \(L\) — number of layers;
- \(N_{ctx}\) — number of cached tokens;
- \(H_{kv}\) — number of KV heads;
- \(d_{head}\) — head dimension;
- \(b\) — bytes per element.

The formula omits metadata, alignment, temporary buffers, allocator overhead, and implementation details.

**Example 1 (extreme dense MHA configuration).** 32 layers, 32 KV heads, head dimension 128, context 128,000 tokens, FP16 (2 bytes):

\[
2\cdot32\cdot128000\cdot32\cdot128\cdot2
\]

This is about 62.5 GiB (roughly 67.1 GB) per request. It illustrates the scale only; it is not a universal profile of a real model.

**Example 2 (representative 8B-class GQA configuration).** 32 layers, 8 KV heads, head dimension 128, context 8,192 tokens, FP16 (2 bytes):

\[
2\cdot32\cdot8192\cdot8\cdot128\cdot2
\]

This is about 1 GiB per sequence. A corresponding configuration might use 32 query heads with \(32 \times 128 = 4096\) hidden width, while sharing each KV head across four query heads. Storing the cache in int8 would roughly halve these numbers, subject to runtime support.

### 8.2 MHA

In Multi-Head Attention, each query head has its own KV head. If there are 8 query heads, there are usually 8 KV heads.

### 8.3 MQA — Multi-Query Attention

All query heads share one Key and one Value:

- 8 Query Heads;
- 1 KV Head.

This drastically reduces the KV Cache and the volume of memory that must be read during decoding. The trade-off is more aggressive sharing of KV representations.

### 8.4 GQA — Grouped-Query Attention

Query heads are divided into groups. Within each group, several query heads use one KV head.

Example:

| Architecture | Query heads | KV heads | Query heads per KV head |
|---|---:|---:|---:|
| MHA | 8 | 8 | 1 |
| GQA | 8 | 4 | 2 |
| GQA | 8 | 2 | 4 |
| MQA | 8 | 1 | 8 |

![Attention-head sharing in MHA, GQA, and MQA](assets/diagrams/mha-mqa-gqa.svg){#fig-mha-mqa-gqa}

All else being equal, KV Cache size is proportional to the number of KV heads. GQA is a practical compromise between the efficiency of MQA and the greater independence of MHA.

### 8.5 What is actually optimized

MQA/GQA do not automatically reduce FFN parameter count or the size of the whole model. They reduce the number of stored KV heads and the associated cache and memory-read costs.

When choosing an architecture, evaluate quality on the target tasks, latency, throughput, batch size, context length, and hardware support.

> **Where the metaphor breaks.** Dispatchers' logs in a yard are a shared archive, but the KV Cache is a per-layer, per-sequence tensor with a precisely computed memory footprint. MQA/GQA change which heads share that tensor; they are not a scheduling policy.

## 9. FlashAttention, PagedAttention and Memory Management

These techniques are often mentioned together with GQA, but they solve different problems.

### 9.1 FlashAttention

FlashAttention is an exact attention algorithm that optimizes data movement between GPU memory levels and avoids materializing the full large attention matrix in global memory.

Analogy: the dispatcher does not dump all the record cards of all cars onto one giant table. It processes them in blocks, keeping working data closer to the compute unit.

FlashAttention is not a new QKV variant and does not replace attention. It changes the way attention is computed.

### 9.2 PagedAttention

PagedAttention, known from vLLM, organizes the KV Cache into blocks that can be allocated and placed flexibly, reducing fragmentation and allowing many sequences to be served more efficiently.

Analogy: the yard does not need to reserve a long continuous track in advance for every possible train. Space is allocated in pages as the train grows.

### 9.3 Comparison

| Technique | Main goal |
|---|---|
| MQA | Fewer KV heads |
| GQA | Grouped sharing of KV |
| FlashAttention | Compute attention and move data more efficiently |
| PagedAttention | Allocate KV Cache more efficiently |
| KV quantization | Reduce bytes per cache element |
| Sliding-window attention | Limit the accessible context in applicable layers |

These techniques can be combined when the model and runtime support them.

## 10. FFN, Residual Connections and LayerNorm

Attention mixes information between positions. But a Transformer block also contains another major component — a Feed-Forward Network (FFN) — which applies a nonlinear transformation to each token's representation independently.

Simplified FFN:

\[
FFN(x)=W_2\,\sigma(W_1x+b_1)+b_2
\]

Modern models often use gated variants, such as SwiGLU:

\[
FFN(x)=W_{down}(SiLU(W_{gate}x)\odot W_{up}x)
\]

where \(\odot\) is element-wise multiplication.

Rail-yard analogy: after the dispatcher has gathered the relevant information, each car goes through a separate record-processing section — a feature transformation. Unlike attention, a standard FFN does not directly mix positions of different tokens.

### 10.1 Residual connection

A residual connection adds the original representation to the result of the transformation:

\[
y=x+F(x)
\]

This bypass path lets information and gradients pass through a deep network more reliably.

Analogy: after a processing section, the original record card is preserved, and new information is added to it rather than completely replacing it.

### 10.2 LayerNorm and RMSNorm

Normalization stabilizes the scale of activations. Variants include LayerNorm and RMSNorm.

Simplified RMSNorm scales a vector by its root-mean-square magnitude:

\[
RMSNorm(x)=\frac{x}{\sqrt{mean(x^2)+\epsilon}}\odot g
\]

where the mean is taken over the feature dimension of each vector, and \(g\) is a learned per-feature scale.

Real implementations account for vector dimension, scale parameters, and compute precision.

### 10.3 Pre-LN and Post-LN

In Pre-LN, normalization is applied before the sublayer; in Post-LN, it is applied after. The exact scheme affects training and the stability of deep models. When reading an architecture, check the specific implementation rather than assuming a universal order.

> **Where the metaphor breaks.** A record card being revised by hand is serial and interpretable; an FFN is a learned nonlinear map over a vector, and normalization rescales every feature according to running statistics. The "bypass track" is element-wise addition, not a physical route.

---

# Part III. Designing an Efficient Model

## 11. Measuring Computational Cost

Making a model smaller is not the same as making it faster. Account separately for:
- parameter count;
- FLOPs and actual GPU utilization;
- weight memory;
- activation memory during training;
- KV Cache during inference;
- memory read speed;
- batch size;
- prompt and output length;
- tokenization, prefill, and decode time;
- queues, network latency, and concurrency.

### 11.1 Prefill and decode

**Prefill** is processing the input prompt. Here the model processes many tokens in parallel and builds the KV Cache.

**Decode** is sequential generation of new tokens. Each step uses the accumulated KV Cache and appends new K/V.

These phases have different load profiles. A large context can make prefill expensive; long generation and many concurrent sessions increase KV Cache requirements and decode throughput pressure.

### 11.2 Do not optimize a single metric

For an applied SLM, the most important number is the cost per accepted correct result, not just tokens/sec.

Recommended metrics:
- task accuracy / F1;
- per-class precision and recall;
- exact match or structural validity;
- evidence span precision/recall;
- abstention correctness rate;
- p50/p95 latency;
- tokens/sec;
- peak VRAM;
- throughput at realistic concurrency;
- cost per accepted correct result.

These metrics correspond to the evaluation protocol in §19 and the experiment plan in §20.

## 12. Quantization and Pruning

### 12.1 Quantization

Quantization represents weights and/or activations with fewer bits.

For example, FP16 uses 16 bits per value, INT8 uses 8 bits, and 4-bit formats use about 4 bits per packed value plus metadata.

Analogy: instead of a detailed paper record card, each car receives a compact code. It takes less space, but the encoding must retain enough information for decision-making.

Approaches:
- PTQ (post-training quantization): after training;
- QAT (quantization-aware training): training with quantization in mind;
- weight-only quantization;
- quantization of weights and activations;
- KV cache quantization.

Quantization does not guarantee speedup on any hardware: a suitable kernel, format, and hardware support are required. Common LLM 4-bit methods include GPTQ and AWQ; compare them under the same evaluation protocol.

### 12.2 Pruning

Pruning removes or zeros out parameters/structures that can be excluded with acceptable quality loss.

Variants:
- unstructured pruning — individual weights;
- structured pruning — channels, neurons, heads, blocks;
- N:M sparsity — a fixed number of non-zero weights per group;
- layer dropping — removing layers in research settings.

Analogy: the yard removes rarely used tracks or equipment. Removing random sleepers will not make the train faster. A gain appears when the hardware can exploit structured sparsity efficiently.

### 12.3 Pruning attention heads

Removing a head is possible after measuring its contribution and checking quality. But a small attention output magnitude or a small gradient on one dataset is not sufficient proof that a head is unnecessary.

Check:
1. contribution to target metrics;
2. robustness across multiple datasets and templates;
3. interaction with other heads;
4. hardware gain after export;
5. quality after fine-tuning recovery.

### 12.4 Experiment order

A practical order:
1. Fix the base model and benchmark.
2. Measure latency, throughput, VRAM, and quality.
3. Test weight quantization.
4. Test KV cache quantization if the cache is the bottleneck.
5. Explore structural pruning.
6. Run recovery fine-tuning.
7. Compare cost and quality on identical hardware.

> **Where the metaphor breaks.** Compressing or removing equipment in a yard is a one-time physical change. Quantization and pruning change numerical representations and may require retraining, special kernels, and revalidation on the exact deployment stack.

---

# Part IV. Turning a General Model into a Specialist

## 13. Knowledge Distillation

Knowledge distillation transfers the behavior of a larger teacher model into a smaller student model.

Analogy: an experienced central yard trains a compact regional yard. It does not copy all the equipment and all the processes; it transfers the skills needed for a specific set of tasks.

### 13.1 Teacher and student

The teacher generates target signals:
- hard labels;
- logits;
- probability distributions;
- intermediate representations;
- explanations or structured answers that are then verified;
- synthetic examples with controlled variations.

The student learns to reproduce the desired behavior with fewer parameters or lower computational cost.

### 13.2 Distillation loss

For classification, a combination of hard-label loss and soft-target loss is often used:

\[
L=\alpha L_{CE}(y,p_s)+(1-\alpha)T^2 KL(p_t^T\|p_s^T)
\]

where:
- \(p_t^T\) — teacher distribution with temperature \(T\);
- \(p_s^T\) — student distribution;
- \(KL\) — Kullback–Leibler divergence;
- \(\alpha\) — weight of the hard labels.

For generative LLMs, token-level distillation and other objectives are used. The formula depends on whether teacher logits are available and how the student context is formed.

### 13.3 What to distill for a domain SLM

For fact extraction from documents, it is more useful to distill verifiable behavior rather than free-form style:
- correct classification;
- selecting a candidate from a bounded set;
- locating evidence;
- separating positive / negative / unknown;
- complying with a JSON/schema contract;
- refusing to assert when evidence is insufficient.

The teacher is not a source of truth. Its answers may contain errors, so synthetic labels require rules, filters, independent verification, and selective expert review.

### 13.4 Synthetic data flywheel

1. Define the ontology/task contract.
2. Create real or synthetic scenarios with known ground truth.
3. Generate documents and variations.
4. Obtain teacher predictions.
5. Verify schema, evidence, and consistency.
6. Remove duplicates and questionable examples.
7. Split train/validation/test by scenarios and templates.
8. Train the student.
9. Evaluate on an independent set that was not used to select teacher prompts.

## 14. Fine-Tuning, LoRA and QLoRA

Fine-tuning continues training a base model on a task or domain. It can change all weights or only a small trainable part.

### 14.1 Full fine-tuning

All or almost all parameters are updated. This is flexible but requires more memory for weights, gradients, and optimizer states.

### 14.2 LoRA

Low-Rank Adaptation freezes the base weights and trains low-rank updates:

\[
W'=W+\Delta W, \qquad \Delta W=BA
\]

where the ranks of matrices A and B are much smaller than the original dimensions. In practice, the update is usually scaled by a factor related to the configured rank and alpha.

Advantages:
- fewer trainable parameters;
- lower memory requirements;
- convenient storage of multiple domain adapters;
- the ability to compare specializations on a shared base.

### 14.3 QLoRA

QLoRA combines a quantized base model with trainable LoRA adapters. Base weights are stored at low precision, while adapters are trained in a suitable precision.

Important: QLoRA reduces memory requirements but does not remove the need to control quality, library versions, quantization format, and merge/deploy compatibility.

### 14.4 When fine-tuning is actually needed

Fine-tuning is useful when a task requires stable behavior that is hard to obtain from prompt engineering alone:
- strict output format;
- specific labels and ontology;
- domain terminology;
- reproducible evidence localization;
- specialized classification;
- a bounded set of operations.

Do not fine-tune a model merely to memorize volatile reference data or documents. For up-to-date facts, retrieval, database lookup, or ontology-backed context is usually better.

## 15. How Attention Heads Develop Specialization

Nobody assigns an attention head the task of recognizing negation, tracking entities, or identifying semantic relationships. Yet trained Transformers contain heads whose behavior looks strikingly specialized. How do such patterns arise from optimization?

This chapter keeps three ideas separate:

1. **Emergence** — how training produces different head behaviors from initially similar components.
2. **Specialization** — which patterns or relationships a head becomes sensitive to.
3. **Causal function** — whether the model actually depends on that head for a particular capability.

Conflating these three leads to overconfident stories about what a head "does". A head may show a measurable pattern (specialization) without being necessary for the capability (causal function), and a pattern may emerge from training dynamics without corresponding to a human-named linguistic concept.

### 15.1 The starting point: no predefined roles

At initialization, a Transformer has no built-in notion of syntax, negation, or coreference. The projection matrices \(W_Q^i, W_K^i, W_V^i\) for each head are initialized randomly (often with small-scale distributions), and all heads share the same general architectural purpose: transform token representations and produce an attention-weighted output.

![Initially uncommitted heads: projection matrices start with random weights and no predefined semantic roles](assets/diagrams/initially-uncommitted-heads.svg){#fig-initially-uncommitted-heads}

Different heads do not initially have semantic or syntactic identities. Their randomness is a symmetry-breaking device, not a role assignment. What makes them diverge is the shared training objective — usually next-token prediction — applied to non-random data.

### 15.2 How gradients shape attention heads

A single training step runs roughly as follows:

1. **Forward pass.** Input token representations produce queries, keys, and values through the learned projections; attention mixes values across positions; the output projection and FFN transform the result.
2. **Prediction error.** The model predicts a distribution over the next token and compares it with the observed token, producing a loss.
3. **Backward pass.** Gradients propagate back through the output layer, FFN, attention, and projections, updating \(W_Q, W_K, W_V\) and \(W_O\), as well as the token embeddings.
4. **Reinforcement.** Weight changes make relationships and features that helped predict the next token more likely to be used again — not only at the current position, but across other examples that share similar structure.

![Specialization through learning: training examples, forward pass, prediction error, gradients, and updated attention patterns](assets/diagrams/specialization-learning.svg){#fig-specialization-learning}

Different heads receive different gradients because their randomly initialized projections produce different attention patterns on the same input. A head that happens to attend to a useful local or long-range relationship contributes to reducing the loss and receives a signal to strengthen that behavior. This is a feedback loop between data, optimization, and architecture, not an explicit curriculum assigning roles.

### 15.3 How specialization emerges

A conceptual sequence helps explain the process:

1. Random initialization creates slightly different responses across heads.
2. Training examples repeatedly expose the model to recurring linguistic and structural patterns.
3. Gradient descent reinforces attention and representation patterns that reduce prediction error.
4. Heads become increasingly sensitive to particular relationships or token configurations.
5. The residual stream and downstream layers learn to use their outputs in useful combinations.
6. Specialization becomes measurable, although it may remain distributed and context-dependent.

These stages are a conceptual tendency, not a universal chronological law. Some heads may specialize early on simple positional patterns; others may only become distinguishable after substantial training. Different random seeds, data orders, and initializations can produce different head-level patterns with similar overall model quality.

### 15.4 What different heads may learn to recognize

Observed head behavior can be grouped into illustrative categories. These are not fixed head types, and many heads combine several behaviors:

| Observed behavior | Possible function |
|---|---|
| Local attention | Nearby words and phrase structure |
| Positional attention | Previous- or next-token relationships |
| Syntactic relationships | Subject, verb, object dependencies |
| Semantic relationships | Entities, attributes, and contextual meaning |
| Coreference | References to previously mentioned entities |
| Negation | Relationships involving negative expressions |
| Delimiters | Sentence, paragraph, or structural boundaries |
| Induction patterns | Repeated sequences and continuation patterns |

![Emergent attention patterns: a sentence with illustrative local, syntactic, negation, and semantic attention links](assets/diagrams/emergent-attention-patterns.svg){#fig-emergent-attention-patterns}

These behaviors can overlap and vary by layer and context. A head labeled "negation" on one dataset may respond to punctuation, scope, or repetition on another. The label describes an observed correlation under a specific experiment, not an intrinsic capability.

### 15.5 Why some heads appear semantic and others focus on details

Head behavior often follows broad layer and depth tendencies:

- **Early layers** may emphasize local token features, positional patterns, and low-level surface structure.
- **Middle layers** may combine these features into syntactic and relational patterns.
- **Later layers** may integrate context, task-relevant evidence, and longer-range dependencies.

These tendencies are not guarantees. Long-range attention can appear early, and local details remain important in later layers. Semantic processing is not confined to a single head: several heads can cooperate to represent one concept, and a head that looks simple in isolation may contribute to complex downstream behavior through its interaction with other heads and residual streams.

### 15.6 Competition, cooperation and redundancy

Heads do not operate as independent modules with isolated outputs. Their outputs are concatenated, projected through \(W_O\), and added to the residual stream, where subsequent layers combine them.

![Cooperation between heads: head outputs are concatenated, projected through W_O, and added to the residual stream](assets/diagrams/heads-cooperation.svg){#fig-heads-cooperation}

Consequences:

- Heads can develop overlapping functions.
- Several heads can share responsibility for one relationship, providing redundancy.
- Heads compete implicitly for useful representational directions in the residual stream and output projection.
- Removing one head sometimes has little effect, because other heads and layers compensate.
- A group of individually weak heads may collectively matter more than any single head's ablation score suggests.

This redundancy makes interpretation harder: a head's contribution cannot be read from its attention map alone, and ablation results depend on what else remains in the network.

### 15.7 How specialization evolves during training

Training tends to move from broad, generic patterns toward more structured behavior:

- **Early training:** basic token and positional patterns; the model is distributing attention and stabilizing representations.
- **Intermediate training:** recurring syntactic and structural relationships become reinforced.
- **Later training:** more contextual and task-relevant behavior appears as the model fits the training distribution and learns to use longer-range information.

Training data composition, model scale, duration, and regularization all change this trajectory. Fine-tuning and domain adaptation can modify existing specialization — reinforcing some heads, reallocating others, or disrupting patterns that no longer help the objective. Because checkpoints differ, head-level claims should name the checkpoint, dataset, and analysis protocol.

### 15.8 What changes in domain-specific SLMs

Domain-specific corpora influence attention patterns as much as they influence other parameters:

- Legal, financial, technical, or medical text may contain repeated document structures, clause patterns, tables, and identifiers that reward particular attention behaviors.
- Fine-tuning can reinforce attention to headings, definitions, exceptions, and evidence spans — or destroy previously useful generic behavior if the dataset is narrow or noisy.
- Repeated templates can encourage shortcut heads that attend to formatting or boilerplate rather than substantive content.
- Domain specialization does not necessarily mean creating dedicated semantic heads. It often appears as a shift in weights, data distributions, and which existing heads matter for the task.

This is why domain adaptation is a model-level and data-level problem, not a head-level label assignment. Chapter 16 describes how to measure head behavior experimentally; §17 connects the analysis to SLM design decisions.

### 15.9 How to investigate specialization experimentally

Useful methods include:

- **Attention maps and activation analysis** to observe where heads send and receive information.
- **Controlled datasets** with semantic and structural variations (for example, negation pairs or distractor distances).
- **Head ablation** to test whether removing a head changes loss or task metrics.
- **Activation patching and steering** to test causal effects under controlled interventions.
- **Stability checks** across examples, layers, random seeds, and model checkpoints.

Visual interpretation is a starting point, not proof of causal function. A head that attends to a token type may simply track frequency, position, or a correlated cue. The next chapter turns these methods into a step-by-step detection protocol and a worked experiment on GPT-2 small (§16.3).

### 15.10 Limitations: specialization is not understanding

- Attention weights are not explanations of model decisions.
- A head's apparent function can be context-dependent.
- Distributed computation makes single-head interpretations incomplete.
- GQA/MQA complicate independent KV-head interpretations because several query heads share KV representations.
- Correlation between attention and task behavior does not establish causal responsibility.
- Emergence of a pattern during training does not guarantee that the pattern matches a human linguistic concept.

> **Where the metaphor breaks.** Dispatcher posts in a yard acquire habits through experience, but the yard has explicit operating procedures and observable actions. Attention heads have no job descriptions; "specialization" is a statistical pattern that emerges from optimization and must be tested experimentally.

## 16. Detecting and Measuring Head Specialization

Chapter 15 described how head-level patterns can emerge during training. This chapter turns those observations into an experimental protocol. A useful analogy: different dispatcher posts may gradually develop stable working habits. But you cannot declare from a single log that a post "is responsible for dates" or "understands negation". You need experiments.

### 16.1 What can be measured

- distributions of attention weights over token types;
- distances between the positions attended to;
- attention to delimiters, headings, entities, numbers, and negations;
- activation statistics for a head's output;
- the change in loss when a specific head is ablated;
- causal effect under patching/intervention;
- stability of the pattern across layers, examples, and random seeds.

### 16.2 Detection protocol

**Step 1. State a hypothesis.** For example: "a head in later layers more often uses negation markers when classifying coverage".

**Step 2. Create a controlled dataset.** Pairs differ by one factor: presence of negation, distance to the entity, sentence order, document type.

**Step 3. Collect telemetry.** Save head-level attention/activations on fixed examples.

**Step 4. Run ablation.** Replace the output of the selected head with zero or another control value and measure the change in loss/metrics.

**Step 5. Perform a causal intervention.** Activation patching or steering can test causal role, but requires careful design and control interventions.

**Step 6. Repeat on independent data.** Exclude artifacts of template, length, and position.

### 16.3 Worked experiment: probing GPT-2 attention heads

The book includes a reproducible experiment that implements this protocol on GPT-2 small (124M parameters, 12 layers × 12 heads, head dimension 64) using CPU-only PyTorch and eager attention so that attention weights are explicit. It tests two narrow hypotheses on controlled examples, then measures ablation and activation-patching effects.

**Setup.** The script is `books/companions/llm-explained-visually/experiments/run_attention_head_experiment.py`; install dependencies as described in `experiments/README.md`. The model revision is `607a30d783dfa663caf39e06633721c8d4cfcd7e` (recorded for both model and tokenizer), the random seed is 0, and CPU inference uses eager attention with four torch threads. Full outputs, probe texts, per-pattern margins, package versions (`torch` 2.16.0+cpu, `transformers` 5.27.1, `huggingface_hub` 2.8.0), and command text are recorded in `experiments/attention_head_experiment_results.json`; two consecutive runs produced byte-identical results JSON.

- **Previous-token hypothesis.** On eight short policy-domain English sentences, measure the average attention weight from each position to the immediately preceding position.
- **Induction hypothesis.** Construct eight repeated four-word patterns, for example `red green blue yellow red green blue`. The final token (`blue`) recurs earlier; the token after its earlier occurrence (`yellow`) is the induction target. Measure attention from the final position to that target position. A corrupted version replaces `yellow` with a distractor word, and we compare the logit margin between target and distractor before and after ablation or patching.
- **Controls.** Track average next-token negative log-likelihood (NLL) on nine short held-out sentences (the eight previous-token probes plus one extra sentence) that do not use the repeated-pattern construction; also include a layer-0 head-0 ablation as a general-purpose control. Uncertainty over the probe examples is summarized with population standard deviations and 2000-resample bootstrap 95% CIs (seed 0).

**Attention rankings.** Across all 144 heads, the top mean scores for each probe are (mean ± standard deviation across probe examples):

| Probe | Top heads (layer `L`, head `H`: mean attention ± std across probes) |
|---|---|
| Previous-token | L4H11: 0.9978 ± 0.0048; L2H2: 0.5604 ± 0.0398; L3H7: 0.4583 ± 0.0378; L2H9: 0.4271 ± 0.0189; L3H2: 0.4258 ± 0.0280 |
| Induction | L5H1: 0.5651 ± 0.2919; L5H5: 0.5429 ± 0.1949; L7H10: 0.4550 ± 0.2367; L6H9: 0.4491 ± 0.2216; L5H8: 0.2096 ± 0.1173 |

L4H11 is an almost pure previous-token head on these probes. Induction attention concentrates in layers 5–7 and is distributed across several heads, with large variance across patterns.

**Head ablation.** Zeroing a head's output before the attention output projection gives the following results (baseline induction target probability 0.1725, target NLL 2.0378, control NLL 4.8929). Δ target probability includes the population standard deviation and bootstrap 95% CI across the eight patterns:

| Ablated heads | Mean target probability | Δ target probability (std; 95% CI) | Δ target NLL | Δ control NLL |
|---|---:|---:|---:|---:|
| Previous-token L4H11 | 0.1858 | +0.0133 (0.0220; [+0.0003, +0.0307]) | −0.1066 | −0.0016 |
| Induction L5H1 | 0.1849 | +0.0124 (0.0385; [−0.0102, +0.0419]) | −0.0794 | +0.0180 |
| Top-2 induction L5H1 + L5H5 | 0.1568 | −0.0157 (0.0952; [−0.0779, +0.0501]) | −0.0838 | +0.0934 |
| Top-4 induction L5H1 + L5H5 + L7H10 + L6H9 | 0.0864 | −0.0861 (0.1099; [−0.1623, −0.0139]) | +0.7279 | +0.2554 |
| Control L0H0 | 0.1649 | −0.0076 (0.0246; [−0.0264, +0.0057]) | +0.0077 | +0.2694 |

Ablating the single top induction head (L5H1) barely changes the induction target; its confidence interval includes zero, so this probe set does not establish a single-head causal effect for L5H1. The top-2 ablation also has a confidence interval crossing zero because per-pattern variance is high. Ablating the top-4 induction heads gives the clearest effect: target probability drops from 0.1725 to 0.0864 (95% CI for the change excludes zero) and target NLL rises by +0.7279, while control NLL rises less (+0.2554). This supports collective/redundant contribution rather than a unique single head. The L0H0 control hurts ordinary control sentences more than induction prompts, reminding us that a head's importance is task-dependent.

**Activation patching.** For each induction prompt, we record the selected head's output slice at the final position on the clean prompt and inject it into the corrupted prompt at the same position. Averaged over the eight patterns:

| Patched head | Clean margin | Corrupted margin | Patched margin | Mean restoration (std; 95% CI) |
|---|---:|---:|---:|---:|
| Induction L5H1 | +4.143 | −3.839 | −3.328 | +7.7% (3.7%; [+5.3%, +10.3%]) |
| Previous-token L4H11 | +4.143 | −3.839 | −3.858 | −0.3% (0.5%; [−0.6%, +0.0%]) |

The induction head's clean output partially restores the target-minus-distractor margin (7.7% of the clean-corrupted gap, 95% CI 5.3–10.3%), while the previous-token head has essentially no effect. This is evidence of a measurable causal contribution of L5H1 under this experiment's model, probes, and patching position — not proof that L5H1 is universally an induction head. The restoration is incomplete and the ablation results show distributed redundancy; different checkpoints, prompts, or tokenization could change the magnitude or even the sign of the effect.

**Interpretation and limits.** The experiment illustrates the chapter's core distinction: L4H11 shows strong behavioral specialization (previous-token attention) without a measurable causal effect on this induction probe; L5H1 shows induction specialization and a partial causal effect under patching, while single-head ablation is masked by redundant heads; top-4 ablation shows a group effect with high per-pattern variance. Statistical confidence is limited by eight synthetic patterns and one random seed, and bootstrap intervals describe only variation across these probes — not generalization to new domains. Repeat the protocol on multiple seeds, checkpoints, model families, and a larger controlled dataset before drawing conclusions about a production model; GQA/MQA models require extra care because query heads share KV representations.

### 16.4 Limits of interpretation

- Attention weights are not an explanation.
- One head can participate in several functions.
- One function can be distributed across many heads.
- Ablation can disrupt the activation distribution.
- Observed specialization does not always transfer to another domain.
- In some architectures, individual heads do not have independent KV representations (for example, GQA groups share KV).

Head specialization detection is a research tool. Its result should be a testable hypothesis and a set of measurements, not a neat legend assigning a role to every head.

> **Where the metaphor breaks.** Dispatcher posts in a yard have explicit job descriptions. Attention heads have no assigned job titles; "specialization" is a statistical pattern observed under a specific dataset and intervention protocol.

## 17. Domain Adaptation and SLM Design

An SLM is not just an LLM with fewer parameters. A specialized small model should have a narrow task, controlled context, a clear output contract, and measurable economics.

### 17.1 Define the boundaries of specialization

Example task:
- input: an insurance policy excerpt and an ontology;
- action: determine whether the excerpt supports a given coverage candidate;
- output: positive / negative / unknown, evidence quote, offsets, confidence/abstention signal;
- admission: deterministic schema, ontology, and evidence validation.

### 17.2 Separate knowledge from behavior

- Stable behavior and format — fine-tuning.
- Changing documents and reference data — retrieval.
- Business entities and relationships — ontology/graph.
- Permissions and allowed actions — policy engine.
- Evidence and schema verification — deterministic validators.

The model proposes a candidate, but it is not a source of truth and must not write unverified facts into a canonical graph on its own.

### 17.3 Reference architecture

![Document processing pipeline from ingestion through parsing, chunking, retrieval, SLM inference, validation, and the human/policy gate](assets/diagrams/document-pipeline.svg){#fig-document-pipeline}

When something is ambiguous — abstain or escalate to a stronger model/expert.

### 17.4 Choosing model size

Do not start from the assumption that "smaller is always better". Compare several candidates on the same task and the same protocol. Consider:
- quality on every class;
- cost of errors;
- evidence fidelity;
- context length;
- latency and concurrency;
- VRAM and deployment requirements;
- robustness to OCR noise and new templates.

---

# Part V. Operations and Practicum

## 18. Full Document Processing Cycle: The Whole Yard

Consider a document containing a coverage clause, an exclusion, and a reference to a definition in another section.

### 18.1 Intake

A PDF, DOCX, HTML file, or image enters the ingestion pipeline. The system extracts text, tables, coordinates, pages, and metadata. OCR can make mistakes, so the provenance of every fragment must be preserved.

### 18.2 Splitting into railcars

Text is normalized and split into chunks. Chunking respects document structure, headings, tables, and references. Each fragment receives an identifier and provenance.

### 18.3 Tokenization and embedding

Each chunk becomes Token IDs and then vector representations. Positional information preserves order. Retrieval may use separate embedding models — these are not the same as token embeddings inside a generative Transformer.

### 18.4 Context and dispatch

The prompt includes the task, ontology scope, candidate entities, relevant fragments, and the answer format. The SLM applies Transformer layers, attention, FFN, and produces a distribution over the next token.

### 18.5 Output and verification

The model emits a structured candidate assertion. Deterministic components check:
- compliance with the schema;
- existence of ontology identifiers;
- presence of evidence;
- exact match of the quote against the source text;
- correctness of offsets and provenance;
- consistency;
- admissibility of the next action.

### 18.6 Handling uncertainty

If evidence is missing, contradictory, or insufficient to distinguish unknown from negative, the system must not force a class. It needs abstention, a repeated retrieval, or human review.

### 18.7 The yard does not end with generation

The next token is not a finished business decision. Generation completes the language model's work, but not the governance pipeline. Validation, authorization, audit, and lifecycle management remain separate components.

## 19. Quality Evaluation, Risks and Reproducibility

### 19.1 Dataset design

Split train/validation/test by scenario, source document, template, and source. If fragments of one document land in different splits, leakage occurs.

### 19.2 Metrics

For classification:
- precision, recall, F1;
- confusion matrix;
- per-class metrics;
- calibration and abstention quality.

For evidence:
- exact span match;
- containment;
- token-level precision/recall;
- page/section localization;
- provenance validity.

Containment and exact equality are different metrics. If a model quotes an entire paragraph containing the correct sentence, containment may succeed while exact match fails.

For operations:
- p50/p95 latency;
- prefill and decode latency;
- throughput;
- peak memory;
- concurrency;
- cost per accepted correct result.

These metrics feed the architecture experiments in §20 and the cost model in §11.2.

### 19.3 Do not tune the test set

A sealed test set is not used to tune prompts, hyperparameters, or checkpoint selection. If the test set has been inspected and used to change the system, it is no longer independent.

Create a new benchmark version for the next cycle and record hashes of:
- corpus;
- ontology;
- task contract;
- prompts;
- tokenizer;
- base model revision;
- adapter/checkpoint;
- inference runtime;
- evaluator;
- output artifacts.

### 19.4 Safety and governance

Especially in insurance, medicine, banking, and law:
- the model must not replace expert judgment;
- the unknown must be distinct from the negative;
- every assertion must be tied to evidence;
- high-risk actions require separate authorization;
- personal data and document access are controlled outside the model;
- an audit trail must preserve inputs, versions, and results.

## 20. Architecture Practicum: Choose and Train an SLM

Below is a baseline experiment plan for a domain document task.

### Stage A. Task contract

Fix:
1. input format;
2. unit of processing;
3. ontology and allowed classes;
4. output format;
5. evidence requirements;
6. abstention conditions;
7. consequences of errors.

### Stage B. Baselines

Compare:
- rules and search;
- prompt-only on the base model;
- a stronger teacher model;
- a small base model without fine-tuning;
- retrieval + SLM.

### Stage C. Data preparation

- use ground truth, not only teacher labels;
- create difficult negative and unknown examples;
- include paraphrase, distractors, conflicts, OCR noise;
- split data by scenario;
- maintain data lineage.

### Stage D. Training

Choose one of the routes:
- supervised fine-tuning;
- LoRA/QLoRA;
- distillation;
- distillation + LoRA;
- pruning/quantization after training.

Change one major factor per experiment; otherwise the source of an effect is hard to identify.

### Stage E. Evaluation

Compare models on the same independent set. Check:
- quality;
- evidence;
- unknown cases;
- robustness;
- latency;
- memory;
- throughput;
- cost per accepted correct assertion.

### Stage F. Deployment

- freeze the checkpoint and tokenizer;
- package the inference runtime;
- set input/output length limits;
- configure batching and KV cache;
- validate structured output;
- add drift monitoring and escalation;
- keep rollback available.

### Example experiment matrix

| Experiment | Change | What we test |
|---|---|---|
| E0 | Base model + prompt | Baseline |
| E1 | LoRA SFT | Behavior stability |
| E2 | Teacher distillation | Skill transfer |
| E3 | Distillation + LoRA | Combined effect |
| E4 | 8-bit / 4-bit weights | Memory savings and quality |
| E5 | KV quantization | Long context and concurrency |
| E6 | Structured pruning | Real runtime gain |
| E7 | GQA/MQA model candidate | Memory and decode throughput |

Not every experiment applies to an existing model: for example, the number of KV heads is an architectural property of the checkpoint and cannot simply be switched in the inference config without changing weights/architecture and retraining accordingly.

## 21. Glossary and Further Reading

**Abstention** — the model's refusal to assert a class or fact when evidence is insufficient or contradictory.

**Ablation** — removing or zeroing a component's contribution (for example a head's output) and measuring the change in model behavior or loss.

**Activation** — an intermediate numerical representation produced during the forward pass.

**Activation patching** — replacing a component's activation from one run (for example a clean prompt) with the activation from another run (for example a corrupted prompt) to test causal influence.

**Attention head** — a separate projection branch of the attention mechanism.

**Autoregressive generation** — generating the next token conditioned on previous tokens.

**BPE (Byte Pair Encoding)** — a subword tokenization method that iteratively merges frequent adjacent units to build a vocabulary.

**Benchmark** — a fixed evaluation suite with a defined dataset, protocol, and metrics.

**Byte-level BPE** — a BPE variant that operates on UTF-8 bytes, allowing arbitrary text to be represented without a hard unknown token.

**Causal function** — whether a model actually depends on a particular component (such as an attention head) for a capability, as distinct from a correlation observed in its behavior.

**Causal mask** — a constraint that blocks access to future positions.

**Decode** — sequential generation of new tokens using the KV Cache.

**Distillation** — training a student model using signals from a teacher model.

**Embedding** — a learned vector representation of a token or another object.

**Emergence** — the process by which behavior not explicitly specified at initialization arises during training.

**Evidence** — a source fragment or span that supports an assertion.

**Evidence containment** — the metric that checks whether the gold span is contained within the predicted span.

**Evidence exact match** — the metric that checks whether the predicted span equals the gold span exactly.

**FFN** — a feed-forward network applied per position inside a Transformer block.

**Fine-tuning** — continuing training of a pretrained model on a target task or domain.

**FlashAttention** — an IO-aware exact attention algorithm that avoids materializing the full attention matrix in global memory.

**Fragmentation** — the splitting of words, identifiers, or documents into many short tokens by a tokenizer.

**GQA** — Grouped-Query Attention; several query heads share one KV head.

**Induction head** — an attention pattern that detects repeated sequences in context and helps predict the continuation of a pattern.

**KV Cache** — stored Key and Value tensors from previous tokens during autoregressive inference.

**KV cache quantization** — storing the KV Cache at lower precision to reduce its memory footprint.

**Latency** — time to complete one request or generation step; often reported as p50/p95.

**LayerNorm** — layer normalization, which normalizes activations per token vector.

**Leakage** — contamination of evaluation data by information that should only be available during training or tuning.

**Logits** — unnormalized scores produced by the model before softmax.

**LoRA** — parameter-efficient fine-tuning through low-rank updates.

**MHA** — Multi-Head Attention.

**MQA** — Multi-Query Attention; all query heads share one KV head.

**N:M sparsity** — a structured sparsity pattern with a fixed number of non-zeros per group.

**PagedAttention** — a KV Cache management method using block-based pages, used in vLLM.

**Prefill** — processing the input prompt in parallel and building the KV Cache.

**Previous-token head** — an attention head whose weights mostly point from each token to the immediately preceding token.

**Pruning** — removing parameters or structures from a model.

**QLoRA** — fine-tuning with a quantized base model and low-rank adapters.

**Quantization** — representing weights and/or activations with lower precision.

**Residual connection** — a bypass path that adds the input of a sublayer to its output.

**RMSNorm** — root-mean-square layer normalization.

**RoPE** — Rotary Positional Embeddings.

**Schema contract** — an explicit, machine-checkable definition of allowed output fields and types.

**SiLU** — sigmoid linear unit activation used in gated FFN variants such as SwiGLU.

**SLM** — Small Language Model; a compact language model, often adapted to a limited set of tasks.

**Specialization** — the pattern or relationship a component becomes sensitive to, as observed under a specific dataset and protocol; not by itself proof of causal function.

**SwiGLU** — a gated feed-forward variant using SiLU and element-wise multiplication.

**Teacher / student** — in distillation, a larger model that supplies training signals and a smaller model that learns from them.

**Throughput** — number of requests or tokens processed per unit of time.

**Token** — a sequence unit defined by a tokenizer.

**Tokenizer training** — fitting a vocabulary and encoding rules (for example BPE merges or a Unigram model) to a text corpus; distinct from training Transformer weights.

**Top-p (nucleus sampling)** — sampling from the smallest set of tokens whose cumulative probability exceeds a threshold.

**Unicode normalization** — canonicalizing Unicode text (for example NFC or NFKC) so equivalent character sequences share a consistent representation.

**Unigram language model** — a subword tokenization approach that starts with a large candidate vocabulary and prunes tokens according to a probability model of the corpus.

**Visual token** — a projected representation of an image patch or frame region that enters a multimodal Transformer; it is not a text vocabulary token.

**Vocabulary** — the finite set of tokens known to a tokenizer, indexed by Token IDs.

**WordPiece** — a subword tokenization method that merges units using a learned scoring procedure; often marks continuation pieces with a prefix such as `##`.

**Zero-shot** — evaluating a model on a task without task-specific training examples.

### Recommended primary sources

The following are original publications and documentation for deeper study. Check specific library versions and APIs before practical use.

1. Vaswani et al. (2017), *Attention Is All You Need*. https://arxiv.org/abs/1706.03762
2. Shazeer (2019), *Fast Transformer Decoding: One Write-Head is All You Need*. https://arxiv.org/abs/1911.02150
3. Ainslie et al. (2023), *GQA: Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints*. https://arxiv.org/abs/2305.13245
4. Dao et al. (2022), *FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness*. https://arxiv.org/abs/2205.14135
5. Dao (2023), *FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning*. https://arxiv.org/abs/2307.08691
6. Kwon et al. (2023), *Efficient Memory Management for Large Language Model Serving with PagedAttention*. https://arxiv.org/abs/2309.06180
7. Hinton, Vinyals, Dean (2015), *Distilling the Knowledge in a Neural Network*. https://arxiv.org/abs/1503.02531
8. Hu et al. (2021), *LoRA: Low-Rank Adaptation of Large Language Models*. https://arxiv.org/abs/2106.09685
9. Dettmers et al. (2023), *QLoRA: Efficient Finetuning of Quantized LLMs*. https://arxiv.org/abs/2305.14314
10. Frantar et al. (2023), *GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers*. https://arxiv.org/abs/2210.17323
11. Lin et al. (2024), *AWQ: Activation-aware Weight Quantization for On-Device LLM Compression and Acceleration*. https://arxiv.org/abs/2306.00978
12. Michel et al. (2019), *Are Sixteen Heads Really Better than One?* https://arxiv.org/abs/1905.10650
13. Voita et al. (2019), *Analyzing Multi-Head Self-Attention: Specialized Heads Do the Heavy Lifting, the Rest Can Be Pruned*. https://arxiv.org/abs/1905.09418
14. Frantar and Alistarh (2023), *SparseGPT: Massive Language Models Can Be Accurately Pruned in One-Shot*. https://arxiv.org/abs/2301.00774
15. Dettmers et al. (2022), *LLM.int8(): 8-bit Matrix Multiplication for Transformers at Scale*. https://arxiv.org/abs/2208.07339
16. Sennrich, Haddow, Birch (2016), *Neural Machine Translation of Rare Words with Subword Units*. https://arxiv.org/abs/1508.07909
17. Wu et al. (2016), *Google's Neural Machine Translation System: Bridging the Gap between Human and Machine Translation*. https://arxiv.org/abs/1609.08144
18. Kudo (2018), *Subword Regularization: Improving Neural Network Translation Models with Multiple Subword Candidates*. https://arxiv.org/abs/1804.10959
19. Kudo and Richardson (2018), *SentencePiece: A simple and language independent subword tokenizer and detokenizer for Neural Text Processing*. https://arxiv.org/abs/1808.06226
20. Olsson et al. (2022), *In-context Learning and Induction Heads*. https://arxiv.org/abs/2209.11895
21. Jain and Wallace (2019), *Attention is not Explanation*. https://arxiv.org/abs/1902.10186
22. Elhage et al. (2021), *A Mathematical Framework for Transformer Circuits*. https://transformer-circuits.pub/2021/framework/index.html
23. Dosovitskiy et al. (2021), *An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale*. https://arxiv.org/abs/2010.11929
24. Alayrac et al. (2022), *Flamingo: a Visual Language Model for Few-Shot Learning*. https://arxiv.org/abs/2204.14198
25. Qwen Team (2025), *Qwen2.5-Omni Technical Report*. https://arxiv.org/abs/2503.20215
26. OpenAI (2024), *GPT-4o System Card*. https://arxiv.org/abs/2410.21276
27. Gemini Team (2023), *Gemini: A Family of Highly Capable Multimodal Models*. https://arxiv.org/abs/2312.11805
28. Gemini Team (2024), *Gemini 1.5: Unlocking multimodal understanding across millions of tokens of context*. https://arxiv.org/abs/2403.05530

Useful documentation:
- The Illustrated Transformer: https://jalammar.github.io/illustrated-transformer/
- Hugging Face Tokenizers: https://huggingface.co/docs/tokenizers
- Hugging Face Transformers: https://huggingface.co/docs/transformers
- PEFT: https://huggingface.co/docs/peft
- bitsandbytes: https://huggingface.co/docs/bitsandbytes
- vLLM: https://docs.vllm.ai/

---

## From Tokenizer Design to Model Specialization: Implications for Domain-Specific SLMs

The two experiments in this book point to a practical engineering sequence for domain-specific language models:

1. **Measure how efficiently the existing tokenizer represents domain documents.** Use a representative corpus and report tokens per character, fragmentation, context consumption, and per-document variation before changing anything (§2.9).
2. **Determine whether tokenization is a significant source of inefficiency.** Compare against the task's context and cost budget; remember that fewer tokens are only a compression observation, not proof of better downstream quality.
3. **Fine-tune the model on representative domain data.** Adapt behavior, terminology, and output contracts with controlled data rather than assuming a custom tokenizer or vocabulary is required (§14, §17).
4. **Investigate how internal representations and attention behaviors change.** Use controlled probes, ablation, and activation patching to separate observed attention patterns, functional specialization, and causal contribution (§15, §16). A head's causal role is conditional on the model, checkpoint, data, and probe set.
5. **Evaluate actual document-processing quality, latency, and cost.** Combine task accuracy, evidence fidelity, abstention behavior, p95 latency, memory, throughput, and cost per accepted correct result on an independent test set (§19, §20).

This sequence keeps the engineering objective in view: not merely a smaller model or a more compact vocabulary, but a system that reliably produces evidence-grounded assertions at a measurable and defensible cost. Tokenization decisions set the input budget; training and specialization shape the representation; experimental analysis tests whether a claimed internal mechanism actually matters; end-to-end evaluation decides whether the system is worth deploying.

---

## Conclusion

The sorting yard helps us see an LLM as a coherent system rather than a magic box. Tokenization fits a vocabulary to a corpus and turns text into units of processing; embeddings give those units numerical representations; positional information preserves order; attention mixes information across positions; the FFN transforms each representation; residual paths and normalization keep deep blocks stable; the KV Cache accelerates autoregressive decoding; logits define the distribution of the next token. Training shapes attention heads into measurable patterns without assigning roles, and testing whether those patterns are causally necessary requires controlled experiments.

Optimization requires distinguishing architecture, algorithm, and runtime. Tokenizer choice changes sequence length, context capacity, and cost; GQA reduces KV cache, FlashAttention optimizes the compute path, PagedAttention manages cache allocation, quantization lowers representation precision, pruning changes structure, distillation transfers skills, and fine-tuning locks in target behavior.

A specialized SLM does not come from simply shrinking a general model. It emerges from a properly bounded task, high-quality data, a verifiable contract, controlled training, and independent evaluation.

**A good yard is not the one with the most tracks and dispatchers, but the one that reliably delivers the right cargo at a measurable cost with verifiable provenance.**
