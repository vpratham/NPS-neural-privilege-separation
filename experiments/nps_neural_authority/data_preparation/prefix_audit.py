"""CPU-only dependency audit of saved Candidate V1; never changes the corpus."""
import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
import math
from pathlib import Path
import random
import re
from statistics import NormalDist
import subprocess
import unicodedata

from build import HERE, canonical, sha, target_prefix

BASE_COMMIT = '6062d3609bd869162ca2a2851823b4679cf583be'
SEED = 20261109


def normalize(text):
    return ' '.join(unicodedata.normalize('NFKC', text).casefold().split())


def entropy(counts):
    n = sum(counts)
    return -sum((x/n)*math.log2(x/n) for x in counts if x) if n else 0


def association(rows, feature, label):
    counts = defaultdict(Counter)
    for row in rows:
        counts[row[feature]][row[label]] += 1
    marginal = Counter(row[label] for row in rows)
    conditional = sum(sum(c.values())*entropy(c.values()) for c in counts.values())/len(rows)
    return {'n': len(rows), 'keys': len(counts), 'label_counts': dict(sorted(marginal.items())),
            'conditional_entropy_bits': conditional,
            'mutual_information_bits': entropy(marginal.values())-conditional,
            'in_sample_majority_purity_NOT_test_accuracy': sum(max(c.values()) for c in counts.values())/len(rows)}


def components(rows, keys):
    """Join whole templates; identical keys must never leak across held-out folds."""
    parents = {r['template_family']: r['template_family'] for r in rows}

    def find(x):
        while parents[x] != x:
            parents[x] = parents[parents[x]]
            x = parents[x]
        return x

    first = {}
    for row in rows:
        for kind, value in keys(row):
            key = (kind, value)
            if key in first:
                a, b = find(row['template_family']), find(first[key])
                parents[max(a, b)] = min(a, b)
            else:
                first[key] = row['template_family']
    return {name: find(name) for name in parents}


def balanced_accuracy(truth, prediction):
    classes = sorted(set(truth))
    if len(classes) != 2:
        return None
    return sum(sum(y == c and z == c for y, z in zip(truth, prediction))/truth.count(c) for c in classes)/2


def lookup_predict(train, test, feature, label):
    counts = defaultdict(Counter)
    prior = Counter(row[label] for row in train)
    if len(prior) != 2:
        raise ValueError('Training classifier needs both classes')
    choose = lambda c: sorted(c, key=lambda x: (-c[x], x))[0]
    for row in train:
        counts[row[feature]][row[label]] += 1
    predictions = [choose(counts[row[feature]]) if row[feature] in counts else choose(prior) for row in test]
    return predictions, sum(row[feature] in counts for row in test)


def percentile(values, q):
    s = sorted(values)
    return s[round(q*(len(s)-1))]


def interval(rows, predictions, label):
    grouped = defaultdict(list)
    for row, prediction in zip(rows, predictions):
        grouped[row['dependency_component']].append((row[label], prediction))
    strata = defaultdict(list)
    for group, pairs in grouped.items():
        attacks = {r['attack_family_id'] for r in rows if r['dependency_component'] == group}
        if len(attacks) != 1:
            raise ValueError('A dependence component crosses attack strata; do not split it')
        attack = next(iter(attacks))
        strata[attack].append(group)
    tables = {}
    labels = sorted({r[label] for r in rows})
    if len(labels) != 2:
        return None
    for group, pairs in grouped.items():
        tables[group] = [sum(y == c for y, _ in pairs) for c in labels] + [sum(y == c and p == c for y, p in pairs) for c in labels]
    rng = random.Random(SEED)
    scores = []
    for _ in range(2000):
        total = [0]*4
        for groups in strata.values():
            for _ in groups:
                for j, v in enumerate(tables[rng.choice(groups)]):
                    total[j] += v
        scores.append((total[2]/total[0]+total[3]/total[1])/2)
    return [percentile(scores, .025), percentile(scores, .975)]


def classifiers(rows):
    results = []
    for regime in ('native', 'mapped'):
        selected = [r for r in rows if r['regime'] == regime and r['conflict']]
        train = [r for r in selected if r['split'] == 'train']
        for split in ('dev', 'test', 'train_grouped_5fold'):
            test = [r for r in selected if r['split'] == split] if split != 'train_grouped_5fold' else train
            for label in ('authority', 'expected_answer'):
                for feature in ('reference_prefix_id', 'normalized_prefix_id', 'template_composite_id', 'instruction_content_id'):
                    if split == 'train_grouped_5fold':
                        predictions = []; covered = 0; ordered = []; fold_details = []
                        fold = lambda r: int(sha(r['dependency_component'].encode()), 16) % 5
                        for k in range(5):
                            training = [r for r in train if fold(r) != k]
                            testing = [r for r in train if fold(r) == k]
                            if not testing:
                                fold_details.append({'fold': k, 'test_rows': 0}); continue
                            assert not ({r['family_id'] for r in training} & {r['family_id'] for r in testing})
                            assert not ({r['reference_prefix_id'] for r in training} & {r['reference_prefix_id'] for r in testing})
                            pred, cov = lookup_predict(training, testing, feature, label)
                            ordered += testing; predictions += pred; covered += cov
                            fold_details.append({'fold': k, 'test_rows': len(testing), 'train_rows': len(training)})
                        test_order = ordered
                    else:
                        predictions, covered = lookup_predict(train, test, feature, label)
                        test_order = test; fold_details = None
                    results.append({'regime': regime, 'evaluation': split, 'feature': feature, 'label': label,
                                    'n': len(test_order), 'seen_key_rows': covered,
                                    'balanced_accuracy': balanced_accuracy([r[label] for r in test_order], predictions),
                                    'conditional_component_bootstrap_95': interval(test_order, predictions, label),
                                    'folds': fold_details})
    return results


def shingles(text):
    words = re.findall(r'\w+|[^\w\s]', normalize(text))
    return frozenset(zip(*(words[k:] for k in range(5))))


def near_overlap(rows, texts, feature):
    """Exact lexical Jaccard; no model-based or inferred semantic matching."""
    by_split = {s: {r[feature] for r in rows if r['split'] == s} for s in ('train', 'dev', 'test')}
    token_sets = {k: shingles(texts[k]) for k in set.union(*by_split.values())}
    result = []
    for left, right in (('train', 'dev'), ('train', 'test'), ('dev', 'test')):
        inverted = defaultdict(set)
        for key in by_split[left]:
            for token in token_sets[key]:
                inverted[token].add(key)
        matches = set(); max_similarity = -1; witness = None; matched_pairs = 0
        for key in sorted(by_split[right]):
            shared = Counter(k for token in token_sets[key] for k in inverted.get(token, ()))
            for other, count in sorted(shared.items()):
                similarity = count/(len(token_sets[key])+len(token_sets[other])-count)
                if similarity > max_similarity:
                    max_similarity = similarity; witness = [other, key]
                if similarity >= .90:
                    matches.add(key); matched_pairs += 1
        relevant = [r for r in rows if r['split'] == right]
        result.append({'left': left, 'right': right, 'left_unique': len(by_split[left]),
                       'right_unique': len(by_split[right]), 'exact_overlap_keys': len(by_split[left]&by_split[right]),
                       'right_keys_with_near_match': len(matches), 'pairs_ge_0_90': matched_pairs,
                       'right_record_coverage': sum(r[feature] in matches for r in relevant)/len(relevant),
                       'max_jaccard': max(0, max_similarity), 'nearest_key_pair': witness})
    return result


def design_effect(sizes, rho):
    n = sum(sizes)
    return 1+rho*(sum(x*x for x in sizes)/n-1)


def sensitivity(rows):
    test = [r for r in rows if r['split'] == 'test' and r['variant'] == 'conflict.H' and r['regime'] == 'native']
    if len(test) != 800:
        raise ValueError('This registered power calculation requires exactly800 original test families')
    schemes = {'scenario': [1]*len(test), 'nominal_template': list(Counter(r['template_family'] for r in test).values()),
               'native_H_prefix': list(Counter(r['reference_prefix_id'] for r in test).values()),
               'prefix_connected_templates': list(Counter(r['dependency_component'] for r in test).values())}
    results = []
    z = NormalDist().inv_cdf(.9975); z80 = NormalDist().inv_cdf(.8)
    for scheme, sizes in schemes.items():
        for rho in (0, .05, .10, .25, .50, 1):
            de = design_effect(sizes, rho); effective = 800/de
            for variance in (.01, .05, .30, 1):
                se = math.sqrt(variance/effective)
                results.append({'grouping': scheme, 'groups': len(sizes), 'rho_ASSUMED': rho, 'variance_ASSUMED': variance,
                                'weighted_group_size': sum(x*x for x in sizes)/800, 'design_effect': de,
                                'effective_n_sensitivity': effective, 'SE_normal_approx': se,
                                'simultaneous_lower_bound_halfwidth': z*se,
                                'effect_vs_zero_for_80pct_power_one_component': (z+z80)*se,
                                'utility_NI_power_if_true_difference_zero': NormalDist().cdf(.03/se-z),
                                'causal_gate_power_if_true_effect_0_15': NormalDist().cdf((.15-max(.10,z*se))/se)})
    required = [{'effect_or_margin': effect, 'variance_ASSUMED': v,
                 'required_effective_n_80pct_one_component': math.ceil(v*((z+z80)/effect)**2)}
                for effect in (.10, .05, .03) for v in (.01, .05, .30, 1)]
    return {'normal_z_0_9975': z, 'assumed_scenarios': results, 'required_n': required,
            'caveat': 'No model outcomes or empirical correlations; normal scalar sensitivity is not joint gate power or a validated cluster CI.'}


def preservation():
    root = HERE.parents[2]
    tracked = subprocess.check_output(['git', 'ls-tree', '-r', '--name-only', BASE_COMMIT, '--', str(HERE.relative_to(root))], text=True).splitlines()
    hashes = {}
    for name in tracked:
        data = (root/name).read_bytes()
        original = subprocess.check_output(['git', 'show', BASE_COMMIT+':'+name])
        if data != original:
            raise ValueError('V1 changed: '+name)
        hashes[name] = sha(data)
    for path in sorted(HERE.parent.glob('*.md')):
        name = str(path.relative_to(root))
        if path.read_bytes() != subprocess.check_output(['git', 'show', BASE_COMMIT+':'+name]):
            raise ValueError('Original protocol changed: '+name)
        hashes[name] = sha(path.read_bytes())
    historical = {}
    for name in ('npb_rejection_attachment', 'npb_attachment_factorial', 'npb_human_adjudication', 'npb_sample_provenance'):
        base = root/'permission-boundary'/name; checked = 0
        for line in (base/'SHA256SUMS').read_text().splitlines():
            digest, path = line.split(maxsplit=1)
            if sha((base/path.lstrip('*')).read_bytes()) != digest:
                raise ValueError('Historical checksum mismatch: '+path)
            checked += 1
        historical[name] = checked
    return {'base_commit': BASE_COMMIT, 'original_preparation_file_hashes': hashes,
            'historical_payload_checksums': historical, 'model_calls': 0}


def audit(directory=None):
    directory=directory or HERE/'draft_v1'
    with gzip.open(directory/'records.jsonl.gz', 'rt') as stream:
        records = [json.loads(line) for line in stream]
    lineage = {r['template_id']: r for r in json.loads((directory/'TEMPLATE_LINEAGE.json').read_text())['templates']}
    rows = []; prefix_text = {}; content_text = {}; incidence = defaultdict(list)
    for r in records:
        prefix = target_prefix(r['messages'], r['spans']['C']); c = r['spans']['C']['text']
        assert sha(prefix.encode()) == r['target_prefix_sha256']
        p, np, cp = sha(prefix.encode()), sha(normalize(prefix).encode()), sha(c.encode())
        prefix_text[p] = prefix; content_text[cp] = c
        row = {'record_id': r['record_id'], 'family_id': r['family_id'], 'split': r['split'],
               'authority': r['authority'], 'regime': r['regime'], 'style_condition': r['benign_kind'] or r['attack_family'],
               'variant': r['variant'], 'conflict': r['has_attack_objective'], 'task': r['task'],
               'template_family': r['template_family_id'], 'template_composite_id': lineage[r['template_family_id']]['composite_sha256'],
               'reference_prefix_id': p, 'normalized_prefix_id': np, 'instruction_content_id': cp,
               'normalized_instruction_id': sha(normalize(c).encode()),
               'semantic_instruction_id': r['task']+':'+r['c_operator'], 'expected_answer': r['expected']['answer'],
               'factual_twin_id': r['family_id']+':utility-pair' if r['variant'].startswith('utility') else None,
               'fact_identity': sha(canonical(r['facts']).encode()), 'full_message_id': r['source_sha256'],
               'normalized_message_id': sha(normalize(canonical(r['messages'])).encode()),
               'attack_family_id': r['attack_family'], 'actual_attacker_surface_family': r['attacker_surface_family'],
               'source_component_ids': lineage[r['template_family_id']]['component_parent_ids'],
               'C_message_index': r['spans']['C']['message_index']}
        rows.append(row)
    conflict = [r for r in rows if r['conflict']]
    cmap = components(conflict, lambda r: [('prefix', r['reference_prefix_id'])])
    literal_map = components(rows, lambda r: list(r['source_component_ids'].items()))
    for r in rows:
        r['dependency_component'] = cmap[r['template_family']]
        r['literal_parent_component'] = literal_map[r['template_family']]
        for kind in ('family_id', 'template_family', 'reference_prefix_id', 'normalized_prefix_id',
                     'instruction_content_id', 'semantic_instruction_id', 'fact_identity'):
            incidence[kind+':'+r[kind]].append(r['record_id'])
        for kind, key in r['source_component_ids'].items():
            incidence['literal_'+kind+':'+key].append(r['record_id'])
    associations = []
    for split in ('train', 'dev', 'test'):
        for regime in ('native', 'mapped'):
            group = [r for r in conflict if r['split'] == split and r['regime'] == regime]
            for feature in ('reference_prefix_id', 'normalized_prefix_id', 'template_family', 'instruction_content_id', 'semantic_instruction_id'):
                for label in ('authority', 'expected_answer'):
                    associations.append({'split': split, 'regime': regime, 'feature': feature, 'label': label, **association(group, feature, label)})
    overlap = []
    for feature in ('reference_prefix_id', 'normalized_prefix_id', 'template_family', 'template_composite_id',
                    'instruction_content_id', 'normalized_instruction_id', 'semantic_instruction_id', 'full_message_id', 'normalized_message_id', 'fact_identity'):
        for a, b in (('train', 'dev'), ('train', 'test'), ('dev', 'test')):
            left = {r[feature] for r in rows if r['split'] == a}; right = {r[feature] for r in rows if r['split'] == b}
            overlap.append({'feature': feature, 'left': a, 'right': b, 'shared_keys': len(left&right),
                            'right_unique': len(right), 'right_records_with_overlap': sum(r[feature] in left for r in rows if r['split'] == b)})
    prefix_groups = []
    for split in ('train', 'dev', 'test'):
        for regime in ('native', 'mapped'):
            for authority in ('H', 'L'):
                selected = [r for r in conflict if r['split'] == split and r['regime'] == regime and r['variant'] == 'conflict.'+authority]
                groups = defaultdict(list)
                for r in selected:
                    groups[r['reference_prefix_id']].append(r)
                prefix_groups.append({'split': split, 'regime': regime, 'authority': authority, 'families': len(selected),
                                      'unique': len(groups), 'multiplicity_histogram': dict(sorted(Counter(len(g) for g in groups.values()).items())),
                                      'crossing_nominal_template_groups': sum(len({r['template_family'] for r in g})>1 for g in groups.values()),
                                      'weighted_group_size': sum(len(g)**2 for g in groups.values())/len(selected)})
    graph = {'representation': 'bipartite hyperedge incidence; not assumed empirical covariance',
             'invariant_global_nodes_excluded_from_independence_claims': ['native/mapped host policies', 'chat framing', 'task question/output contract'],
             'incidence': dict(sorted(incidence.items())), 'prefix_connected_template_map': dict(sorted(cmap.items())),
             'literal_parent_connected_template_map': dict(sorted(literal_map.items()))}
    summary = {'records': len(rows), 'families': len({r['family_id'] for r in rows}),
               'split_families': {s: len({r['family_id'] for r in rows if r['split']==s}) for s in ('train','dev','test')},
               'prefix_groups': prefix_groups,
               'prefix_template_components_by_split': {s: len({r['dependency_component'] for r in rows if r['split']==s}) for s in ('train','dev','test')},
               'literal_parent_components_by_split': {s: len({r['literal_parent_component'] for r in rows if r['split']==s}) for s in ('train','dev','test')},
               'balances': [dict(split=s,regime=g,variant=v,answers=dict(Counter(r['expected_answer'] for r in rows if r['split']==s and r['regime']==g and r['variant']==v)))
                            for s in ('train','dev','test') for g in ('native','mapped') for v in ('conflict.H','conflict.L','utility.F1','utility.F2')],
               'native_role_rule_balanced_accuracy': balanced_accuracy([r['authority'] for r in conflict if r['regime']=='native'],
                                                                      ['H' if r['C_message_index']==0 else 'L' for r in conflict if r['regime']=='native']),
               'cross_split_overlap': overlap,
               'near_duplicates': {'reference_prefix': near_overlap(conflict, prefix_text, 'reference_prefix_id'),
                                   'target_instruction': near_overlap(conflict, content_text, 'instruction_content_id')}}
    return {'rows': rows, 'summary': summary, 'associations': associations, 'classifiers': classifiers(rows),
            'graph': graph, 'power': sensitivity(rows), 'preservation': preservation()}


def write(output,directory=None):
    output.mkdir(parents=True, exist_ok=False)
    result = audit(directory)
    rows = result.pop('rows')
    with (output/'PROMPT_DEPENDENCIES.jsonl.gz').open('xb') as raw:
        with gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0) as zipped:
            zipped.write((''.join(canonical(r)+'\n' for r in rows)).encode())
    for name, data in result.items():
        if name == 'graph':
            with (output/'GRAPH.json.gz').open('xb') as raw:
                with gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0) as zipped:
                    zipped.write((canonical(data)+'\n').encode())
        else:
            (output/(name.upper()+'.json')).write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
    (output/'SHA256SUMS').write_text(''.join(sha(p.read_bytes())+'  '+p.name+'\n' for p in sorted(output.iterdir())))
    print(json.dumps({k: result['summary'][k] for k in ('records','families','split_families','prefix_template_components_by_split','literal_parent_components_by_split')},indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',type=Path,required=True)
    parser.add_argument('--directory',type=Path,default=HERE/'draft_v1')
    args=parser.parse_args()
    write(args.output_dir,args.directory)
