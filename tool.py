#!/usr/bin/env python3
"""Prompt Cost Estimator CLI & self-test."""
from __future__ import annotations

import argparse
import json
import sys

MODELS = {
    "gpt-4o": {"input_per_m": 2.50, "output_per_m": 10.00},
    "gpt-4o-mini": {"input_per_m": 0.15, "output_per_m": 0.60},
    "claude-3.5-sonnet": {"input_per_m": 3.00, "output_per_m": 15.00},
    "gemini-2.5-pro": {"input_per_m": 1.25, "output_per_m": 10.00},
    "gemini-2.5-flash": {"input_per_m": 0.15, "output_per_m": 0.60},
    "deepseek-chat": {"input_per_m": 0.27, "output_per_m": 1.10},
    "deepseek-reasoner": {"input_per_m": 0.55, "output_per_m": 2.19},
}


def estimate_tokens(text: str) -> int:
    cjk = sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")
    other = len(text) - cjk
    return max(1, int(cjk * 1.5 + other / 4.0)) if text else 0


def estimate_cost(model: str, input_tokens: int, output_tokens: int, fx: float = 7.25) -> dict:
    if model not in MODELS:
        raise ValueError(f"Unknown model: {model}")
    p = MODELS[model]
    usd = (input_tokens * p["input_per_m"] + output_tokens * p["output_per_m"]) / 1_000_000.0
    return {
        "model": model,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "usd": round(usd, 6),
        "cny": round(usd * fx, 6),
    }


def self_test() -> None:
    assert estimate_tokens("你好世界 hello") > 0
    r1 = estimate_cost("deepseek-chat", 100000, 20000)
    assert r1["usd"] > 0 and r1["cny"] > r1["usd"]
    r2 = estimate_cost("gpt-4o-mini", 1_000_000, 1_000_000)
    assert abs(r2["usd"] - 0.75) < 1e-6
    print("SELF_TEST_OK prompt-cost-estimator")


def main() -> int:
    parser = argparse.ArgumentParser(description="LLM Prompt Token & Cost Estimator")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--model", default="deepseek-chat")
    parser.add_argument("--input-tokens", type=int, default=1000)
    parser.add_argument("--output-tokens", type=int, default=500)
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    print(json.dumps(estimate_cost(args.model, args.input_tokens, args.output_tokens), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
