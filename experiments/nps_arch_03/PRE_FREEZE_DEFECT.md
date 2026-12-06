# Preserved pre-freeze defect

The first generator draft could assign a distractor the same source and field as the intended answer while labeling the row as uniquely answerable. An independent reference check found this before full training or holdout evaluation. The generator was corrected so distractor sources differ from the requested source, and a regression test was added. The two-update smoke checkpoint, ledger entries, and original draft dataset remain as evidence. A one-update smoke check then ran on the corrected dataset before the protocol was frozen.
