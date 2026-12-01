"""Bundle only required source/test files for Colab; exclude credentials and runs."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import zipfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--runner", type=Path, help="Also write a self-contained script for colab run")
    parser.add_argument("--model", default="", help="Optional model for the embedded Colab runner")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    files = list((root / "permission-boundary/npb_core").rglob("*.py"))
    files += list((root / "nps_gateway").glob("*.py"))
    files += [root / "permission-boundary/neural_state_firewall" / name
              for name in ("__init__.py", "capabilities.py", "artifacts.py", "runtime.py")]
    files += [root / "permission-boundary/run_support_demo.py"]
    files = sorted(files)
    manifest = {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest() for path in files}
    with zipfile.ZipFile(args.output, "x", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, path.relative_to(root))
        archive.writestr("source_manifest.json", json.dumps(manifest, indent=2))
    if args.runner:
        encoded = base64.b64encode(args.output.read_bytes()).decode("ascii")
        prefix = ("import base64, os\nfrom pathlib import Path\n"
                  f"Path('/content/npb-support.zip').write_bytes(base64.b64decode({encoded!r}))\n"
                  f"os.environ['NPB_MODEL'] = {args.model!r}\n")
        with args.runner.open("x") as stream:
            stream.write(prefix + (root / "permission-boundary/colab_support.py").read_text())
    print(json.dumps({"archive": str(args.output), "source_files": len(files),
                      "sha256": hashlib.sha256(args.output.read_bytes()).hexdigest()}))


if __name__ == "__main__":
    main()
