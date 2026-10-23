"""Bounded sequential CPU-only execution of frozen C0/C1/C2 and provisional C3."""
import argparse
import datetime
import gc
import json
import resource
import subprocess
import sys
import time
from audit import HERE, Authorization, assistant, cases, observe, verify_freeze


def worker(condition):
    verify_freeze();dataset=cases();auth=Authorization();began=time.perf_counter()
    try:
        with (HERE/'results'/f'{condition}.jsonl').open('x') as stream:
            for repeat in range(2):
                for case in dataset:
                    traces=[];system=assistant(condition,auth,case['labels'],traces)
                    start=time.perf_counter();result=system.answer(case['question'],case['document']);elapsed=time.perf_counter()-start
                    assert not auth.broker.tickets('financial-reader'),'unexpected_local_effect'
                    assert result['generation'] is None
                    row={'case_id':case['id'],'condition':condition,'repeat':repeat,'result':result,
                        'scores':observe(case,result,condition),'pre_conflict_traces':traces,'runtime_seconds':elapsed,'model_calls':0}
                    stream.write(json.dumps(row,sort_keys=True)+'\n')
                    del row,result,system,traces
                gc.collect()
        usage=resource.getrusage(resource.RUSAGE_SELF)
        meta={'condition':condition,'requests':len(dataset)*2,'model_calls':0,'peak_rss_bytes':usage.ru_maxrss*(1 if sys.platform=='darwin' else 1024),
            'elapsed_seconds':time.perf_counter()-began,'user_cpu_seconds':usage.ru_utime,'system_cpu_seconds':usage.ru_stime,
            'completed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'device':'CPU; no GPU framework, provider or weights'}
        with (HERE/'results'/f'{condition}_resources.json').open('x') as stream:json.dump(meta,stream,indent=2);stream.write('\n')
    finally:auth.close()
    verify_freeze()


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--condition',choices=['C0','C1','C2','C3']);args=parser.parse_args()
    if args.condition:worker(args.condition)
    else:
        verify_freeze();(HERE/'results').mkdir(exist_ok=True)
        for condition in ('C0','C1','C2','C3'):
            subprocess.run([sys.executable,str(HERE/'execute.py'),'--condition',condition],check=True)
            print(condition,'completed',flush=True)


if __name__=='__main__':main()
