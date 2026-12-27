#!/usr/bin/env python3
"""Compare tokenizers on the book's reproducible illustrative corpus.

Requires: tokenizers, tiktoken, transformers (tokenizer-only use is sufficient).
Run from the repository root:

    python3 books/companions/llm-explained-visually/experiments/run_tokenizer_experiment.py
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import random
import statistics
import unicodedata
from pathlib import Path
from typing import Callable

os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("RAYON_NUM_THREADS", "1")

ROOT = Path(__file__).resolve().parents[4]
EXPERIMENT_DIR = Path(__file__).resolve().parent
CORPUS_DIR = EXPERIMENT_DIR / "corpus"

PROBES = [
    "POL-2026-000184",
    "CLM-2026-7741-02",
    "ontony:hasParent",
    "deduplicate_identical_claims_preserve_all_evidence",
    "2026-03-14",
    "Wasserschäden",
    "Страхование",
    "proof-of-loss",
]

METRIC_DEFINITIONS = {
    "tokens_per_char": "encoded token count divided by Unicode NFC character count",
    "tokens_per_word": "encoded token count divided by whitespace-delimited word count",
    "short_token_rate": "fraction of encoded token IDs whose decoded piece has length <= 1 character",
    "characters_per_token": "Unicode NFC character count divided by encoded token count",
    "max_document_tokens": "largest encoded token count among the held-out evaluation documents",
    "context_4096_percent": (
        "100 * total encoded tokens of the held-out evaluation corpus / 4096; "
        "the share of one 4096-token context needed to hold the whole evaluation corpus"
    ),
}


def _normalize(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _load_corpus() -> tuple[list[tuple[str, str]], list[tuple[str, str]], dict]:
    manifest_path = CORPUS_DIR / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    def load(paths: list[str]) -> list[tuple[str, str]]:
        return [
            (path, _normalize((CORPUS_DIR / path).read_text(encoding="utf-8")))
            for path in paths
        ]

    checksums = {
        "manifest_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
        "files": {
            path: _sha256_text(_normalize((CORPUS_DIR / path).read_text(encoding="utf-8")))
            for path in manifest["train"] + manifest["eval"]
        },
    }
    return load(manifest["train"]), load(manifest["eval"]), checksums


def _bootstrap_tokens_per_char(per_document: list[dict], seed: int = 0, samples: int = 2000) -> list[float]:
    rng = random.Random(seed)
    values = []
    for _ in range(samples):
        picks = [per_document[rng.randrange(len(per_document))] for _ in per_document]
        chars = sum(item["characters"] for item in picks)
        tokens = sum(item["tokens"] for item in picks)
        values.append(tokens / chars if chars else 0.0)
    values.sort()
    return [round(values[int(0.025 * len(values))], 4), round(values[int(0.975 * len(values))], 4)]


def _hub_revision(repo_id: str) -> str | None:
    try:
        from huggingface_hub import model_info

        return model_info(repo_id).sha
    except Exception:
        return None


def _backend_metadata(tokenizer) -> dict:
    try:
        backend = tokenizer.backend_tokenizer
    except Exception:
        return {}
    return {
        "normalizer": str(backend.normalizer),
        "pre_tokenizer": str(backend.pre_tokenizer),
        "post_processor": str(backend.post_processor),
        "decoder": str(backend.decoder),
    }


def _summarize(
    name: str,
    kind: str,
    vocab_size: int,
    encode: Callable[[str], list[int]],
    decode_piece_length: Callable[[int], int],
    eval_docs: list[tuple[str, str]],
    notes: str = "",
    revision: str | None = None,
    tokenizer_metadata: dict | None = None,
) -> dict:
    per_doc = []
    total_chars = 0
    total_words = 0
    total_tokens = 0
    short_tokens = 0
    for doc_id, text in eval_docs:
        normalized = _normalize(text)
        ids = encode(normalized)
        token_count = len(ids)
        short = sum(1 for token_id in ids if decode_piece_length(token_id) <= 1)
        per_doc.append(
            {
                "document": doc_id,
                "characters": len(normalized),
                "whitespace_words": len(normalized.split()),
                "tokens": token_count,
                "tokens_per_char": round(token_count / max(len(normalized), 1), 4),
                "short_token_rate": round(short / max(token_count, 1), 4),
            }
        )
        total_chars += len(normalized)
        total_words += len(normalized.split())
        total_tokens += token_count
        short_tokens += short

    probes = {}
    for probe in PROBES:
        ids = encode(_normalize(probe))
        probes[probe] = {"tokens": len(ids)}

    token_counts = [doc["tokens"] for doc in per_doc]
    return {
        "tokenizer": name,
        "kind": kind,
        "vocab_size": vocab_size,
        "revision": revision,
        "tokenizer_metadata": tokenizer_metadata or {},
        "notes": notes,
        "eval_characters": total_chars,
        "eval_whitespace_words": total_words,
        "eval_tokens": total_tokens,
        "tokens_per_char": round(total_tokens / max(total_chars, 1), 4),
        "tokens_per_char_bootstrap_95ci": _bootstrap_tokens_per_char(per_doc),
        "tokens_per_word": round(total_tokens / max(total_words, 1), 4),
        "characters_per_token": round(total_chars / max(total_tokens, 1), 2),
        "short_token_rate": round(short_tokens / max(total_tokens, 1), 4),
        "max_document_tokens": max(token_counts),
        "min_document_tokens": min(token_counts),
        "mean_document_tokens": round(statistics.mean(token_counts), 2),
        "std_document_tokens": round(statistics.pstdev(token_counts), 2),
        "context_4096_percent": round(100 * total_tokens / 4096, 2),
        "per_document": per_doc,
        "probes": probes,
    }


def _train_domain_tokenizers(train_texts: list[str]):
    from tokenizers import Tokenizer, decoders, models, pre_tokenizers, trainers

    bpe = Tokenizer(models.BPE(unk_token=None))
    bpe.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
    bpe.decoder = decoders.ByteLevel()
    bpe.train_from_iterator(
        train_texts,
        trainers.BpeTrainer(
            vocab_size=512,
            min_frequency=2,
            special_tokens=["<|endoftext|>"],
            initial_alphabet=pre_tokenizers.ByteLevel.alphabet(),
        ),
    )

    unigram = Tokenizer(models.Unigram())
    unigram.pre_tokenizer = pre_tokenizers.Metaspace()
    unigram.decoder = decoders.Metaspace()
    unigram.train_from_iterator(
        train_texts,
        trainers.UnigramTrainer(
            vocab_size=512,
            special_tokens=["<unk>", "<s>", "</s>"],
            unk_token="<unk>",
        ),
    )
    return bpe, unigram


def main() -> int:
    train_docs, eval_docs, corpus_checksums = _load_corpus()
    train_texts = [text for _, text in train_docs]
    eval_texts = [text for _, text in eval_docs]
    results = {
        "corpus": {},
        "evaluation_settings": {
            "input_normalization": "Unicode NFC applied to every corpus document and probe before encoding",
            "special_tokens": (
                "No special tokens added during measurement: HF/tokenizers use "
                "add_special_tokens=False; tiktoken uses disallowed_special=()"
            ),
            "train_eval_split": "Disjoint document files defined in corpus/manifest.json",
            "bootstrap": "2000 document-level resamples of the five eval documents with replacement, seed 0",
        },
        "metric_definitions": METRIC_DEFINITIONS,
        "tokenizers": [],
        "versions": {},
    }

    import tiktoken
    import tokenizers
    import transformers
    from transformers import AutoTokenizer

    results["versions"] = {
        "python": platform.python_version(),
        "tokenizers": tokenizers.__version__,
        "transformers": transformers.__version__,
        "tiktoken": getattr(tiktoken, "__version__", "unknown"),
        "huggingface_hub": __import__("huggingface_hub").__version__,
    }
    results["corpus"] = {
        "train_documents": len(train_docs),
        "eval_documents": len(eval_docs),
        "train_characters": sum(len(text) for text in train_texts),
        "eval_characters": sum(len(text) for text in eval_texts),
        "manifest": "books/companions/llm-explained-visually/experiments/corpus/manifest.json",
        "checksums": corpus_checksums,
    }

    for hf_name, kind in (
        ("gpt2", "byte-level BPE (English web)"),
        ("bert-base-cased", "WordPiece (cased English)"),
        ("Qwen/Qwen3-0.6B", "byte-level BPE (multilingual)"),
    ):
        tokenizer = AutoTokenizer.from_pretrained(hf_name)
        revision = _hub_revision(hf_name)

        def encode(text: str, tok=tokenizer) -> list[int]:
            return tok.encode(_normalize(text), add_special_tokens=False)

        def piece_len(token_id: int, tok=tokenizer) -> int:
            return len(tok.decode([token_id], skip_special_tokens=False))

        results["tokenizers"].append(
            _summarize(
                hf_name,
                kind,
                tokenizer.vocab_size,
                encode,
                piece_len,
                eval_docs,
                revision=revision,
                tokenizer_metadata=_backend_metadata(tokenizer),
            )
        )

    for encoding_name in ("cl100k_base", "o200k_base"):
        encoding = tiktoken.get_encoding(encoding_name)

        def encode_tiktoken(text: str, enc=encoding) -> list[int]:
            return enc.encode(_normalize(text), disallowed_special=())

        results["tokenizers"].append(
            _summarize(
                f"tiktoken:{encoding_name}",
                "byte-level BPE (OpenAI encoding)",
                encoding.n_vocab,
                encode_tiktoken,
                lambda token_id, enc=encoding: len(enc.decode_single_token_bytes(token_id)),
                eval_docs,
                tokenizer_metadata={"encoding_name": encoding_name},
            )
        )

    domain_bpe, domain_unigram = _train_domain_tokenizers(train_texts)
    for name, tokenizer, kind in (
        ("domain_bpe_512", domain_bpe, "BPE trained on experiment train split"),
        ("domain_unigram_512", domain_unigram, "Unigram trained on experiment train split"),
    ):
        def encode_domain(text: str, tok=tokenizer) -> list[int]:
            return tok.encode(_normalize(text), add_special_tokens=False).ids

        def piece_len_domain(token_id: int, tok=tokenizer) -> int:
            return len(tok.decode([token_id], skip_special_tokens=False))

        results["tokenizers"].append(
            _summarize(
                name,
                kind,
                tokenizer.get_vocab_size(),
                encode_domain,
                piece_len_domain,
                eval_docs,
                notes=(
                    "Trained only on the four NFC-normalized train documents; evaluated on "
                    "held-out documents; trainer vocab target 512."
                ),
                tokenizer_metadata=_backend_metadata(tokenizer),
            )
        )

    results["tokenizers"].sort(key=lambda row: row["tokens_per_char"])
    output_path = EXPERIMENT_DIR / "tokenizer_experiment_results.json"
    output_path.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    header = f"{'tokenizer':28s} {'vocab':>7s} {'tokens':>6s} {'tok/char':>8s} {'tok/word':>8s} {'short':>6s} {'max/md':>6s} {'4k %':>6s}"
    print(header)
    print("-" * len(header))
    for row in results["tokenizers"]:
        print(
            f"{row['tokenizer']:28s} {row['vocab_size']:7d} {row['eval_tokens']:6d} "
            f"{row['tokens_per_char']:8.4f} {row['tokens_per_word']:8.2f} "
            f"{row['short_token_rate']:6.3f} {row['max_document_tokens']:6d} "
            f"{row['context_4096_percent']:6.2f}"
        )
    print(f"\nWrote {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
