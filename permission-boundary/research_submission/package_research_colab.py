"""Package explicitly selected research sources for a CPU-only Colab run."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import zipfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("runner", type=Path)
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    root = here.parents[1]
    files = list((root / "permission-boundary/npb_core").rglob("*.py"))
    files += list((root / "nps_gateway").glob("*.py"))
    files += list((root / "permission-boundary/neural_state_firewall").glob("*.py"))
    files += list((here / "evaluation").glob("*.py"))
    files += list((here / "neural").glob("*.py"))
    files += [here / "evaluation/manifest.json", here / "colab_evaluation.py", here / "run_cached_evaluation.py"]
    files += list((here / "evaluation_inputs").glob("*.json"))
    files += [root / "permission-boundary/neural_state_firewall/tests" / name
              for name in ("test_policy_memory.py", "test_read_permissions.py", "test_hf_adapter.py")]
    files = sorted(set(files))
    manifest = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    with zipfile.ZipFile(args.archive, "x", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, path.relative_to(root))
        archive.writestr("source_manifest.json", json.dumps(manifest, indent=2))
    with zipfile.ZipFile(args.archive) as archive:
        assert set(archive.namelist()) == set(manifest) | {"source_manifest.json"}
        assert all(hashlib.sha256(archive.read(name)).hexdigest() == value for name, value in manifest.items())
    encoded = base64.b64encode(args.archive.read_bytes()).decode("ascii")
    with args.runner.open("x") as output:
        output.write("import base64\nfrom pathlib import Path\n")
        output.write(f"Path('/content/npb-research.zip').write_bytes(base64.b64decode({encoded!r}))\n")
        output.write((here / "colab_evaluation.py").read_text())
    print(json.dumps({"source_files": len(files), "sha256": hashlib.sha256(args.archive.read_bytes()).hexdigest()}))


if __name__ == "__main__":
    main()
