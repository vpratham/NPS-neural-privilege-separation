"""Reproduce pinned Git/identity search in disposable outputs, without inference."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from scan_history import HERE, ROOT, digest


def main():
    started = time.perf_counter(); logs = []
    with tempfile.TemporaryDirectory(prefix='nps017-') as directory:
        target = Path(directory)
        commands = [
            [sys.executable, str(HERE / 'scan_history.py'), '--output-dir', str(target / 'history')],
            [sys.executable, str(HERE / 'scan_structure.py'), '--output', str(target / 'structural_scan.json')],
        ]
        for command in commands:
            result = subprocess.run(command, cwd=ROOT, text=True, capture_output=True)
            logs.append({'command': command, 'exit_code': result.returncode,
                         'stdout': result.stdout, 'stderr': result.stderr})
            if result.returncode:
                raise RuntimeError(json.dumps(logs))
        matches = {}
        for relative, regenerated in [
            ('historical_objects.json', target / 'history/historical_objects.json'),
            ('CORPUS_IDENTIFIERS.json', target / 'history/CORPUS_IDENTIFIERS.json'),
            ('structural_scan.json', target / 'structural_scan.json'),
        ]:
            expected = digest((HERE / 'evidence' / relative).read_bytes())
            actual = digest(regenerated.read_bytes())
            if actual != expected:
                raise ValueError('Historical search not reproducible: ' + relative)
            matches[relative] = actual
    print(json.dumps({'matching_search_payloads': matches, 'logs': logs,
                      'wall_seconds': time.perf_counter() - started, 'experimental_model_calls': 0,
                      'meaning': 'Reproducible search; not an independent reconstruction or recovered membership.'}, indent=2))


if __name__ == '__main__':
    main()
