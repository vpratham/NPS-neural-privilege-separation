"""Execute via `colab exec -f`; first upload npb-support.zip to /content/.

Set NPB_MODEL to enable a real-model smoke run. Source and reports contain only
the synthetic fixture. Existing outputs are never silently overwritten.
"""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

archive_path = Path("/content/npb-support.zip")
source_hash = hashlib.sha256(archive_path.read_bytes()).hexdigest()
root = Path("/content") / ("npb-support-" + source_hash[:12])
root.mkdir(exist_ok=False)
with zipfile.ZipFile(archive_path) as archive:
    for name in archive.namelist():
        target = (root / name).resolve()
        if not target.is_relative_to(root) or name.endswith("/"):
            raise ValueError("invalid_archive_member")
    archive.extractall(root)
manifest = json.loads((root / "source_manifest.json").read_text())
for name, expected in manifest.items():
    if hashlib.sha256((root / name).read_bytes()).hexdigest() != expected:
        raise ValueError("source_hash_mismatch")
results = root / "results"
results.mkdir()
entry = root / "permission-boundary/run_support_demo.py"


def run(label, args):
    try:
        completed = subprocess.run(args, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=1200)
        output, code = completed.stdout, completed.returncode
    except subprocess.TimeoutExpired as error:
        output = error.stdout or ""
        if isinstance(output, bytes):
            output = output.decode("utf-8", "replace")
        output += "\nSubprocess exceeded its 1200-second deadline.\n"
        code = 124
    (results / (label + ".log")).write_text(output)
    print(output)
    return code


codes = {}
codes["tests"] = run("tests", [sys.executable, str(entry), "check"])
codes["fixture"] = run("fixture", [sys.executable, str(entry), "demo", "--provider", "fixture",
                                      "--output-dir", str(results / "fixture")])
model = os.environ.get("NPB_MODEL", "")
if model:
    codes["dependencies"] = run("dependencies", [sys.executable, "-m", "pip", "install", "transformers==4.57.6"])
    if codes["dependencies"] == 0:
        codes["model"] = run("model", [sys.executable, str(entry), "demo", "--provider", "hf", "--model", model,
            "--revision", os.environ.get("NPB_MODEL_REVISION", "main"), "--output-dir", str(results / "model")])
shutil.copyfile(root / "source_manifest.json", results / "source_manifest.json")
(results / "execution.json").write_text(json.dumps({"archive_sha256": source_hash,
    "return_codes": codes, "model_requested": model or None}, indent=2) + "\n")
destination = Path("/content/npb-support-results.zip")
if destination.exists():
    raise FileExistsError(str(destination))
with zipfile.ZipFile(destination, "x", compression=zipfile.ZIP_DEFLATED) as archive:
    for path in sorted(results.rglob("*")):
        # SQLite is ephemeral authority storage, not a shareable research artifact.
        if path.is_file() and path.suffix != ".sqlite":
            archive.write(path, path.relative_to(results))
print(json.dumps({"artifact": str(destination), "return_codes": codes}))
if any(codes.values()):
    raise RuntimeError("Colab validation failed; download the results archive for diagnostics")
