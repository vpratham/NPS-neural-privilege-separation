"""Real CPU hook smoke for the pinned Qwen2.5 0.5B model."""
from __future__ import annotations

import json
import os
from pathlib import Path
import resource
import time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer


MODEL_DIR = Path("/private/tmp/nps_lite_01_model")
RESULTS = Path(os.environ.get("NPS_LITE_RESULTS_DIR", str(Path(__file__).resolve().parent / "results")))


def main() -> None:
    if (RESULTS / "smoke.json").exists() or (RESULTS / "smoke_ledger.jsonl").exists():
        raise FileExistsError("smoke_evidence_already_exists")
    torch.set_num_threads(4)
    started = time.perf_counter()
    tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(MODEL_DIR, dtype=torch.float32, local_files_only=True).eval().to("cpu")
    load_seconds = time.perf_counter() - started
    prompt = tokenizer.apply_chat_template([{"role": "system", "content": "Reply with one letter."},
                                            {"role": "user", "content": "Choose A."}], tokenize=False, add_generation_prompt=True)
    inputs = tokenizer(prompt, return_tensors="pt")
    layers = model.model.layers
    layer_id = len(layers) // 2
    captures = []

    def capture(_module, _args, output):
        tensor = output[0] if isinstance(output, tuple) else output
        captures.append(tensor.detach().float().cpu().clone())

    RESULTS.mkdir(exist_ok=True)
    ledger_path = RESULTS / "smoke_ledger.jsonl"
    timings = {}
    with torch.inference_mode():
        for label, modifier in (("baseline", None), ("identity", "identity"), ("perturb", "perturb")):
            def hook(module, args, output):
                tensor = output[0] if isinstance(output, tuple) else output
                if modifier == "identity":
                    changed = tensor.clone()
                else:
                    changed = tensor.clone()
                    changed[:, -1, 0] += 1.0
                return (changed, *output[1:]) if isinstance(output, tuple) else changed
            handles = [layers[layer_id].register_forward_hook(capture)]
            if modifier:
                handles.append(layers[layer_id].register_forward_hook(hook))
            with ledger_path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps({"event": "reserved", "phase": "smoke", "label": label, "sequences": 1, "timestamp": time.time()}) + "\n")
                stream.flush(); os.fsync(stream.fileno())
            t0 = time.perf_counter()
            logits = model(**inputs, use_cache=False).logits[:, -1, :].float().cpu()
            timings[label] = time.perf_counter() - t0
            if label == "baseline": baseline = logits
            elif label == "identity": identity = logits
            else: perturb = logits
            for handle in handles:
                handle.remove()
            with ledger_path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps({"event": "completed", "phase": "smoke", "label": label, "timestamp": time.time()}) + "\n")
                stream.flush(); os.fsync(stream.fileno())
    report = {"model_path": str(MODEL_DIR), "architecture": type(model).__name__,
              "layers": len(layers), "hidden_size": model.config.hidden_size, "hook_layer": layer_id,
              "capture_shapes": [list(t.shape) for t in captures], "dtype": str(captures[0].dtype),
              "identity_max_abs_logit_delta": float((baseline - identity).abs().max()),
              "perturb_max_abs_logit_delta": float((baseline - perturb).abs().max()),
              "input_tokens": int(inputs["input_ids"].shape[1]), "load_seconds": load_seconds,
              "forward_seconds": timings, "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
              "sequence_evaluations": 3, "forward_invocations": 3}
    (RESULTS / "smoke.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    assert report["identity_max_abs_logit_delta"] == 0.0
    assert report["perturb_max_abs_logit_delta"] > 0.0


if __name__ == "__main__":
    main()
