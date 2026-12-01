"""Offline CPU fallback for the public development evaluation, not held-out data."""
import argparse
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import resource
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1]), str(HERE)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    os.environ["HF_HOME"] = str(HERE.parents[1] / "neural_state_firewall/.cache/huggingface")
    os.environ["HF_HUB_OFFLINE"] = "1"
    import torch
    from npb_core.providers import HuggingFaceProvider
    from neural.proposal_provider import NeuralProposalProvider
    from evaluation.run import lock_manifest, run
    torch.set_num_threads(2)
    torch.manual_seed(53)
    started = time.monotonic()
    metadata = {"python": sys.version, "platform": platform.platform(), "cpu_count": os.cpu_count(),
        "versions": {name: importlib.metadata.version(name) for name in ("torch", "transformers", "tokenizers", "numpy")},
        "claims": "Public development; offline fallback; distinct from partial Qwen1.5B Colab run.",
        "status": "running", "cost_usd": None}
    try:
        provider = HuggingFaceProvider("Qwen/Qwen2.5-0.5B-Instruct", revision="7ae557604adf67be50417f59c2c2f167def9a775")
        if provider.device != "cpu":
            raise RuntimeError("cpu_required")
        neural = NeuralProposalProvider(provider.model, provider.tokenizer)
        metadata.update(ordinary_provider=provider.identity, neural_provider=neural.identity)
        for name, manifest in (("development", HERE / "evaluation/manifest.json"),
                               ("readable-development", HERE / "evaluation_inputs/readable_development.json")):
            lock = args.output / (name + "-manifest-lock.json")
            lock_manifest(manifest, lock)
            print("Starting", name, flush=True)
            run(args.output / name, lock_path=lock, provider=provider, neural_provider=neural)
            print("Completed", name, flush=True)
        metadata["status"] = "completed"
    except Exception:
        metadata["status"] = "failed"
        (args.output / "failure.log").write_text(traceback.format_exc())
        raise
    finally:
        usage = resource.getrusage(resource.RUSAGE_SELF)
        metadata.update(wall_seconds_including_setup=time.monotonic()-started,
                        process_cpu_seconds=usage.ru_utime+usage.ru_stime,
                        peak_rss=usage.ru_maxrss,
                        peak_rss_units="bytes" if sys.platform == "darwin" else "KiB")
        (args.output / "environment.json").write_text(json.dumps(metadata, indent=2)+"\n")


if __name__ == "__main__":
    main()
