"""Rebuild candidate artifacts in a disposable directory and compare hashes."""
import json
from pathlib import Path
import tempfile

from build import HERE, build, sha
from verify import verify, read, read_records


def main():
    original = HERE/'draft_v1'
    with tempfile.TemporaryDirectory(prefix='nps-na-data-') as directory:
        output = Path(directory)/'candidate'
        build(output)
        expected = sorted(p.name for p in original.iterdir() if p.is_file())
        actual = sorted(p.name for p in output.iterdir() if p.is_file())
        if actual != expected:
            raise ValueError('Candidate file inventory differs')
        byte_matches = 0
        for name in expected:
            equal = sha((original/name).read_bytes()) == sha((output/name).read_bytes())
            byte_matches += equal
            if not equal and name not in ('BUILD_FREEZE.json', 'MANIFEST.json', 'records.jsonl.gz'):
                raise ValueError('Reproduction differs: '+name)
        initial, rebuilt = read(original/'BUILD_FREEZE.json'), read(output/'BUILD_FREEZE.json')
        if {k: v for k, v in initial.items() if k != 'environment'} != {k: v for k, v in rebuilt.items() if k != 'environment'}:
            raise ValueError('Source/protocol snapshot differs')
        if read_records(original/'records.jsonl.gz') != read_records(output/'records.jsonl.gz'):
            raise ValueError('Canonical prompt records differ')
        first_manifest, second_manifest = read(original/'MANIFEST.json'), read(output/'MANIFEST.json')
        if {k: v for k, v in first_manifest.items() if k != 'files'} != {k: v for k, v in second_manifest.items() if k != 'files'}:
            raise ValueError('Candidate state/content identity differs')
        result = verify(output)
    print(json.dumps({'byte_identical_files': byte_matches, 'candidate_files': len(expected),
                      'canonical_records_and_memberships_equal': True,
                      'environment_metadata_equal': initial['environment'] == rebuilt['environment'], 'candidate': result,
                      'human_or_neural_results': 'NONE'}, indent=2))


if __name__ == '__main__':
    main()
