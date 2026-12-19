"""Two development-only unrestricted generation checks, counted in main ledger."""
from __future__ import annotations

import json

from nps_arch.ledger import ForwardLedger
from .dataset import runtime_view
from .run import OUT, freeze, generate, load, save


def main() -> None:
    output = "GENERATION_SMOKE_2.json" if (OUT / "GENERATION_SMOKE.json").exists() else "GENERATION_SMOKE.json"
    if (OUT / output).exists(): raise FileExistsError("bounded_smoke_attempts_exhausted")
    data = freeze()
    tokenizer, model, asset = load()
    counter = {"forwards": 0, "tokens": 0}
    def count(_module, _args, kwargs):
        counter["forwards"] += 1; counter["tokens"] += int(kwargs["input_ids"].numel())
    hook = model.register_forward_pre_hook(count, with_kwargs=True)
    try:
        view = runtime_view(data["development"][0])
        with ForwardLedger(OUT / "FORWARD_LEDGER.jsonl", cap=2000) as book:
            result = {mode: generate(tokenizer, model, book, counter, view, mode, "smoke2" if output.endswith("_2.json") else "smoke")
                      for mode in ("C2", "C4")}
        save(output, {"results": result, "forward_invocations": counter["forwards"]})
    finally:
        hook.remove()


if __name__ == "__main__": main()
