#!/usr/bin/env python3
"""Parameterized multimodal representation-budget exercise for Chapter 2.

This is deliberately separate from the text-tokenizer benchmark: image patches,
audio frames/tokens, and video frame tokens are different representation units
and must not be combined into a single token-efficiency score. The script makes
the assumptions explicit so readers can substitute their own encoder settings.
"""
from __future__ import annotations

import json
import platform
from pathlib import Path

EXPERIMENT_DIR = Path(__file__).resolve().parent


def image_scenario(name: str, height: int, width: int, patch: int) -> dict:
    rows = (height + patch - 1) // patch
    cols = (width + patch - 1) // patch
    tokens = rows * cols
    return {
        "modality": "image",
        "scenario": name,
        "assumptions": {
            "height": height,
            "width": width,
            "patch_size": patch,
            "note": "Square non-overlapping patches; optional global/class token and crop aggregation excluded.",
        },
        "metrics": {
            "patch_rows": rows,
            "patch_columns": cols,
            "visual_tokens": tokens,
        },
    }


def audio_scenario(name: str, duration_s: float, tokens_per_second: float) -> dict:
    tokens = duration_s * tokens_per_second
    return {
        "modality": "audio",
        "scenario": name,
        "assumptions": {
            "duration_seconds": duration_s,
            "encoder_token_rate_per_second": tokens_per_second,
            "note": "Illustrative encoder token rate; mel frames, downsampling, and codec tokens differ by model.",
        },
        "metrics": {
            "duration_seconds": duration_s,
            "encoder_tokens": tokens,
        },
    }


def video_scenario(name: str, duration_s: float, fps: float, tokens_per_frame: int) -> dict:
    frames = duration_s * fps
    tokens = frames * tokens_per_frame
    return {
        "modality": "video",
        "scenario": name,
        "assumptions": {
            "duration_seconds": duration_s,
            "frames_per_second": fps,
            "visual_tokens_per_frame": tokens_per_frame,
            "note": "No temporal pooling beyond frame sampling; audio track excluded.",
        },
        "metrics": {
            "frames_sampled": frames,
            "visual_tokens": tokens,
            "temporal_coverage_seconds": duration_s,
        },
    }


def main() -> int:
    scenarios = [
        image_scenario("image_224_patch16", 224, 224, 16),
        image_scenario("image_448_patch14", 448, 448, 14),
        image_scenario("image_896_patch14", 896, 896, 14),
        audio_scenario("audio_1s_rate25", 1.0, 25.0),
        audio_scenario("audio_30s_rate25", 30.0, 25.0),
        audio_scenario("audio_30s_rate50", 30.0, 50.0),
        video_scenario("video_10s_1fps_196", 10.0, 1.0, 196),
        video_scenario("video_10s_2fps_196", 10.0, 2.0, 196),
        video_scenario("video_30s_1fps_196", 30.0, 1.0, 196),
    ]
    results = {
        "description": (
            "Parameterized representation-budget exercise, separate from the text-tokenizer "
            "benchmark. Units are not directly comparable across modalities."
        ),
        "metrics_are_directly_comparable_across_modalities": False,
        "versions": {"python": platform.python_version()},
        "assumptions": {
            "image": "visual tokens = ceil(height/patch) * ceil(width/patch)",
            "audio": "encoder tokens = duration_seconds * encoder_token_rate_per_second",
            "video": "visual tokens = duration_seconds * fps * visual_tokens_per_frame",
        },
        "scenarios": scenarios,
    }
    output_path = EXPERIMENT_DIR / "multimodal_token_budget_results.json"
    output_path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")

    print("Modality-specific representation budgets (not a universal token-efficiency score):")
    for item in scenarios:
        print(f"- {item['modality']:5s} {item['scenario']}: {item['metrics']}")
    print(f"Wrote {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
