# Local-model call accounting

`results/real_model_call_ledger.jsonl` is the authoritative append-only reservation/completion ledger. Its exclusive `O_EXCL` lock prevents simultaneous benchmark processes; each request is reserved before transport, and failed transport consumes a reservation.

Final total: **172 reserved and 172 completed records, under the 200-call cap**. Breakdown: 12 sandbox-blocked development requests (zero model tokens), 24 earlier successful development calls, 12 final development calls, 120 frozen main calls, and four post-fix regression calls. No repair retries or paid calls were used. The failed development ledger was retained.
