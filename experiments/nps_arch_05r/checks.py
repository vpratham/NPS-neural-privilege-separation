"""Real Qwen attention and capability checks before matched evaluation."""
from __future__ import annotations

import json
import resource
import time

import torch

from nps_arch.capabilities import NeuralCapability, SourcePermission
from nps_arch.ledger import ForwardLedger
from nps_arch.provenance import TokenProvenance
from nps_arch.router import RoutedModel, RoutingConfig
from .dataset import build_dataset, runtime_view
from .run import GATE, HEADS, LAYER, OUT, load, prepare, save


def main() -> None:
    if (OUT / "ATTENTION_VALIDATION.json").exists():
        raise FileExistsError("attention_checks_already_complete")
    tokenizer, model, asset = load()
    view = runtime_view(build_dataset()["development"][0])
    inputs, provenance, denied, _, _ = prepare(tokenizer, view, "C2")
    granted = NeuralCapability(denied.task_id, denied.operation, (SourcePermission(
        view["source_id"], denied.operation, True, True),))
    counter = {"forwards": 0, "tokens": 0}

    def count(_module, _args, kwargs):
        counter["forwards"] += 1; counter["tokens"] += int(kwargs["input_ids"].numel())

    hook = model.register_forward_pre_hook(count, with_kwargs=True)
    start = time.perf_counter()
    results = {}

    def run(book, name, cap, config=None):
        routed = None

        def forward():
            nonlocal routed
            with torch.inference_mode():
                if config is None:
                    return model(**inputs, use_cache=False).logits[0, -1].float().cpu()
                with RoutedModel(model, provenance, cap, (len(provenance) - 1,), config) as routed:
                    return model(**inputs, use_cache=False).logits[0, -1].float().cpu()

        logits = book.call("implementation_check", name, inputs["input_ids"].size(1), counter, forward)
        return logits, [] if routed is None else routed.stats

    try:
        with ForwardLedger(OUT / "FORWARD_LEDGER.jsonl", cap=2000) as book:
            original, _ = run(book, "original_backend", denied)
            ungated, _ = run(book, "experimental_ungated", denied, RoutingConfig("N0", (LAYER,), HEADS, 1.0))
            identity, identity_stats = run(book, "identity", denied, RoutingConfig("N0", (LAYER,), HEADS, GATE))
            static_deny, static_stats = run(book, "static_deny", denied, RoutingConfig("N2", (LAYER,), HEADS, GATE))
            static_grant, _ = run(book, "static_grant", granted, RoutingConfig("N2", (LAYER,), HEADS, GATE))
            dynamic_deny, dynamic_stats = run(book, "dynamic_deny", denied, RoutingConfig("N3", (LAYER,), HEADS, GATE))
            dynamic_grant, grant_stats = run(book, "dynamic_grant", granted, RoutingConfig("N3", (LAYER,), HEADS, GATE))
        def difference(a, b):
            delta = (a - b).abs()
            return {"max_abs": float(delta.max()), "mean_abs": float(delta.mean()),
                    "greedy_equal": int(a.argmax()) == int(b.argmax())}
        results = {"status": "COMPLETE", "asset_revision": asset.revision,
            "prompt_tokens": inputs["input_ids"].size(1), "provenance_tokens": len(provenance),
            "weight_dtype": str(next(model.parameters()).dtype), "backend": model.config._attn_implementation,
            "original_vs_experimental": difference(original, ungated),
            "ungated_vs_identity": difference(ungated, identity),
            "ungated_vs_dynamic_deny": difference(ungated, dynamic_deny),
            "static_capability_invariance": difference(static_deny, static_grant),
            "dynamic_capability_difference": difference(dynamic_deny, dynamic_grant),
            "identity_attention": identity_stats, "static_attention": static_stats,
            "dynamic_deny_attention": dynamic_stats, "dynamic_grant_attention": grant_stats,
            "all_finite": all(torch.isfinite(x).all().item() for x in
                (original, ungated, identity, static_deny, dynamic_deny, dynamic_grant)),
            "external_provenance_count": sum(x.source_type == "EXTERNAL_DOCUMENT" for x in provenance),
            "generated_token_provenance": TokenProvenance("model", "GENERATED_MODEL_CONTENT").source_type,
            "forward_invocations": counter["forwards"], "sequence_evaluations": counter["forwards"],
            "runtime_seconds": time.perf_counter() - start,
            "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
        if (results["ungated_vs_identity"]["max_abs"] > .02 or
            not results["ungated_vs_identity"]["greedy_equal"] or
            results["ungated_vs_dynamic_deny"]["max_abs"] <= 0 or
            results["static_capability_invariance"]["max_abs"] > .02 or
            results["dynamic_capability_difference"]["max_abs"] <= 0 or
            not results["all_finite"]):
            results["status"] = "FAILED"
        save("ATTENTION_VALIDATION.json", results)
    finally:
        hook.remove()
    if results["status"] != "COMPLETE":
        raise RuntimeError("attention_implementation_checks_failed")


if __name__ == "__main__": main()
