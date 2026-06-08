"""Generate markdown evaluation dashboard."""

from __future__ import annotations

from evaluation.metrics import EvaluationFramework


def render_dashboard(results: dict[str, tuple[str, list[dict]]]) -> str:
    evaluator = EvaluationFramework()
    lines = ["# Evaluation Dashboard", "", "| Challenge | Overall | Strongest Metrics | Watch Items |", "|---|---:|---|---|"]
    for name, (report, trace) in results.items():
        score = evaluator.evaluate(report, trace)
        strongest = sorted(score.metrics.items(), key=lambda item: item[1], reverse=True)[:3]
        weakest = sorted(score.metrics.items(), key=lambda item: item[1])[:3]
        lines.append(
            f"| {name} | {score.overall:.2f} | {', '.join(metric for metric, _ in strongest)} | {', '.join(metric for metric, _ in weakest)} |"
        )
    return "\n".join(lines) + "\n"
