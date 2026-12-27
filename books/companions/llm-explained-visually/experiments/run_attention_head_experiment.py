#!/usr/bin/env python3
"""Controlled attention-head probes, ablation, and activation patching on GPT-2 small.

Requires: torch, transformers. Downloads the public GPT-2 (124M) checkpoint on first run.
Run from the repository root:

    python3 books/companions/llm-explained-visually/experiments/run_attention_head_experiment.py
"""
from __future__ import annotations

import json
import platform
import random
import statistics
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[4]
EXPERIMENT_DIR = Path(__file__).resolve().parent
MODEL_NAME = "gpt2"
SEED = 0

PREVIOUS_TOKEN_PROBES = [
    "The policy does not cover floods in the basement.",
    "The client requested a refund after the storm.",
    "A claim must include photographs and repair invoices.",
    "Coverage applies only during the active policy period.",
    "The insurer may deny a claim when evidence is missing.",
    "The claim was denied because the evidence was missing.",
    "Section three excludes flood damage from the policy coverage.",
    "The insured must provide photographs before the company approves the claim.",
]

INDUCTION_PATTERNS = [
    (["red", "green", "blue", "yellow"], "purple"),
    (["black", "white", "gold", "silver"], "orange"),
    (["cat", "dog", "bird", "fish"], "brown"),
    (["tree", "rock", "river", "cloud"], "pink"),
    (["north", "south", "east", "west"], "gold"),
    (["red", "black", "blue", "silver"], "yellow"),
    (["cat", "tree", "fish", "cloud"], "rock"),
    (["east", "west", "north", "cloud"], "south"),
]

CONTROL_TEXTS = PREVIOUS_TOKEN_PROBES + [
    "Under section four, the insured must notify the company within thirty days.",
]


def _rank_heads(scores: torch.Tensor, std: torch.Tensor, k: int = 5) -> list[dict]:
    flattened = scores.flatten()
    values, indices = torch.topk(flattened, k=min(k, flattened.numel()))
    n_head = scores.shape[1]
    return [
        {
            "layer": int(index.item() // n_head),
            "head": int(index.item() % n_head),
            "mean_attention": round(float(value.item()), 4),
            "std_across_probes": round(float(std.flatten()[index].item()), 4),
        }
        for value, index in zip(values, indices)
    ]


def _bootstrap_ci(values: list[float], seed: int = 0, samples: int = 2000) -> list[float] | None:
    if not values:
        return None
    rng = random.Random(seed)
    means = []
    for _ in range(samples):
        picks = [values[rng.randrange(len(values))] for _ in values]
        means.append(sum(picks) / len(picks))
    means.sort()
    return [round(means[int(0.025 * len(means))], 4), round(means[int(0.975 * len(means))], 4)]


def _hub_revision(repo_id: str) -> str | None:
    try:
        from huggingface_hub import model_info

        return model_info(repo_id).sha
    except Exception:
        return None


def _attention_all_layers(model, input_ids: torch.Tensor) -> torch.Tensor:
    with torch.no_grad():
        output = model(input_ids=input_ids, output_attentions=True)
    return torch.stack([layer[0] for layer in output.attentions], dim=0)  # [layers, heads, seq, seq]


def _encode(tokenizer, text: str) -> torch.Tensor:
    return tokenizer(text, return_tensors="pt", add_special_tokens=False).input_ids


def _prepare_induction_examples(tokenizer) -> list[dict]:
    examples = []
    for pattern, distractor_word in INDUCTION_PATTERNS:
        pattern_part = " ".join(pattern)
        clean_text = " ".join(pattern + pattern[:-1])
        corrupt_text = " ".join(pattern[:-1] + [distractor_word] + pattern[:-1])
        clean_ids = _encode(tokenizer, clean_text)
        corrupt_ids = _encode(tokenizer, corrupt_text)
        # Verify each repeated word is one token and that the final token recurs earlier.
        word_ids = [_encode(tokenizer, " " + word)[0, 0].item() for word in pattern]
        repeated_id = word_ids[-2]
        occurrences = (clean_ids[0] == repeated_id).nonzero(as_tuple=False).flatten().tolist()
        assert len(clean_ids[0]) == len(pattern) * 2 - 1
        assert len(corrupt_ids[0]) == len(pattern) * 2 - 1
        assert len(occurrences) == 2, (pattern, clean_ids, word_ids)
        examples.append(
            {
                "pattern": pattern,
                "distractor_word": distractor_word,
                "clean_text": clean_text,
                "corrupt_text": corrupt_text,
                "clean_ids": clean_ids,
                "corrupt_ids": corrupt_ids,
                "repeated_token_id": repeated_id,
                "induction_target_position": occurrences[0] + 1,
                "target_id": word_ids[-1],
                "distractor_id": _encode(tokenizer, " " + distractor_word)[0, 0].item(),
            }
        )
    return examples


def _run_with_heads_ablation(
    model, heads: list[tuple[int, int]], input_ids: torch.Tensor
):
    head_dim = model.config.n_embd // model.config.n_head
    by_layer: dict[int, list[int]] = {}
    for layer, head in heads:
        by_layer.setdefault(layer, []).append(head)
    handles = []
    for layer, layer_heads in by_layer.items():
        attn = model.transformer.h[layer].attn

        def make_hook(selected_heads: list[int], dim: int):
            def hook(module, args):
                hidden = args[0].clone()
                for selected_head in selected_heads:
                    start = selected_head * dim
                    hidden[..., start:start + dim] = 0
                return (hidden,)

            return hook

        handles.append(attn.c_proj.register_forward_pre_hook(make_hook(layer_heads, head_dim)))
    try:
        with torch.no_grad():
            return model(input_ids=input_ids)
    finally:
        for handle in handles:
            handle.remove()


def _run_with_head_ablation(model, layer: int, head: int, input_ids: torch.Tensor):
    return _run_with_heads_ablation(model, [(layer, head)], input_ids)


def _induction_target_metrics(model, examples: list[dict], heads: list[tuple[int, int]] | None = None) -> dict:
    probabilities = []
    nll = []
    per_example = []
    for example in examples:
        if heads is None:
            with torch.no_grad():
                logits = model(input_ids=example["clean_ids"]).logits[0, -1]
        else:
            logits = _run_with_heads_ablation(model, heads, example["clean_ids"]).logits[0, -1]
        log_probs = torch.log_softmax(logits, dim=-1)
        probability = float(torch.exp(log_probs[example["target_id"]]).item())
        target_nll = float(-log_probs[example["target_id"]].item())
        probabilities.append(probability)
        nll.append(target_nll)
        per_example.append(
            {
                "pattern": example["pattern"],
                "target_probability": round(probability, 4),
                "target_nll": round(target_nll, 4),
            }
        )
    return {
        "mean_target_probability": round(sum(probabilities) / len(probabilities), 4),
        "mean_target_nll": round(sum(nll) / len(nll), 4),
        "per_example": per_example,
    }


def _control_nll(model, tokenizer) -> float:
    losses = []
    for text in CONTROL_TEXTS:
        input_ids = _encode(tokenizer, text)
        with torch.no_grad():
            loss = model(input_ids=input_ids, labels=input_ids).loss
        losses.append(float(loss.item()))
    return round(sum(losses) / len(losses), 4)


def _margin(model, input_ids: torch.Tensor, target_id: int, distractor_id: int) -> float:
    with torch.no_grad():
        logits = model(input_ids=input_ids).logits[0, -1]
    return float((logits[target_id] - logits[distractor_id]).item())


def _capture_clean_head_slice(model, example: dict, layer: int, head: int) -> torch.Tensor:
    attn = model.transformer.h[layer].attn
    head_dim = model.config.n_embd // model.config.n_head
    start, end = head * head_dim, (head + 1) * head_dim
    captured: dict[str, torch.Tensor] = {}

    def hook(module, args):
        captured["slice"] = args[0][0, -1, start:end].clone()

    handle = attn.c_proj.register_forward_pre_hook(hook)
    try:
        with torch.no_grad():
            model(input_ids=example["clean_ids"])
    finally:
        handle.remove()
    return captured["slice"]


def _corrupted_margin_with_patch(
    model,
    example: dict,
    layer: int,
    head: int,
    clean_slice: torch.Tensor,
) -> float:
    attn = model.transformer.h[layer].attn
    head_dim = model.config.n_embd // model.config.n_head
    start, end = head * head_dim, (head + 1) * head_dim

    def hook(module, args):
        hidden = args[0].clone()
        hidden[0, -1, start:end] = clean_slice
        return (hidden,)

    handle = attn.c_proj.register_forward_pre_hook(hook)
    try:
        with torch.no_grad():
            logits = model(input_ids=example["corrupt_ids"]).logits[0, -1]
    finally:
        handle.remove()
    return float((logits[example["target_id"]] - logits[example["distractor_id"]]).item())


def _patching_stats(patch_rows: list[dict], label: str) -> dict:
    values = [
        row["patched"][label]["restoration_ratio"]
        for row in patch_rows
        if row["patched"][label]["restoration_ratio"] is not None
    ]
    return {
        "n_patterns": len(values),
        "mean_restoration": round(statistics.mean(values), 4),
        "std_restoration": round(statistics.pstdev(values), 4),
        "min_restoration": round(min(values), 4),
        "max_restoration": round(max(values), 4),
        "bootstrap_95ci": _bootstrap_ci(values),
    }


def main() -> int:
    torch.manual_seed(SEED)
    torch.set_num_threads(min(4, torch.get_num_threads()))
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForCausalLM.from_pretrained(MODEL_NAME, attn_implementation="eager")
    model.eval()
    n_layer, n_head = model.config.n_layer, model.config.n_head
    head_dim = model.config.n_embd // n_head
    revision = _hub_revision(MODEL_NAME)

    # Hypothesis 1: some heads attend mostly to the immediately previous token.
    previous_per_probe = []
    for text in PREVIOUS_TOKEN_PROBES:
        attentions = _attention_all_layers(model, _encode(tokenizer, text))
        seq_len = attentions.shape[-1]
        positions = torch.arange(1, seq_len)
        previous_per_probe.append(attentions[:, :, positions, positions - 1].mean(dim=-1))
    previous_per_probe = torch.stack(previous_per_probe, dim=0)
    previous_scores = previous_per_probe.mean(dim=0)
    previous_std = previous_per_probe.std(dim=0, unbiased=False)
    previous_ranking = _rank_heads(previous_scores, previous_std)

    # Hypothesis 2: some heads attend from a repeated token to the token after its earlier occurrence.
    induction_examples = _prepare_induction_examples(tokenizer)
    induction_per_probe = []
    for example in induction_examples:
        attentions = _attention_all_layers(model, example["clean_ids"])
        induction_per_probe.append(attentions[:, :, -1, example["induction_target_position"]])
    induction_per_probe = torch.stack(induction_per_probe, dim=0)
    induction_scores = induction_per_probe.mean(dim=0)
    induction_std = induction_per_probe.std(dim=0, unbiased=False)
    induction_ranking = _rank_heads(induction_scores, induction_std)

    selected_previous = previous_ranking[0]
    selected_induction = induction_ranking[0]

    baseline_induction = _induction_target_metrics(model, induction_examples)
    baseline_control = _control_nll(model, tokenizer)

    lead_induction_heads = [(row["layer"], row["head"]) for row in induction_ranking]
    ablation_cases = [
        ("previous_token_head", [(selected_previous["layer"], selected_previous["head"])]),
        ("induction_head", [(selected_induction["layer"], selected_induction["head"])]),
        ("induction_top2_heads", lead_induction_heads[:2]),
        ("induction_top4_heads", lead_induction_heads[:4]),
        ("layer0_head0_control", [(0, 0)]),
    ]
    ablation_summary = {}
    for label, heads_to_ablate in ablation_cases:
        ablated_induction = _induction_target_metrics(
            model, induction_examples, heads=heads_to_ablate
        )
        delta_probs = [
            ablated["target_probability"] - baseline["target_probability"]
            for ablated, baseline in zip(
                ablated_induction["per_example"], baseline_induction["per_example"]
            )
        ]
        delta_nlls = [
            ablated["target_nll"] - baseline["target_nll"]
            for ablated, baseline in zip(
                ablated_induction["per_example"], baseline_induction["per_example"]
            )
        ]
        losses = []
        for text in CONTROL_TEXTS:
            input_ids = _encode(tokenizer, text)
            output = _run_with_heads_ablation(model, heads_to_ablate, input_ids)
            logits = output.logits[:, :-1, :]
            labels = input_ids[:, 1:]
            loss = torch.nn.functional.cross_entropy(
                logits.reshape(-1, logits.size(-1)), labels.reshape(-1)
            )
            losses.append(float(loss.item()))
        ablated_control = round(sum(losses) / len(losses), 4)
        ablation_summary[label] = {
            "heads": [{"layer": layer, "head": head} for layer, head in heads_to_ablate],
            "mean_target_probability": ablated_induction["mean_target_probability"],
            "delta_mean_target_probability": round(
                ablated_induction["mean_target_probability"] - baseline_induction["mean_target_probability"], 4
            ),
            "delta_target_probability_std": round(statistics.pstdev(delta_probs), 4),
            "delta_target_probability_bootstrap_95ci": _bootstrap_ci(delta_probs),
            "delta_mean_target_nll": round(
                ablated_induction["mean_target_nll"] - baseline_induction["mean_target_nll"], 4
            ),
            "delta_target_nll_std": round(statistics.pstdev(delta_nlls), 4),
            "delta_target_nll_bootstrap_95ci": _bootstrap_ci(delta_nlls),
            "control_nll": ablated_control,
            "delta_control_nll": round(ablated_control - baseline_control, 4),
        }

    # Activation patching: patch the clean head output at the final position into the corrupted run.
    patch_rows = []
    for example in induction_examples:
        clean_margin = _margin(model, example["clean_ids"], example["target_id"], example["distractor_id"])
        corrupt_margin = _margin(model, example["corrupt_ids"], example["target_id"], example["distractor_id"])
        row = {
            "pattern": example["pattern"],
            "clean_margin": round(clean_margin, 4),
            "corrupt_margin": round(corrupt_margin, 4),
            "patched": {},
        }
        for label, layer, head in (
            ("induction_head", selected_induction["layer"], selected_induction["head"]),
            ("previous_token_head", selected_previous["layer"], selected_previous["head"]),
        ):
            clean_slice = _capture_clean_head_slice(model, example, layer, head)
            patched_margin = _corrupted_margin_with_patch(model, example, layer, head, clean_slice)
            denominator = clean_margin - corrupt_margin
            restoration = None
            if abs(denominator) > 1e-6:
                restoration = round((patched_margin - corrupt_margin) / denominator, 4)
            row["patched"][label] = {
                "layer": layer,
                "head": head,
                "patched_margin": round(patched_margin, 4),
                "restoration_ratio": restoration,
            }
        patch_rows.append(row)

    results = {
        "model": {
            "name": MODEL_NAME,
            "revision": revision,
            "tokenizer_revision": revision,
            "n_layer": n_layer,
            "n_head": n_head,
            "head_dim": head_dim,
            "attn_implementation": "eager",
            "device": "cpu",
        },
        "reproducibility": {
            "torch_seed": SEED,
            "torch_num_threads": torch.get_num_threads(),
            "command": (
                "python3 books/companions/llm-explained-visually/experiments/"
                "run_attention_head_experiment.py"
            ),
            "note": (
                "Eval-mode CPU inference with fixed seed; no sampling or dropout is active. "
                "Per-probe resamples use seed 0 with 2000 bootstrap samples."
            ),
        },
        "versions": {
            "python": platform.python_version(),
            "torch": torch.__version__,
            "transformers": __import__("transformers").__version__,
            "huggingface_hub": __import__("huggingface_hub").__version__,
        },
        "controlled_probes": {
            "previous_token_texts": PREVIOUS_TOKEN_PROBES,
            "induction_patterns": [pattern for pattern, _ in INDUCTION_PATTERNS],
            "distractors": [distractor for _, distractor in INDUCTION_PATTERNS],
            "control_texts": CONTROL_TEXTS,
        },
        "attention_rankings": {
            "previous_token_top5": previous_ranking,
            "induction_top5": induction_ranking,
        },
        "selected_heads": {
            "previous_token_head": selected_previous,
            "induction_head": selected_induction,
        },
        "baseline": {
            "induction": baseline_induction,
            "control_mean_nll": baseline_control,
        },
        "ablation": ablation_summary,
        "activation_patching": patch_rows,
        "activation_patching_mean_restoration": {
            label: round(
                sum(
                    value
                    for row in patch_rows
                    if (value := row["patched"][label]["restoration_ratio"]) is not None
                )
                / max(1, sum(row["patched"][label]["restoration_ratio"] is not None for row in patch_rows)),
                4,
            )
            for label in ("induction_head", "previous_token_head")
        },
        "activation_patching_restoration_stats": {
            label: _patching_stats(patch_rows, label)
            for label in ("induction_head", "previous_token_head")
        },
    }

    output_path = EXPERIMENT_DIR / "attention_head_experiment_results.json"
    output_path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")

    print(f"Model: {MODEL_NAME} ({n_layer} layers x {n_head} heads, head_dim={head_dim})")
    print("Top previous-token heads:", previous_ranking)
    print("Top induction heads:", induction_ranking)
    print("Baseline:", baseline_induction["mean_target_probability"], baseline_induction["mean_target_nll"], "control NLL", baseline_control)
    for label, row in ablation_summary.items():
        print(f"Ablation {label}: {row['heads']}", row)
    print("Patching restoration stats:", results["activation_patching_restoration_stats"])
    print(f"Wrote {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
