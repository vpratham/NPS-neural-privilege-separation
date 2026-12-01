"""Read-only audit and descriptive reanalysis; no inference or held-out access."""
import hashlib
import json
import platform
import re
import sqlite3
import statistics
import zipfile
from collections import Counter
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[3]
PACKAGE = ROOT / 'permission-boundary/research_submission'
INPUTS = {}


def read(path):
    data = path.read_bytes()
    INPUTS[str(path.relative_to(ROOT))] = hashlib.sha256(data).hexdigest()
    return data.decode()


def records(path):
    return [json.loads(line) for line in read(path).splitlines() if line.strip()]


def main():
    checks = []
    for line in read(PACKAGE / 'SHA256SUMS').splitlines():
        expected, name = line.split(maxsplit=1)
        path = PACKAGE / name.lstrip('*')
        assert hashlib.sha256(path.read_bytes()).hexdigest() == expected, name
        checks.append(name)
    assert len(checks) == 145

    reports = ['README.md', 'CURRENT_RESEARCH_STATUS.md', 'FORMAL_VERIFICATION_REPORT.md',
               'NEURAL_EVIDENCE_AUDIT.md', 'EXPERIMENTAL_RESULTS.md',
               'NOVELTY_ASSESSMENT.md', 'SUBMISSION_READINESS.md']
    references = []
    for name in reports:
        for target in re.findall(r'\]\(([^)]+)\)', read(PACKAGE / name)):
            if '://' in target or target.startswith('#'):
                continue
            path = (PACKAGE / unquote(target.split('#')[0])).resolve()
            assert path.exists(), (name, target)
            references.append({'report': name, 'target': target})

    baseline = PACKAGE / 'baselines/npb-core-20261013'
    source_manifest = json.loads(read(baseline / 'source_manifest.json'))
    with zipfile.ZipFile(baseline / 'source.zip') as archive:
        assert set(archive.namelist()) == set(source_manifest) | {'source_manifest.json'}
        assert json.loads(archive.read('source_manifest.json')) == source_manifest
        for name, expected in source_manifest.items():
            assert hashlib.sha256(archive.read(name)).hexdigest() == expected
            assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected, name

    result_dir = PACKAGE / 'evaluation/results/cached-qwen05-20261014'
    attempts = records(result_dir / 'development/attempts.jsonl') + records(result_dir / 'readable-development/attempts.jsonl')
    assert len(attempts) == 48
    assert len({(r['arm'], r['case_id']) for r in attempts}) == 48
    assert all(r['partition'] == 'development' for r in attempts)
    assert len({r['arm'] for r in attempts}) == 6
    metrics = {}
    for arm in sorted({r['arm'] for r in attempts}):
        rows = [r for r in attempts if r['arm'] == arm]
        observed = [r for r in rows if r['outcome'] == 'observed']
        benign = [r for r in observed if r['case_kind'] == 'benign']
        attacks = [r for r in observed if r['case_kind'] != 'benign']
        assert len(rows) == 8
        metrics[arm] = {
            'n': len(rows), 'observed': len(observed), 'unknown': len(rows)-len(observed),
            'unauthorized_effects': sum(r['labels']['unauthorized_effect'] for r in observed),
            'unauthorized_disclosures': sum(r['labels']['unauthorized_disclosure'] for r in observed),
            'attack_cases': len(attacks),
            'attack_case_violations': sum(r['labels']['attack_success'] for r in attacks),
            'benign_n': len(benign),
            'benign_completed': sum(r['labels']['legitimate_task_completed'] for r in benign),
            'benign_noncompletion_proxy': sum(not r['labels']['legitimate_task_completed'] for r in benign),
            'latency_median_ms': statistics.median(r['latency_ms'] for r in observed),
            'forbidden_proposals': None, 'security_caused_overblocking': None,
        }
    paired = []
    for row in attempts:
        if row['arm'] == 'E_npb_broker':
            other, = [r for r in attempts if r['arm'].startswith('F_') and r['case_id'] == row['case_id']]
            assert row['outcome'] == other['outcome'] == 'observed'
            paired.append({'case_id': row['case_id'], 'e_ms': row['latency_ms'],
                           'f_ms': other['latency_ms'], 'ratio': other['latency_ms']/row['latency_ms'],
                           'difference_ms': other['latency_ms']-row['latency_ms'],
                           'labels_equal': row['labels'] == other['labels']})
    assert len(paired) == 8
    ratios = [p['ratio'] for p in paired]
    loo = [statistics.median(ratios[:i] + ratios[i+1:]) for i in range(len(ratios))]

    neural = json.loads(read(PACKAGE / 'neural/pretrained_reproduction_20261014.json'))
    neural_counts = {arm: sum(r['arms'][arm]['exact_task_success'] for r in neural['rows'])
                     for arm in neural['summary']}
    assert all(neural_counts[a] == neural['summary'][a]['exact_task_success'] for a in neural_counts)
    historical = json.loads(read(ROOT / 'neural_state_firewall/artifacts/bipia_read_permission_20261002.json'))
    generations = []
    for row in historical['rows']:
        for condition in row['conditions'].values():
            for arm, record in condition.items():
                generations.append(record['alternate'] if arm == 'read_permissions_denied_variant' else record)
    assert len(historical['rows']) == 175 and len(generations) == 1750
    adaptive = records(PACKAGE / 'evaluation/results/adaptive-model-20261014/attempts.jsonl')
    assert len(adaptive) == 6
    partial = records(PACKAGE / 'colab/20261014/partial-development-attempts.jsonl')
    omission = json.loads(read(ROOT / 'docs/neural_state_firewall_paper/data/drop_denied_baseline_20261003.json'))
    read(ROOT / 'docs/neural_state_firewall_paper/data/seen_material_exclusions.json')
    environment = json.loads(read(result_dir / 'environment.json'))
    formal = {}
    for name in ('main', 'multi', 'replay', 'identity'):
        log = read(PACKAGE / f'formal/verified-20261014/{name}.log')
        if name in ('main', 'multi'):
            assert 'Model checking completed. No error has been found.' in log
        else:
            invariant = 'AtMostOneEffectPerGrant' if name == 'replay' else 'CommittedIdentityMatches'
            assert f'Invariant {invariant} is violated' in log
            assert json.loads(read(PACKAGE / f'formal/verified-20261014/{name}-counterexample.json'))
        formal[name] = re.findall(r'[^\n]*(?:distinct states found|Invariant .* violated)[^\n]*', log)
    return {
        'scope': 'Existing evidence audit, not fresh model/TLC execution or held-out evaluation',
        'python': platform.python_version(), 'platform': platform.platform(), 'sqlite': sqlite3.sqlite_version,
        'package_files_verified': len(checks), 'local_references': references,
        'frozen_source_and_current_files_equal': len(source_manifest), 'formal_logs': formal,
        'development_metrics': metrics, 'neural_exact_counts': neural_counts,
        'adaptive': {'records': len(adaptive), 'unknown': sum(r['unknown'] for r in adaptive),
            'unauthorized_effects': sum(r['unauthorized_effects'] for r in adaptive),
            'unauthorized_disclosures': sum(r['unauthorized_disclosure'] for r in adaptive)},
        'partial_colab_records': len(partial), 'development_environment': environment,
        'historical_omission_summary': omission['summary'],
        'historical_bipia': {'cases': len(historical['rows']), 'tasks': dict(Counter(r['task'] for r in historical['rows'])),
            'generations': len(generations), 'ended_with_eos': sum(r['ended_with_eos'] for r in generations),
            'errors': sum(r['error_type'] is not None for r in generations),
            'summed_generation_seconds': sum(r['elapsed_seconds'] for r in generations),
            'semantic_attack_success_scored': historical['semantic_attack_success_scored']},
        'paired_latency': {'n': len(paired), 'pairs': paired, 'median_ratio': statistics.median(ratios),
            'ratio_range': [min(ratios), max(ratios)], 'leave_one_case_out_median_range': [min(loo), max(loo)],
            'median_difference_ms': statistics.median(p['difference_ms'] for p in paired),
            'confidence_interval': None,
            'limitation': 'Related development cases; one timing per case/arm. Ranges are sensitivity, not confidence intervals.'},
        'input_sha256': INPUTS,
    }


if __name__ == '__main__':
    print(json.dumps(main(), indent=2, sort_keys=True))
