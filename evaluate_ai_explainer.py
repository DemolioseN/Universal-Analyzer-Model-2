"""Run the analyzer's small AI explanation evaluation corpus."""

import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.ai_explainer import AIExplanationError, build_evidence, explain_analysis
from src.analyzer import CodeAnalyzer


FIXTURE_DIR = ROOT / "tests" / "fixtures" / "ai_eval"


def estimate_cost(usage):
    input_rate = os.getenv("ANALYZER_AI_INPUT_USD_PER_1M")
    output_rate = os.getenv("ANALYZER_AI_OUTPUT_USD_PER_1M")
    if input_rate is None or output_rate is None:
        return None
    try:
        input_rate = float(input_rate)
        output_rate = float(output_rate)
        input_tokens = usage.get("prompt_tokens")
        output_tokens = usage.get("completion_tokens")
        if min(input_rate, output_rate) < 0 or input_tokens is None or output_tokens is None:
            return None
        return round((input_tokens * input_rate + output_tokens * output_rate) / 1_000_000, 8)
    except (TypeError, ValueError):
        return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--include-source", action="store_true", help="Send bounded fixture excerpts to the AI endpoint")
    parser.add_argument("--output", default="ai_eval_results.json", help="Path for evaluation results")
    args = parser.parse_args()

    results = []
    failed = False
    for path in sorted(FIXTURE_DIR.glob("*.py")):
        analysis = CodeAnalyzer().analyze_file(str(path))
        source = path.read_text(encoding="utf-8") if args.include_source else None
        evidence = build_evidence(analysis, source=source)
        started = time.perf_counter()
        try:
            explanation = explain_analysis(analysis, source=source)
        except AIExplanationError as error:
            failed = True
            results.append({"fixture": path.name, "error": str(error)})
            print(f"{path.name}: failed ({error})")
            continue

        elapsed = time.perf_counter() - started
        cited_ids = [item["finding_id"] for item in explanation["explanations"]]
        usage = explanation.get("usage", {})
        result = {
            "fixture": path.name,
            "elapsed_seconds": round(elapsed, 3),
            "evidence_ids": [item["id"] for item in evidence],
            "cited_ids": cited_ids,
            "citation_coverage": round(len(set(cited_ids)) / len(evidence), 3) if evidence else 1.0,
            "usage": usage,
            "estimated_cost_usd": estimate_cost(usage),
            "summary": explanation["summary"],
            "explanations": explanation["explanations"],
            "human_review": {
                "grounded": None,
                "useful": None,
                "actionable": None,
                "unsupported_claims": None,
            },
        }
        results.append(result)
        print(
            f"{path.name}: {elapsed:.2f}s, "
            f"citations {len(set(cited_ids))}/{len(evidence)}, "
            f"usage {usage.get('prompt_tokens')} in / {usage.get('completion_tokens')} out"
        )

    output_path = Path(args.output)
    output_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Results written to {output_path}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())