"""Run bounded TLC checks and negative controls into a new evidence directory."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--java", required=True)
    parser.add_argument("--jar", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    source = Path(__file__).resolve().parent / "v2"
    configs = [("main", "NPBBroker", "NPBBrokerMC", None),
               ("multi", "NPBBroker", "NPBBrokerMultiMC", None),
               ("replay", "NPBBrokerReplayFault", "NPBBrokerReplayFaultMC", "AtMostOneEffectPerGrant"),
               ("identity", "NPBBrokerIdentityFault", "NPBBrokerIdentityFaultMC", "CommittedIdentityMatches")]
    files = sorted(set(source / (module + ".tla") for _, module, _, _ in configs)
                   | set(source / (config + ".cfg") for _, _, config, _ in configs))
    metadata = {"source_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
                "jar_sha256": hashlib.sha256(args.jar.read_bytes()).hexdigest(), "runs": {}}
    (output / "java-version.log").write_text(subprocess.run([args.java, "-version"],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=True).stdout)
    for label, module, config, expected_failure in configs:
        command = [args.java, "-XX:+UseParallelGC", "-jar", str(args.jar.resolve()), "-workers", "1",
                   "-deadlock", "-metadir", str(output / (label + "-states")),
                   "-config", config + ".cfg"]
        if expected_failure:
            command += ["-dumpTrace", "json", str(output / (label + "-counterexample.json"))]
        command += [module + ".tla"]
        with (output / (label + ".log")).open("x") as log:
            result = subprocess.run(command, cwd=source, stdout=log, stderr=subprocess.STDOUT, timeout=600)
        text = (output / (label + ".log")).read_text()
        passed = ((result.returncode == 0 and "Model checking completed. No error has been found." in text)
                  if expected_failure is None else
                  (result.returncode == 12 and f"Invariant {expected_failure} is violated" in text
                   and (output / (label + "-counterexample.json")).is_file()))
        metadata["runs"][label] = {"command": command, "exit_code": result.returncode,
                                  "expected_violation": expected_failure, "passed": passed}
        (output / "manifest.json").write_text(json.dumps(metadata, indent=2) + "\n")
        print(label, "PASS" if passed else "FAIL", flush=True)
        if not passed:
            raise RuntimeError("unexpected_TLC_result:" + label)


if __name__ == "__main__":
    main()
