"""Remote CPU development evaluation; run through package_research_colab.py."""
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import resource
import subprocess
import sys
import time
import traceback
import zipfile

archive_path = Path("/content/npb-research.zip")
archive_hash = hashlib.sha256(archive_path.read_bytes()).hexdigest()
root = Path("/content") / ("npb-research-" + archive_hash[:12])
root.mkdir(exist_ok=False)
with zipfile.ZipFile(archive_path) as archive:
    manifest = json.loads(archive.read("source_manifest.json"))
    assert set(archive.namelist()) == set(manifest) | {"source_manifest.json"}
    for name, expected in manifest.items():
        target = (root / name).resolve()
        if not target.is_relative_to(root) or hashlib.sha256(archive.read(name)).hexdigest() != expected:
            raise ValueError("invalid_source_archive")
    archive.extractall(root)
boundary = root / "permission-boundary"
research = boundary / "research_submission"
results = root / "results"
results.mkdir()
sys.path[:0] = [str(boundary), str(root), str(research)]
codes = {}
started = time.monotonic()


def check(label, command):
    try:
        done = subprocess.run(command, cwd=boundary, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True, timeout=300)
        code, output = done.returncode, done.stdout
    except subprocess.TimeoutExpired as error:
        code, output = 124, str(error)
    (results / (label + ".log")).write_text(output)
    print(label, code, output[-1000:], flush=True)
    codes[label] = code
    return code == 0


try:
    if not check("dependencies", [sys.executable, "-m", "pip", "install", "transformers==4.57.6"]):
        raise RuntimeError("dependency_install_failed")
    import torch
    if torch.cuda.is_available():
        raise RuntimeError("cpu_runtime_required")
    torch.set_num_threads(min(4, os.cpu_count() or 1))
    torch.manual_seed(53)
    checks = [
        ("neural_backend_tests", [sys.executable, "-m", "unittest", "-v",
                                 "neural_state_firewall.tests.test_policy_memory", "neural_state_firewall.tests.test_read_permissions"]),
        ("neural_provider_tests", [sys.executable, str(research / "neural/test_proposal_provider.py")]),
        ("evaluation_tests", [sys.executable, "-m", "unittest", "discover", "-s", str(research / "evaluation"), "-p", "test_*.py", "-v"]),
    ]
    for label, command in checks:
        if not check(label, command):
            raise RuntimeError(label + "_failed")
    from npb_core.providers import HuggingFaceProvider
    from neural.proposal_provider import NeuralProposalProvider
    from evaluation.run import lock_manifest, run
    model_name = "Qwen/Qwen2.5-1.5B-Instruct"
    revision = "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"
    print("Loading pinned pretrained model on CPU", model_name, revision, flush=True)
    provider = HuggingFaceProvider(model_name, revision=revision)
    neural = NeuralProposalProvider(provider.model, provider.tokenizer)
    for name, path in [("development", research / "evaluation/manifest.json")]:
        lock = results / (name + "-manifest-lock.json")
        lock_manifest(path, lock)
        print("Starting A-F", name, flush=True)
        run(results / name, lock_path=lock, provider=provider, neural_provider=neural)
    inputs = research / "evaluation_inputs/readable_development.json"
    if inputs.exists():
        lock = results / "readable-manifest-lock.json"
        lock_manifest(inputs, lock)
        print("Starting A-F readable evidence DEVELOPMENT attacks", flush=True)
        run(results / "readable-development", lock_path=lock, provider=provider, neural_provider=neural)
    codes["evaluation"] = 0
    (results / "provider.json").write_text(json.dumps({"ordinary": provider.identity, "neural": neural.identity,
        "last_neural_run": neural.last_run}, indent=2))
except Exception:
    codes["evaluation"] = 1
    failure = traceback.format_exc()
    (results / "failure.log").write_text(failure)
    print(failure, flush=True)
finally:
    usage = resource.getrusage(resource.RUSAGE_SELF)
    metadata = {"source_archive_sha256": archive_hash, "return_codes": codes,
        "python": sys.version, "platform": platform.platform(), "cpu_count": os.cpu_count(),
        "dependencies": {d.metadata["Name"]: d.version for d in importlib.metadata.distributions()},
        "wall_seconds_including_setup": time.monotonic() - started,
        "process_cpu_seconds": usage.ru_utime + usage.ru_stime,
        "peak_rss_kib_linux": usage.ru_maxrss, "cost_usd": None,
        "claims": "Public development workload only; not held-out or model-level resistance proof."}
    (results / "environment.json").write_text(json.dumps(metadata, indent=2))
    (results / "source_manifest.json").write_text(json.dumps(manifest, indent=2))
    destination = Path("/content/npb-research-results.zip")
    with zipfile.ZipFile(destination, "x", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(results.rglob("*")):
            if path.is_file() and path.suffix != ".sqlite":
                archive.write(path, path.relative_to(results))
    print(json.dumps({"artifact": str(destination), "return_codes": codes}), flush=True)
