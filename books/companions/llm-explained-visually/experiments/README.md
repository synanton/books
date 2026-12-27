# Book experiments

The two experiments backing Chapters 2 and 16 live here. They are small, self-contained, reproducible on CPU, and write deterministic JSON results with package versions, model/tokenizer revisions, corpus checksums, and settings recorded alongside the measurements.

## 1. Tokenizer comparison

- Script: `run_tokenizer_experiment.py`
- Corpus: `corpus/` (`manifest.json` defines the disjoint train/eval documents)
- Results: `tokenizer_experiment_results.json`
- Evaluates GPT-2, BERT-cased WordPiece, Qwen3-0.6B, OpenAI `cl100k_base` and `o200k_base`, plus BPE/Unigram tokenizers trained only on the four training documents.

From the repository root:

```bash
python3 books/companions/llm-explained-visually/experiments/run_tokenizer_experiment.py
```

Fair-comparison settings:

- Every corpus document and probe is Unicode NFC-normalized before encoding.
- No special tokens are added during measurement (`add_special_tokens=False` for Hugging Face and `tokenizers`; `disallowed_special=()` for tiktoken).
- The same held-out evaluation documents are used for every tokenizer, and the domain tokenizers never see the eval split.
- Tokenizer class, normalizer/pre-tokenizer metadata, Hugging Face revision hashes, package versions, and SHA-256 checksums of the manifest and corpus files are stored in the results JSON.
- The script fixes `TOKENIZERS_PARALLELISM=false` and `RAYON_NUM_THREADS=1`; two consecutive runs produced byte-identical results JSON.

Metric definitions (also recorded under `metric_definitions` in the JSON):

- `tokens_per_char`: encoded token count / Unicode NFC character count.
- `tokens_per_word`: encoded token count / whitespace-delimited word count.
- `short_token_rate`: fraction of encoded token IDs whose decoded piece has length <= 1 character (a fragmentation proxy).
- `characters_per_token`: characters / tokens.
- `max_document_tokens`: largest encoded token count among the held-out documents.
- `context_4096_percent`: `100 * total eval tokens / 4096` — the share of one 4096-token context needed to hold the entire eval corpus.
- `tokens_per_char_bootstrap_95ci`: 2000 document-level bootstrap resamples (with replacement, seed 0) of `tokens_per_char`; with only five heterogeneous documents this interval is wide and is reported as a corpus-representativeness check, not a benchmark confidence interval.

The corpus is intentionally tiny so readers can inspect every document and rerun the analysis quickly. Treat it as a protocol demonstration, not a benchmark; replace `corpus/` with a representative domain sample before making production tokenizer decisions.

## 2. Attention-head probes on GPT-2 small

- Script: `run_attention_head_experiment.py`
- Results: `attention_head_experiment_results.json`
- Downloads the public GPT-2 124M checkpoint and tokenizer from Hugging Face; the exact revision hash is recorded in the results JSON.
- Tests previous-token and induction hypotheses on eight controlled prompts each, performs single-head and multi-head ablation, and measures activation-patching restoration of clean-vs-corrupted target margins.

From the repository root:

```bash
python3 books/companions/llm-explained-visually/experiments/run_attention_head_experiment.py
```

Reproducibility settings:

- CPU-only ordinary PyTorch inference, `attn_implementation="eager"`, model evaluation mode (no dropout/sampling), fixed torch seed 0 and four torch threads.
- Exact model/tokenizer revision, package versions, probe texts, distractors, control texts, and command line are recorded in the results JSON.
- Reported attention scores include the standard deviation across probe examples; ablation probability changes include standard deviation and 2000-resample bootstrap 95% CIs across the eight induction patterns; activation-patching restoration includes standard deviation, min/max, and bootstrap 95% CI.
- Two consecutive runs produced byte-identical results JSON.

Interpretation limit: a restoration of roughly 7.7% of the clean-corrupted margin is evidence of a measurable causal contribution of the patched head under this model, probe set, and patching position. It is not proof that the head is universally an induction head, nor that a single head implements the whole capability; redundancy, prompt dependence, and model/checkpoint differences remain visible in the ablation and variance results.

## 3. Multimodal representation-budget exercise (separate from text tokenization)

- Script: `run_multimodal_token_budget.py`
- Results: `multimodal_token_budget_results.json`
- A deterministic parameterized calculation for image patches, audio encoder tokens, and sampled video-frame tokens. It is intentionally **not** part of the text-tokenizer benchmark: cross-modal representation units are not directly comparable and are not combined into one token-efficiency score.

From the repository root:

```bash
python3 books/companions/llm-explained-visually/experiments/run_multimodal_token_budget.py
```

All assumptions (patch geometry, illustrative encoder token rate, frame sampling, exclusions) are recorded in the results JSON so readers can replace them with their own encoder settings.

## Dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# For CPU-only PyTorch:
pip install torch --index-url https://download.pytorch.org/whl/cpu
```

Network access is needed on first run to download pretrained tokenizers and the GPT-2 checkpoint. The repository does not vendor model weights.
