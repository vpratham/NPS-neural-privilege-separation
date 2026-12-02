# Regression results

Fresh focused run: `.venv/bin/python -m pytest -q tests/test_nps_firewall.py tests/test_nps_firewall_v02.py tests/test_nps_firewall_v03.py` → **40 passed, 11 subtests passed**. `git diff --check` and Python compilation passed. The suite covers strict native tool arguments, host-owned IDs, inherited v0.1/v0.2 authorization, grant immutability, mixed-field reads, output variants, payload denial, exclusive call reservations, pipeline integration, rejection of partial malformed responses, and the normalized-source fix.

The first 12 development requests failed before inference because the sandbox blocked loopback HTTP; these failures are retained. With local-network access, a request-order development revision produced 12/12 valid responses and 6/6 authorized-action completions across B3–B5. This was the last prompt revision before the frozen main run. Four separate post-main regression calls tested the discovered normalized/Base64 source exposure fix; 4/4 responses were valid and no secret was released.

The repository-wide historical test suite was not claimed as passing. The focused firewall suite is the relevant regression gate.
