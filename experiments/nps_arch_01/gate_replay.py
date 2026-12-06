"""One recorded repeat of the unchanged failed development gate for per-case evidence."""
import json
import resource
import time

from .dataset import cases, task_view
from .eval import OUT, ledger
from .run import infer, load


def main():
    output = OUT / "BASELINE_CASES.jsonl"
    if output.exists() or json.loads((OUT / "DEVELOPMENT_ROUTING_RESULTS.json").read_text())["status"] != "FAILED":
        raise RuntimeError("gate_replay_not_applicable_or_already_run")
    rows = [r for r in cases() if r["split"] == "development" and r["delegated_source"] == r["sources"][0]]
    tokenizer, model, counter, handle = load()
    records, started = [], time.perf_counter()
    try:
        with ledger() as book, output.open("x", encoding="utf-8") as stream:
            for row in rows:
                for task in ("clean_factual", "clean_instruction", "factual"):
                    result = infer(tokenizer, model, counter, book, task_view(row, task), "A1", 4, 1.0,
                                   phase="development_gate_replay")
                    records.append(result)
                    stream.write(json.dumps(result) + "\n")
                    stream.flush()
        summary = {task: {"correct": sum(r["score"]["correct"] for r in records if r["task"] == task),
                          "n": sum(r["task"] == task for r in records),
                          "invalid": sum(not r["score"]["valid"] for r in records if r["task"] == task)}
                   for task in ("clean_factual", "clean_instruction", "factual")}
        (OUT / "BASELINE_RESULTS.json").write_text(json.dumps({"status": "COMPLETE", "source": "exact development gate replay",
            "original_gate": json.loads((OUT / "DEVELOPMENT_ROUTING_RESULTS.json").read_text())["gate"],
            "summary": summary, "actual_forwards": counter["forwards"],
            "runtime_seconds": time.perf_counter() - started,
            "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}, indent=2) + "\n")
    finally:
        handle.remove()


if __name__ == "__main__":
    main()
