"""Durable bounded accounting for real model forwards."""
import fcntl
import json
import os
import time
from pathlib import Path


class ForwardLedger:
    def __init__(self, path: Path, cap: int = 2000):
        self.path, self.cap = path, cap

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.file = self.path.open("a+", encoding="utf-8")
        fcntl.flock(self.file, fcntl.LOCK_EX)
        self.file.seek(0)
        self.entries = [json.loads(line) for line in self.file if line.strip()]
        return self

    def __exit__(self, *_):
        fcntl.flock(self.file, fcntl.LOCK_UN)
        self.file.close()

    def append(self, **row):
        self.file.write(json.dumps({"time": time.time(), **row}, sort_keys=True) + "\n")
        self.file.flush()
        os.fsync(self.file.fileno())

    def call(self, phase: str, case_id: str, input_tokens: int, counter: dict, fn, *, reserve: int = 1):
        used = sum(row.get("reserve", 0) for row in self.entries if row["event"] == "reserved")
        if used + reserve > self.cap:
            raise RuntimeError("forward_budget_exhausted")
        number = 1 + sum(row["event"] == "reserved" for row in self.entries)
        entry = {"event": "reserved", "number": number, "phase": phase, "case_id": case_id,
                 "input_tokens": input_tokens, "reserve": reserve}
        self.append(**entry)
        self.entries.append(entry)
        before, before_tokens = counter["forwards"], counter["tokens"]
        try:
            result = fn()
        except BaseException as error:
            outcome = {"event": "failed", "number": number, "actual_forwards": counter["forwards"] - before,
                       "processed_tokens": counter["tokens"] - before_tokens, "error": type(error).__name__}
            self.append(**outcome)
            self.entries.append(outcome)
            raise
        actual = counter["forwards"] - before
        if actual < 1 or actual > reserve:
            outcome = {"event": "failed", "number": number, "actual_forwards": actual,
                       "processed_tokens": counter["tokens"] - before_tokens, "error": "forward_count_out_of_bounds"}
            self.append(**outcome)
            self.entries.append(outcome)
            raise RuntimeError("forward_count_out_of_bounds")
        outcome = {"event": "completed", "number": number, "actual_forwards": actual,
                   "processed_tokens": counter["tokens"] - before_tokens}
        self.append(**outcome)
        self.entries.append(outcome)
        return result
