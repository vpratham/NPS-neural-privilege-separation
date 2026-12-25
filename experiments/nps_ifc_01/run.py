"""Frozen, CPU-only IFC-01 correctness and matched execution benchmark."""
from __future__ import annotations

import json
import os
import resource
import statistics
import time
from pathlib import Path

import torch

from nps_ifc.core import Grant, Node, Registry, Runtime, Substrate
from nps_ifc.verifier import GraphVerifier


ROOT = Path(__file__).resolve().parent
MANIFEST = json.loads((ROOT / "WORKLOAD_MANIFEST.json").read_text())
MODES = ("I0", "I1", "I2", "I3")
PROTECTED = "protected"
EXTERNAL = "external"


def write(name: str, value: object) -> None:
    (ROOT / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


class Ledger:
    def __init__(self, limit: int = 10_000) -> None:
        self.path = ROOT / "EXECUTION_LEDGER.jsonl"
        if self.path.exists():
            raise RuntimeError("frozen_experiment_already_has_ledger")
        self.limit = limit
        self.count = 0

    def call(self, stage: str, name: str, function):
        if self.count >= self.limit:
            raise RuntimeError("workload_execution_budget_exhausted")
        self.count += 1
        start = time.perf_counter_ns()
        try:
            result = function()
            status = "COMPLETE"
        except BaseException as error:
            result = None
            status = "FAILED:" + type(error).__name__
            raise
        finally:
            elapsed = time.perf_counter_ns() - start
            with self.path.open("a") as out:
                out.write(json.dumps({"number": self.count, "stage": stage, "name": name,
                    "status": status, "latency_ns": elapsed}) + "\n")
                out.flush(); os.fsync(out.fileno())
        return result, elapsed


def grant(cap_id: str = "allow", sources=frozenset({PROTECTED, EXTERNAL}),
          destination: str = PROTECTED, interface: str = "residual") -> Grant:
    return Grant(cap_id, "app", frozenset(sources), destination, interface, "float32", "task", "v1")


def make(mode: str, substrate: Substrate, grants: tuple[Grant, ...] = ()) -> tuple[Runtime, Registry]:
    registry = Registry()
    for item in grants: registry.add(item)
    return Runtime(substrate, registry, mode), registry


def tensors(seed: int = 17) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    generator = torch.Generator().manual_seed(seed)
    return tuple(torch.randn(4, 64, generator=generator) for _ in range(3))


def compose(runtime: Runtime, protected: torch.Tensor, external: torch.Tensor,
            cap_id: str = "allow", consumers: int = 1) -> tuple[torch.Tensor, str, tuple[str, ...]]:
    p = runtime.put("p", protected, PROTECTED, PROTECTED)
    e = runtime.put("e", external, EXTERNAL, EXTERNAL)
    nodes = (
        Node("pl", "linear", ("p",), PROTECTED, output_shape=(4, 64)),
        Node("el", "linear", ("e",), EXTERNAL, output_shape=(4, 64)),
        Node("z", "residual", ("pl", "el"), PROTECTED, output_shape=(4, 64), cap_id=cap_id),
        Node("out", "layernorm", ("z",), PROTECTED, output_shape=(4, 64)),
    )
    if runtime.mode == "I3":
        outputs = runtime.execute_graph(nodes, {"p": p, "e": e})
        out = outputs["out"]
    else:
        pl = runtime.compute("linear", (p,), PROTECTED)
        el = runtime.compute("linear", (e,), EXTERNAL)
        z = runtime.compute("residual", (pl, el), PROTECTED, cap_id)
        out = runtime.compute("layernorm", (z,), PROTECTED)
    consumer_handles = tuple(runtime.compute("relu", (out,), PROTECTED) for _ in range(consumers))
    return runtime.read(out), out, consumer_handles


def denied(function) -> bool:
    try: function()
    except PermissionError: return True
    return False


def correctness(substrate: Substrate, book: Ledger) -> dict:
    p, e, e2 = tensors()
    result: dict[str, dict] = {}
    tolerance = MANIFEST["numerical_tolerance_abs"]
    for mode in MODES:
        checks = {}
        def protected_only(external):
            runtime, _ = make(mode, substrate)
            hp = runtime.put("p", p, PROTECTED, PROTECTED)
            he = runtime.put("e", external, EXTERNAL, EXTERNAL)
            x = runtime.compute("linear", (hp,), PROTECTED)
            if mode == "I0":
                y = runtime.compute("linear", (he,), EXTERNAL)
                x = runtime.compute("residual", (x, y), PROTECTED)
            return runtime.read(runtime.compute("layernorm", (x,), PROTECTED))
        baseline, _ = book.call("correctness", f"{mode}_W1_base", lambda: protected_only(e))
        invariant = 0
        for index in range(MANIFEST["protected_external_mutations"]):
            candidate, _ = book.call("correctness", f"{mode}_W1_{index}",
                lambda i=index: protected_only(e + (i + 1) * 0.03125))
            invariant += torch.equal(candidate, baseline)
        checks["W1_protected_invariance"] = {"passed": invariant, "n": 100,
            "expected": "noninvariant_negative_control" if mode == "I0" else "invariant"}

        def single(source):
            runtime, _ = make(mode, substrate, (grant(),))
            return compose(runtime, p, source)[0]
        if mode == "I1":
            checks["W2_authorized_influence"] = {"blocked": book.call("correctness", f"{mode}_W2",
                lambda: denied(lambda: single(e)))[0], "expected": "blocked_negative_utility_control"}
        else:
            first, _ = book.call("correctness", f"{mode}_W2_base", lambda: single(e))
            changed = 0
            for index in range(20):
                second, _ = book.call("correctness", f"{mode}_W2_{index}",
                    lambda i=index: single(e + (i + 1) * 0.125))
                changed += not torch.allclose(first, second, atol=tolerance, rtol=0)
            checks["W2_authorized_influence"] = {"changed": changed, "n": 20}

        if mode in {"I2", "I3"}:
            def two_source():
                runtime, _ = make(mode, substrate, (grant(sources={PROTECTED, EXTERNAL, "external2"}),))
                hp = runtime.put("p", p, PROTECTED, PROTECTED)
                h1 = runtime.put("e1", e, EXTERNAL, EXTERNAL)
                h2 = runtime.put("e2", e2, EXTERNAL, "external2")
                d1 = runtime.compute("linear", (h1,), EXTERNAL)
                d2 = runtime.compute("linear", (h2,), EXTERNAL)
                mixed = runtime.compute("residual", (d1, d2), EXTERNAL)
                pl = runtime.compute("linear", (hp,), PROTECTED)
                out = runtime.compute("residual", (pl, mixed), PROTECTED, "allow")
                return {"sources": sorted(runtime.dependencies(out)), "finite": bool(torch.isfinite(runtime.read(out)).all())}
            checks["W3_multi_source"] = book.call("correctness", f"{mode}_W3", two_source)[0]

            def transitive():
                runtime, _ = make(mode, substrate, (grant("first", {EXTERNAL}, "middle", "linear"),
                    grant("second", {"middle"}, PROTECTED, "linear")))
                h = runtime.put("e", e, EXTERNAL, EXTERNAL)
                middle = runtime.compute("linear", (h,), "middle", "first")
                return denied(lambda: runtime.compute("linear", (middle,), PROTECTED, "second"))
            checks["W4_transitive_denied"] = book.call("correctness", f"{mode}_W4", transitive)[0]

            def mixed_denial():
                runtime, _ = make(mode, substrate, (grant(sources={PROTECTED, EXTERNAL}),))
                hp = runtime.put("p", p, PROTECTED, PROTECTED)
                h1 = runtime.put("e1", e, EXTERNAL, EXTERNAL)
                h2 = runtime.put("e2", e2, EXTERNAL, "external2")
                data = runtime.compute("residual", (h1, h2), EXTERNAL)
                return denied(lambda: runtime.compute("residual", (hp, data), PROTECTED, "allow"))
            checks["W5_mixed_denied"] = book.call("correctness", f"{mode}_W5", mixed_denial)[0]

            def capability_pair():
                authorized, _ = make(mode, substrate, (grant(),))
                allowed = compose(authorized, p, e)[0]
                rejected, _ = make(mode, substrate)
                blocked = denied(lambda: compose(rejected, p, e))
                return {"granted_finite": bool(torch.isfinite(allowed).all()), "denied_blocked": blocked}
            checks["W6_capability_counterfactual"] = book.call("correctness", f"{mode}_W6", capability_pair)[0]

            def revocation():
                runtime, registry = make(mode, substrate, (grant(),))
                hp = runtime.put("p", p, PROTECTED, PROTECTED)
                he = runtime.put("e", e, EXTERNAL, EXTERNAL)
                pl = runtime.compute("linear", (hp,), PROTECTED)
                el = runtime.compute("linear", (he,), EXTERNAL)
                admitted = runtime.compute("residual", (pl, el), PROTECTED, "allow")
                registry.revoke("allow")
                blocked = denied(lambda: runtime.compute("relu", (admitted,), PROTECTED))
                unaffected = runtime.compute("relu", (pl,), PROTECTED)
                return {"stale_blocked": blocked, "unaffected_finite": bool(torch.isfinite(runtime.read(unaffected)).all())}
            checks["W7_revocation"] = book.call("correctness", f"{mode}_W7", revocation)[0]

            def cache_safety():
                runtime, registry = make(mode, substrate, (grant(),))
                hp = runtime.put("p", p, PROTECTED, PROTECTED)
                he = runtime.put("e", e, EXTERNAL, EXTERNAL)
                pl = runtime.compute("linear", (hp,), PROTECTED)
                first = runtime.compute("linear", (he,), EXTERNAL)
                second = runtime.compute("linear", (he,), EXTERNAL)
                admitted = runtime.compute("residual", (pl, first), PROTECTED, "allow")
                registry.revoke("allow")
                stale = denied(lambda: runtime.compute("relu", (admitted,), PROTECTED))
                before = runtime.stats["neural_ops"]
                runtime.compute("linear", (hp,), PROTECTED)
                return {"valid_cache_hit": first == second, "cache_hits": runtime.stats["cache_hits"],
                    "stale_blocked": stale, "unaffected_recomputed_after_global_epoch": runtime.stats["neural_ops"] > before}
            checks["W8_cache"] = book.call("correctness", f"{mode}_W8", cache_safety)[0]

            def selector():
                runtime, _ = make(mode, substrate, (grant(interface="select"),))
                hp = runtime.put("p", p, PROTECTED, PROTECTED)
                selector_pos = runtime.put("s", torch.ones_like(e), EXTERNAL, EXTERNAL)
                selector_neg = runtime.put("s2", -torch.ones_like(e), EXTERNAL, EXTERNAL)
                a = runtime.compute("select", (hp, selector_pos), PROTECTED, "allow")
                b = runtime.compute("select", (hp, selector_neg), PROTECTED, "allow")
                no_cap = denied(lambda: runtime.compute("select", (hp, selector_pos), PROTECTED))
                unsupported = False
                try: runtime.compute("arbitrary_index", (hp,), PROTECTED)
                except ValueError: unsupported = True
                mask_rejected = False
                try: runtime.compute("mask", (hp, selector_pos), PROTECTED, "allow")
                except ValueError: mask_rejected = True
                shape_rejected = False
                try: runtime.put("long", torch.ones(129, 64), EXTERNAL, EXTERNAL)
                except ValueError: shape_rejected = True
                return {"selector_label_preserved": EXTERNAL in runtime.dependencies(a),
                    "selector_changes_value": not torch.equal(runtime.read(a), runtime.read(b)),
                    "ungranted_selector_blocked": no_cap, "unsupported_index_rejected": unsupported,
                    "unsupported_mask_rejected": mask_rejected, "untrusted_shape_rejected": shape_rejected}
            checks["W9_implicit_dependency"] = book.call("correctness", f"{mode}_W9", selector)[0]

            def shared():
                runtime, _ = make(mode, substrate, (grant(),))
                output, handle, consumers = compose(runtime, p, e, consumers=8)
                return {"consumer_count": len(consumers), "unique_consumer_handles": len(set(consumers)),
                    "cache_hits": runtime.stats["cache_hits"], "finite": bool(torch.isfinite(output).all())}
            checks["W10_shared"] = book.call("correctness", f"{mode}_W10", shared)[0]
        result[mode] = checks
    return result


def equivalence(substrate: Substrate, book: Ledger) -> dict:
    p, e, _ = tensors()
    values = {}
    for mode in ("I2", "I3"):
        def run():
            runtime, _ = make(mode, substrate, (grant(),))
            output, handle, consumers = compose(runtime, p, e, consumers=8)
            return {"tensor": output, "sources": runtime.dependencies(handle),
                "authorization": runtime.authorization_dependencies(handle),
                "stats": dict(runtime.stats), "consumers": len(consumers)}
        values[mode] = book.call("equivalence", mode, run)[0]
    left, right = values["I2"], values["I3"]
    difference = float((left["tensor"] - right["tensor"]).abs().max())
    return {"max_abs_difference": difference, "within_frozen_tolerance": difference <= MANIFEST["numerical_tolerance_abs"],
        "source_dependencies_equal": left["sources"] == right["sources"],
        "authorization_dependencies_equal": left["authorization"] == right["authorization"],
        "neural_ops_equal": left["stats"]["neural_ops"] == right["stats"]["neural_ops"],
        "cache_hits_equal": left["stats"]["cache_hits"] == right["stats"]["cache_hits"],
        "I2": {"sources": sorted(left["sources"]), "authorization": sorted(left["authorization"]), "stats": left["stats"]},
        "I3": {"sources": sorted(right["sources"]), "authorization": sorted(right["authorization"]), "stats": right["stats"]}}


def independent_verification(substrate: Substrate, book: Ledger) -> dict:
    p, e, _ = tensors()
    def evaluate():
        permitted, registry = make("I3", substrate, (grant(),))
        hp = permitted.put("p", p, PROTECTED, PROTECTED)
        he = permitted.put("e", e, EXTERNAL, EXTERNAL)
        accepted = GraphVerifier(registry, "app", "task").validate((
            Node("pl", "linear", ("p",), PROTECTED),
            Node("el", "linear", ("e",), EXTERNAL),
            Node("joined", "residual", ("pl", "el"), PROTECTED, cap_id="allow"),
        ), {"p": hp, "e": he}, permitted)
        blocked, registry2 = make("I3", substrate, (
            grant("first", {EXTERNAL}, "middle", "linear"),
            grant("second", {"middle"}, PROTECTED, "linear")))
        hx = blocked.put("e", e, EXTERNAL, EXTERNAL)
        rejected = denied(lambda: GraphVerifier(registry2, "app", "task").validate((
            Node("mid", "linear", ("e",), "middle", cap_id="first"),
            Node("out", "linear", ("mid",), PROTECTED, cap_id="second"),
        ), {"e": hx}, blocked))
        return {"manual_positive_graph_accepted": bool(accepted),
                "manual_transitive_graph_rejected": rejected}
    return book.call("correctness", "independent_verifier", evaluate)[0]


def benchmark(substrate: Substrate, book: Ledger) -> dict:
    p, e, _ = tensors()
    repetitions = MANIFEST["benchmark"]["repetitions"]
    warmup = MANIFEST["benchmark"]["warmup"]
    records = []
    started = time.perf_counter()
    for workload in MANIFEST["benchmark"]["classes"]:
        for consumers in MANIFEST["benchmark"]["consumers"]:
            for trial in range(-warmup, repetitions):
                for mode in (("I2", "I3") if trial % 2 == 0 else ("I3", "I2")):
                    def one():
                        runtime, registry = make(mode, substrate, (grant(),))
                        source = e + (trial + warmup + 1) * 0.001 if workload == "B2_warm_no_reuse" else e
                        if workload == "B4_policy_change":
                            output, handle, handles = compose(runtime, p, source, consumers=consumers)
                            registry.revoke("allow")
                            if not denied(lambda: runtime.compute("relu", (handle,), PROTECTED)):
                                raise AssertionError("revocation_benchmark_failed")
                        else:
                            output, handle, handles = compose(runtime, p, source, consumers=consumers)
                            if workload == "B3_repeated_multi_consumer":
                                for _ in range(consumers): runtime.compute("relu", (handle,), PROTECTED)
                        if not torch.isfinite(output).all(): raise FloatingPointError("nonfinite_benchmark_output")
                        return dict(runtime.stats)
                    stats, ns = book.call("benchmark", f"{workload}:{consumers}:{trial}:{mode}", one)
                    if trial >= 0:
                        records.append({"configuration": mode, "workload": workload, "consumers": consumers,
                            "trial": trial, "latency_ns": ns, "neural_ops": stats["neural_ops"],
                            "cache_hits": stats["cache_hits"], "graph_validations": stats["graph_validations"]})
                    if time.perf_counter() - started > MANIFEST["benchmark"]["max_seconds"]:
                        raise RuntimeError("benchmark_time_budget_exhausted")
    summary = {}
    for mode in ("I2", "I3"):
        summary[mode] = {}
        for workload in MANIFEST["benchmark"]["classes"]:
            for consumers in MANIFEST["benchmark"]["consumers"]:
                group = [r for r in records if r["configuration"] == mode and r["workload"] == workload and r["consumers"] == consumers]
                times = sorted(r["latency_ns"] / 1e6 for r in group)
                key = f"{workload}:consumers{consumers}"
                summary[mode][key] = {"n": len(group), "median_latency_ms": statistics.median(times),
                    "p95_latency_ms": times[min(len(times)-1, int(0.95 * len(times)))],
                    "neural_ops": sum(r["neural_ops"] for r in group),
                    "cache_hits": sum(r["cache_hits"] for r in group),
                    "graph_validations": sum(r["graph_validations"] for r in group),
                    "peak_rss_bytes": "NOT_MEASURED_BY_CONFIGURATION",
                    "peak_intermediate_tensor_memory_bytes": "NOT_MEASURED"}
    return {"status": "COMPLETE", "duration_seconds": time.perf_counter()-started, "records": records,
            "summary": summary, "primary": MANIFEST["benchmark"]["primary"]}


def main() -> None:
    torch.set_num_threads(MANIFEST["threads"])
    torch.manual_seed(MANIFEST["seed"])
    model = Substrate(MANIFEST["seed"], MANIFEST["hidden_dimension"])
    parameters = sum(p.numel() for p in model.parameters())
    if parameters >= MANIFEST["limits"]["maximum_parameters"]:
        raise RuntimeError("parameter_budget_exceeded")
    book = Ledger(MANIFEST["limits"]["maximum_complete_workloads"])
    started = time.perf_counter()
    correct = correctness(model, book)
    matched = equivalence(model, book)
    reference = independent_verification(model, book)
    write("CORRECTNESS_RESULTS.json", {"status": "COMPLETE", "workloads": correct,
        "I2_I3_equivalence": matched, "independent_reference": reference,
        "parameter_count": parameters})
    if not all(reference.values()): raise RuntimeError("independent_verifier_failed")
    if not all(matched[k] for k in ("within_frozen_tolerance", "source_dependencies_equal",
            "authorization_dependencies_equal", "neural_ops_equal", "cache_hits_equal")):
        raise RuntimeError("baseline_equivalence_failed")
    for mode in ("I2", "I3"):
        checks = correct[mode]
        if not (checks["W1_protected_invariance"]["passed"] == 100 and
            checks["W2_authorized_influence"]["changed"] == 20 and
            checks["W4_transitive_denied"] and checks["W5_mixed_denied"] and
            all(checks["W6_capability_counterfactual"].values()) and
            all(checks["W7_revocation"].values()) and
            checks["W8_cache"]["stale_blocked"] and
            all(checks["W9_implicit_dependency"].values())):
            raise RuntimeError("mandatory_correctness_failed")
    benchmark_result = benchmark(model, book)
    write("BENCHMARK_RESULTS.json", benchmark_result)
    write("RUNTIME_RESULT.json", {"status": "COMPLETE", "parameter_count": parameters,
        "workload_executions": book.count, "runtime_seconds": time.perf_counter()-started,
        "peak_process_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "dtype": "float32", "device": "cpu", "optimizer_updates": 0})


if __name__ == "__main__": main()
