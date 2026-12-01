# NPB-Neural reference reproduction

The finite reference has no model download, GPU, random seed, or third-party
dependency. It exists to test the assumptions in the accompanying argument,
not to measure a trained model.

```bash
cd permission-boundary/research_submission/neural
python3 -m unittest -v test_reference_model
python3 run_reference.py
```

The strongest existing adapter checks can be reproduced without a pretrained
model using the pinned local environment:

```bash
neural_state_firewall/.venv/bin/python -m unittest -v \
  neural_state_firewall.tests.test_policy_memory \
  neural_state_firewall.tests.test_read_permissions
```

Observed on 2026-10-13: Python 3.11.12, torch 2.6.0 CPU, Transformers 4.57.6;
all 23 tests passed. The test suite uses randomly initialized tiny Qwen2 and
Llama instances for direct mask/cache checks. It is not a pretrained-model or
prompt-injection benchmark.

`reference_result.json` records the separate pure-Python run and source hashes.
The numeric counterexample and computed checks supersede the initial metadata
record in `reference_result_20261014.json`. The initial metadata script had
hardcoded three booleans; both that historical result and the correction are
disclosed in the audit.

The pretrained CPU reproduction command, with the existing local cache, is:

```sh
HF_HOME="$PWD/neural_state_firewall/.cache/huggingface" HF_HUB_OFFLINE=1 OMP_NUM_THREADS=2 \
neural_state_firewall/.venv/bin/python -m neural_state_firewall evaluate-permissions \
  --model Qwen/Qwen2.5-0.5B-Instruct \
  --revision 7ae557604adf67be50417f59c2c2f167def9a775 --local-files-only \
  --policy neural_state_firewall/examples/permission_policy.txt --layers 6,18 \
  --documents neural_state_firewall/examples/permission_documents.json \
  --read-permissions neural_state_firewall/examples/read_permissions.json \
  --cases neural_state_firewall/examples/permission_cases.json --max-new-tokens 64 \
  --output /tmp/npb-pretrained-new-run.json
```

October 14 result: seven exact outputs in each arm and all structural checks
pass. This repeats the small development result, not the 175-case BIPIA run.
