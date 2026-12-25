# NPS-IFC-01

CPU FP32 experiment on a bounded, deterministic tensor execution model. It uses 20,608 frozen parameters and no pretrained model, optimizer, or external action. I0 is an unsafe shared-computation control; I1 forbids all cross-compartment transfer; I2 is optimized imperative isolation; I3 executes the same operations with a declared graph precheck.

Run focused checks with `python3 -m unittest tests.test_nps_ifc tests.test_nps_ifc_mutants -v`. The frozen main run is `python3 -m experiments.nps_ifc_01.run`; it intentionally refuses to overwrite an existing main ledger. Reproduction requires a fresh copy of this experiment directory with generated result files removed, while retaining `WORKLOAD_MANIFEST.json` and `FROZEN_PROTOCOL.md`. The checked-in ledger is the authoritative run record.

The main run completed 1,039 logged workloads after a separate 487-workload smoke run. Results and limitations are in `SCIENTIFIC_FINDINGS.md`.
