"""Bounded supplementary local/archive search; never follows symlinks or extracts files."""
import argparse
import json
import os
from pathlib import Path
from scan_history import HERE, ROOT, MAX_MEMBER, source_catalog, inspect_text, archive_members, digest

EXCLUDED = {'.git', '.venv', 'venv', 'node_modules', '__pycache__', '.aws', '.codex', '.agents'}
ARCHIVES = ('.zip', '.tar', '.tar.gz', '.tgz', '.gz')


def scan():
    _, resolver = source_catalog()
    entries = []
    for directory, dirs, files in os.walk(ROOT, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in EXCLUDED and Path(directory) / d != HERE)
        for name in sorted(files):
            path = Path(directory) / name
            row = {'path': str(path.relative_to(ROOT)), 'bytes': path.lstat().st_size}
            if path.is_symlink() or any(x in name.lower() for x in ('credential', 'secret', '.env', '.netrc')):
                row['skipped'] = 'symlink or credential-like filename'
            elif path.stat().st_size > MAX_MEMBER and not name.endswith(ARCHIVES):
                row['skipped'] = 'oversized nonarchive'
            elif path.stat().st_size > 80_000_000:
                row['skipped'] = 'archive exceeds80MB'
            else:
                data = path.read_bytes(); row['sha256'] = digest(data)
                row['analysis'] = inspect_text(data, resolver)
                if row['path'].startswith('.omx/') and row['analysis'].get('text'):
                    row['analysis']['excerpts'] = []
                    row['live_metadata_not_historical_authentication'] = True
                if name.endswith(ARCHIVES):
                    row['archive'] = archive_members(data, resolver)
            entries.append(row)
    return {'scope': 'Bounded current repository files, including untracked/ignored files and archive members',
            'excluded_directories': sorted(EXCLUDED | {str(HERE.relative_to(ROOT))}),
            'limits': ['Nonarchive files over2MB not decoded.', 'Archives over80MB not opened.',
                       'No recursive nested archive decoding.', 'Live.omx metadata is not authoritative chronology.',
                       'No files outside repository, network/remote updates or credentials inspected.'],
            'files': entries}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Refusing to overwrite search evidence')
    result = scan()
    with args.output.open('x') as stream:
        json.dump(result, stream, indent=2); stream.write('\n')
    print(json.dumps({'local_files': len(result['files']),
                      'archive_files': sum(bool(r.get('archive')) for r in result['files']),
                      'skipped': sum('skipped' in r for r in result['files'])}))


if __name__ == '__main__':
    main()
