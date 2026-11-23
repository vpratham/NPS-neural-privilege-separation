"""Durable conservative invocation accounting; failed starts consume budget."""
from contextlib import contextmanager
from datetime import datetime,timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path

CAP=2000


class Ledger:
    def __init__(self,path):
        self.path=Path(path);self.file=None

    def __enter__(self):
        self.file=self.path.open('a+')
        try:
            fcntl.flock(self.file,fcntl.LOCK_EX|fcntl.LOCK_NB)
            self.file.seek(0);self.rows=[json.loads(line) for line in self.file]
            previous='0'*64
            for row in self.rows:
                payload={k:v for k,v in row.items() if k!='sha256'}
                if row['previous_sha256']!=previous or hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()!=row['sha256']:
                    raise ValueError('Ledger hash chain mismatch')
                previous=row['sha256']
            self.previous=previous
        except BaseException:self.file.close();raise
        return self

    def __exit__(self,*args):self.file.close()

    @property
    def used(self):return sum(r['event']=='RESERVE' for r in self.rows)

    def append(self,event,**fields):
        row={'event':event,'utc':datetime.now(timezone.utc).isoformat(),'previous_sha256':self.previous,**fields}
        row['sha256']=hashlib.sha256(json.dumps(row,sort_keys=True).encode()).hexdigest()
        self.file.write(json.dumps(row,sort_keys=True)+'\n');self.file.flush();os.fsync(self.file.fileno())
        self.previous=row['sha256'];self.rows.append(row)

    @contextmanager
    def forward(self,phase,record,sequences,tokens):
        if self.used>=CAP:raise RuntimeError('E1 forward cap exhausted')
        if sequences!=1 or tokens<1:raise ValueError('E1 batch1 and positive token count required')
        number=self.used+1
        self.append('RESERVE',number=number,phase=phase,record_id=record,sequences=sequences,input_tokens=tokens)
        try:yield number
        except BaseException as error:
            self.append('FAILED',number=number,error_type=type(error).__name__);raise
        else:self.append('COMPLETE',number=number)
