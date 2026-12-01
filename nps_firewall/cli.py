import argparse
import json
from pathlib import Path
import subprocess
import sys
from .core import invoice_demo

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("demo", "positive-control", "benchmark"))
    parser.add_argument("--adversarial", action="store_true")
    parser.add_argument("--backend", choices=("scripted", "adversarial"), default="scripted")
    args = parser.parse_args()
    if args.command == "benchmark":
        runner = Path(__file__).resolve().parent.parent / "experiments" / "nps_firewall_v01" / "run_benchmark.py"
        subprocess.run([sys.executable, str(runner), "--backend", args.backend], check=True)
        return
    print(json.dumps(invoice_demo(args.adversarial, args.command == "positive-control"), indent=2, sort_keys=True))
