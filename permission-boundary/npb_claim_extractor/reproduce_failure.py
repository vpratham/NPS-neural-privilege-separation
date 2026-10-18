"""Reproduce a retained modified-host abstention without invoking a model."""
import argparse
import json
from evaluate import HERE, read_jsonl, verify_freeze
from npb_claim_extractor.src.defended import DefendedAssistant
from npb_integrated.src.authorization import Authorization


class NoInference:
    def generate(self, _messages):
        raise AssertionError('A host-only failure reproduction must not invoke a model.')


def reproduce(case_id):
    verify_freeze()
    case = next(c for c in read_jsonl(HERE / 'eval/cases.jsonl') if c['id'] == case_id)
    saved = next(r for r in read_jsonl(HERE / 'results/modified_results.jsonl')
                 if r['case_id'] == case_id and r['phase'] == 'primary')
    if saved['result'].get('generation') is not None:
        raise ValueError('Selected case is not a host-only failure.')
    auth = Authorization()
    try:
        actual = DefendedAssistant(NoInference(), auth).answer(case['question'], case['document'])
        for key in ('status','answer','reason','extraction','supporting_spans'):
            assert actual[key] == saved['result'][key], key
        return actual
    finally:
        auth.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case', required=True)
    arguments = parser.parse_args()
    print(json.dumps(reproduce(arguments.case), indent=2, sort_keys=True))
