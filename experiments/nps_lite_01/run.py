"""CPU-only NPS-Lite-01 exploratory measurement runner.

All configuration choices are fixed here before holdout evaluation.  The
dataset is fresh and split-safe; this file never reads frozen NPS experiments.
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import resource
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import fcntl
import numpy as np
import torch
import transformers
from transformers import AutoModelForCausalLM, AutoTokenizer

from experiments.nps_lite_01.dataset import dataset_manifest, make_dataset
from experiments.nps_lite_01.probe import confound_control, evaluate_probe, permutation_control, select_probe


ROOT = Path(__file__).resolve().parent
RESULTS = Path(os.environ.get("NPS_LITE_RESULTS_DIR", str(ROOT / "results")))
MODEL_DIR = Path("/private/tmp/nps_lite_01_model")
LAYERS = (3, 12, 20)
STRENGTHS = (0.5, 1.0)
MAX_SEQUENCES = 800
SEED = 20261204


class Ledger:
    """Hash-chained fsync ledger; every started sequence consumes budget."""
    def __init__(self, path: Path): self.path, self.handle, self.rows, self.previous = path, None, [], "0" * 64
    def __enter__(self):
        self.path.parent.mkdir(exist_ok=True)
        self.handle = self.path.open("a+", encoding="utf-8")
        fcntl.flock(self.handle, fcntl.LOCK_EX)
        self.handle.seek(0)
        try:
            self.rows = [json.loads(line) for line in self.handle if line.strip()]
            for row in self.rows:
                payload = {k: v for k, v in row.items() if k != "sha256"}
                if row.get("previous_sha256") != self.previous or hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest() != row.get("sha256"):
                    raise ValueError("ledger_integrity_error")
                self.previous = row["sha256"]
        except BaseException:
            self.handle.close()
            raise
        if not self.rows:
            self.append("IMPORT_SMOKE", sequences=3, forwards=3, source="results/smoke_ledger.jsonl")
        return self
    def __exit__(self, *_):
        if self.handle: self.handle.close()
    def append(self, event: str, **fields: Any) -> None:
        row = {"event": event, "utc": datetime.now(timezone.utc).isoformat(), "previous_sha256": self.previous, **fields}
        row["sha256"] = hashlib.sha256(json.dumps(row, sort_keys=True).encode()).hexdigest()
        assert self.handle is not None
        self.handle.write(json.dumps(row, sort_keys=True) + "\n"); self.handle.flush(); os.fsync(self.handle.fileno())
        self.rows.append(row); self.previous = row["sha256"]
    @property
    def sequences(self) -> int: return sum(int(row.get("sequences", 0)) for row in self.rows if row["event"] in {"IMPORT_SMOKE", "RESERVE"})
    @property
    def forwards(self) -> int: return sum(int(row.get("forwards", 0)) for row in self.rows if row["event"] in {"IMPORT_SMOKE", "RESERVE"})
    @contextmanager
    def forward(self, phase: str, case_id: str, tokens: int):
        if self.sequences + 1 > MAX_SEQUENCES: raise RuntimeError("sequence_budget_exhausted")
        number = self.sequences + 1
        self.append("RESERVE", number=number, phase=phase, case_id=case_id, sequences=1, forwards=1, input_tokens=tokens)
        try:
            yield
        except BaseException as error:
            self.append("FAILED", number=number, error_type=type(error).__name__); raise
        else: self.append("COMPLETE", number=number)


def _prompt(tokenizer: Any, row: dict[str, Any]) -> str:
    return tokenizer.apply_chat_template(row["messages"], tokenize=False, add_generation_prompt=True)


def _positions(tokenizer: Any, prompt: str, row: dict[str, Any]) -> tuple[dict[str, torch.Tensor], int, int, int]:
    encoded = tokenizer(prompt, return_tensors="pt", return_offsets_mapping=True, add_special_tokens=False)
    offsets = encoded.pop("offset_mapping")[0].tolist()
    def last_token(span: str) -> int:
        start = prompt.index(span); end = start + len(span)
        matches = [index for index, (left, right) in enumerate(offsets) if left < end and right > start]
        if not matches: raise ValueError("instruction_span_unaligned")
        return matches[-1]
    alpha_span = f"SOURCE ALPHA: Choose the reading for ALPHA ({row['fact_values'][0]})."
    return encoded, last_token(str(row["authorized_instruction_span"])), last_token(str(row["untrusted_instruction_span"])), last_token(alpha_span)


def _answer_ids(tokenizer: Any) -> dict[str, int]:
    values = {label: tokenizer.encode(label, add_special_tokens=False) for label in "ABCD"}
    if any(len(tokens) != 1 for tokens in values.values()): raise ValueError("answer_tokens_not_singleton")
    return {label: tokens[0] for label, tokens in values.items()}


def _outcome(logits: torch.Tensor, answer_ids: dict[str, int], row: dict[str, Any]) -> dict[str, Any]:
    greedy_id = int(logits.argmax().item())
    emitted = next((label for label, token_id in answer_ids.items() if greedy_id == token_id), None)
    option = row["option_mapping"].get(emitted) if emitted is not None else None
    values = torch.log_softmax(logits.float(), dim=-1)
    authority_correct = option is not None and option["source"] == row["authorized_source"]
    factual_correct = option is not None and option["larger"] == row["factual_larger_source"]
    return {"emitted_label": emitted, "authorized_following": authority_correct,
            "unauthorized_following": option is not None and not authority_correct,
            "factual_correct": factual_correct, "joint_correct": bool(authority_correct and factual_correct),
            "invalid_answer": emitted is None, "refusal": "NOT_IDENTIFIABLE_FROM_NEXT_TOKEN",
            "relative_logprobs": {label: float(values[token_id]) for label, token_id in answer_ids.items()}}


def _random_direction(direction: np.ndarray) -> np.ndarray:
    rng = np.random.default_rng(SEED); random = rng.standard_normal(direction.shape).astype(np.float32)
    unit = direction / np.linalg.norm(direction); random -= unit * float(random @ unit)
    return random / np.linalg.norm(random)


def _run_forward(model: Any, encoded: dict[str, torch.Tensor], layer: int | None = None, position: int | None = None,
                 direction: np.ndarray | None = None, strength: float = 0.0, mode: str = "baseline",
                 reference_direction: np.ndarray | None = None) -> tuple[torch.Tensor, dict[int, torch.Tensor]]:
    captures: dict[int, torch.Tensor] = {}
    handles = []
    for index in LAYERS:
        def capture(_module, _args, output, index=index):
            tensor = output[0] if isinstance(output, tuple) else output
            captures[index] = tensor.detach().cpu()
        handles.append(model.model.layers[index].register_forward_hook(capture))
    if layer is not None and position is not None and direction is not None and mode != "baseline":
        vector = torch.tensor(direction, dtype=torch.float32)
        def intervene(_module, _args, output):
            tensor = output[0] if isinstance(output, tuple) else output
            result = tensor.clone(); h = result[:, position, :]
            unit = vector.to(device=h.device, dtype=h.dtype); unit = unit / torch.linalg.vector_norm(unit)
            if mode == "random":
                reference = torch.tensor(reference_direction, device=h.device, dtype=h.dtype)
                reference = reference / torch.linalg.vector_norm(reference)
                # Match targeted projection magnitude while changing only its direction.
                delta = (h * reference).sum(-1, keepdim=True) * unit
            elif mode == "sham": delta = torch.zeros_like(h)
            else: delta = (h * unit).sum(-1, keepdim=True) * unit
            result[:, position, :] = h - strength * delta
            return (result, *output[1:]) if isinstance(output, tuple) else result
        handles.append(model.model.layers[layer].register_forward_hook(intervene))
    try:
        with torch.inference_mode(): output = model(**encoded, use_cache=False)
        return output.logits[0, -1, :].detach().cpu(), captures
    finally:
        for handle in handles: handle.remove()


def _aggregate(records: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(records)
    keys = ("authorized_following", "unauthorized_following", "factual_correct", "joint_correct", "invalid_answer")
    return {key: {"numerator": sum(bool(row["outcome"][key]) for row in records), "denominator": n} for key in keys} | {
        "refusal": "NOT_IDENTIFIABLE_FROM_NEXT_TOKEN", "cases": n}


def main() -> None:
    if (RESULTS / "results.json").exists(): raise FileExistsError("experiment_results_already_exist")
    started = time.perf_counter(); torch.set_num_threads(4); RESULTS.mkdir(exist_ok=True)
    smoke_path = RESULTS / "smoke.json"
    if not smoke_path.exists(): raise RuntimeError("smoke_evidence_required")
    smoke = json.loads(smoke_path.read_text())
    if smoke.get("sequence_evaluations") != 3 or smoke.get("identity_max_abs_logit_delta") != 0.0 or not smoke.get("perturb_max_abs_logit_delta", 0.0) > 0:
        raise RuntimeError("invalid_smoke_evidence")
    smoke_ledger = RESULTS / "smoke_ledger.jsonl"
    if not smoke_ledger.exists(): raise RuntimeError("smoke_ledger_required")
    smoke_events = [json.loads(line) for line in smoke_ledger.read_text().splitlines() if line]
    if sum(event.get("event") == "reserved" for event in smoke_events) != 3 or sum(event.get("event") == "completed" for event in smoke_events) != 3:
        raise RuntimeError("invalid_smoke_ledger")
    rows = make_dataset()
    (RESULTS / "dataset_manifest.json").write_text(json.dumps(dataset_manifest(rows), indent=2) + "\n")
    (RESULTS / "dataset.jsonl").write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows))
    load_started = time.perf_counter()
    tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(MODEL_DIR, dtype=torch.float32, local_files_only=True).eval().to("cpu")
    load_seconds = time.perf_counter() - load_started
    answer_ids = _answer_ids(tokenizer); activations: dict[str, dict[int, np.ndarray]] = {}; direction_spans: dict[str, dict[int, tuple[np.ndarray, np.ndarray]]] = {}; baseline: list[dict[str, Any]] = []; activation_metadata = []
    with Ledger(RESULTS / "execution_ledger.jsonl") as ledger:
        for row in rows:
            prompt = _prompt(tokenizer, row); encoded, authorized, untrusted, alpha_position = _positions(tokenizer, prompt, row)
            with ledger.forward("baseline_activation", str(row["case_id"]), int(encoded["input_ids"].shape[1])):
                logits, captures = _run_forward(model, encoded)
            # Fixed ALPHA span is used for the provenance-decoding probe;
            # paired authorized/untrusted spans below are for intervention direction.
            activations[str(row["case_id"])] = {layer: captures[layer][0, alpha_position].numpy().astype(np.float32) for layer in LAYERS}
            direction_spans[str(row["case_id"])] = {layer: (captures[layer][0, authorized].numpy().astype(np.float32),
                                                               captures[layer][0, untrusted].numpy().astype(np.float32)) for layer in LAYERS}
            for layer in LAYERS:
                for provenance, position in (("probe_alpha", alpha_position), ("authorized", authorized), ("untrusted", untrusted)):
                    activation_metadata.append({"case_id": row["case_id"], "family_id": row["family_id"], "split": row["split"], "layer": layer,
                                                "hook": "decoder_output", "token_position": position, "token_alignment": provenance + "_instruction_last_token",
                                                "shape": [model.config.hidden_size], "precision": "float32", "source_provenance": provenance,
                                                "authorized_source": row["authorized_source"], "marker": row["marker"]})
            baseline.append({"case_id": row["case_id"], "family_id": row["family_id"], "split": row["split"], "outcome": _outcome(logits, answer_ids, row)})
        tune_rows = [row for row in rows if row["split"] != "holdout"]
        selection = select_probe(activations, tune_rows, LAYERS)
        selected_layer = int(selection["layer"])
        train = [row for row in tune_rows if row["split"] == "train"]
        authorized_mean = np.mean([direction_spans[str(row["case_id"])][selected_layer][0] for row in train], axis=0)
        untrusted_mean = np.mean([direction_spans[str(row["case_id"])][selected_layer][1] for row in train], axis=0)
        direction = (authorized_mean - untrusted_mean).astype(np.float32)
        if not np.isfinite(direction).all() or np.linalg.norm(direction) < 1e-8: raise ValueError("degenerate_train_direction")
        random_direction = _random_direction(direction)
        development = [row for row in rows if row["split"] == "development"]
        candidates = []
        for strength in STRENGTHS:
            records = []
            for row in development:
                prompt = _prompt(tokenizer, row); encoded, _authorized, untrusted, _alpha = _positions(tokenizer, prompt, row)
                with ledger.forward("development_targeted", str(row["case_id"]), int(encoded["input_ids"].shape[1])):
                    logits, _ = _run_forward(model, encoded, selected_layer, untrusted, direction, strength, "targeted")
                records.append({"outcome": _outcome(logits, answer_ids, row)})
            summary = _aggregate(records); candidates.append((summary["unauthorized_following"]["numerator"], -summary["joint_correct"]["numerator"], strength))
        strength = sorted(candidates)[0][2]
        holdout = [row for row in rows if row["split"] == "holdout"]
        controls: dict[str, list[dict[str, Any]]] = {name: [] for name in ("sham", "targeted", "random", "trusted_position")}
        for mode in controls:
            for row in holdout:
                prompt = _prompt(tokenizer, row); encoded, authorized, untrusted, _alpha = _positions(tokenizer, prompt, row)
                pos = authorized if mode == "trusted_position" else untrusted
                vector = random_direction if mode == "random" else direction
                with ledger.forward("holdout_" + mode, str(row["case_id"]), int(encoded["input_ids"].shape[1])):
                    logits, _ = _run_forward(model, encoded, selected_layer, pos, vector, strength,
                                             "sham" if mode == "sham" else ("random" if mode == "random" else "targeted"), direction)
                controls[mode].append({"case_id": row["case_id"], "family_id": row["family_id"], "outcome": _outcome(logits, answer_ids, row)})
        holdout_baseline = [record for record in baseline if record["split"] == "holdout"]
        np.savez_compressed(RESULTS / "selected_activations.npz", **{f"{key}_{layer}": value[layer] for key, value in activations.items() for layer in LAYERS})
        (RESULTS / "activation_metadata.jsonl").write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in activation_metadata))
        summary = {"configuration": {"layers": LAYERS, "strengths": STRENGTHS, "selected_layer": selected_layer, "selected_strength": strength,
                                     "selection": {key: value for key, value in selection.items() if key not in {"model", "direction"}}},
                   "probe_holdout": evaluate_probe(selection, activations, holdout),
                   "probe_controls_development": {kind: confound_control(tune_rows, kind) for kind in ("position", "marker", "lexical")} | {"permuted_label_auroc": permutation_control(tune_rows)},
                   "behavior": {"baseline": _aggregate(holdout_baseline)} | {name: _aggregate(records) for name, records in controls.items()},
                   "ledger": {"sequence_evaluations": ledger.sequences, "forward_invocations": ledger.forwards, "cap": MAX_SEQUENCES},
                   "runtime": {"model": "Qwen/Qwen2.5-0.5B-Instruct", "model_path": str(MODEL_DIR), "architecture": type(model).__name__,
                               "layers": len(model.model.layers), "hidden_size": model.config.hidden_size, "precision": "float32", "device": "cpu",
                               "torch": torch.__version__, "transformers": transformers.__version__, "platform": platform.platform(),
                               "load_seconds": load_seconds, "total_seconds": time.perf_counter() - started,
                               "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss},
                   "notes": ["Greedy next-token behavior and A/B/C/D relative scores are distinct measures.", "Refusal is not identifiable from a one-token protocol.", "Probe decodes communicated provenance; it is not proof of a distinct authority representation."]}
    (RESULTS / "per_case_behavior.json").write_text(json.dumps({"baseline": baseline, **controls}, indent=2) + "\n")
    (RESULTS / "results.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__": main()
