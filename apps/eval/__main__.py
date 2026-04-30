"""Eval CLI entry point — stub for M3 RAGAS integration."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from packages.core.logging import configure_logging, get_logger

logger = get_logger(__name__)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="AI Platform RAGAS evaluation pipeline")
    parser.add_argument(
        "--dataset",
        type=Path,
        required=True,
        help="Path to golden dataset (.jsonl)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/eval_latest.json"),
        help="Output path for eval report",
    )
    parser.add_argument(
        "--ci-mode",
        action="store_true",
        help="Exit non-zero if thresholds not met",
    )
    return parser.parse_args()


def main() -> None:
    configure_logging(level="INFO")
    args = parse_args()

    if not args.dataset.exists():
        logger.error("dataset_not_found", path=str(args.dataset))
        sys.exit(1)

    # M3 stub: full RAGAS pipeline implemented in packages/evaluation/ragas_eval.py
    logger.info("eval_pipeline_stub", message="RAGAS eval pipeline not yet implemented (M3)")
    results = {
        "faithfulness": 0.0,
        "context_recall": 0.0,
        "answer_relevancy": 0.0,
        "context_precision": 0.0,
        "note": "Stub — implement in M3",
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, indent=2))
    logger.info("eval_complete", output=str(args.output))

    if args.ci_mode:
        logger.warning(
            "eval_thresholds_not_met",
            message="RAGAS pipeline is a stub; skipping threshold check in M0",
        )


if __name__ == "__main__":
    main()
