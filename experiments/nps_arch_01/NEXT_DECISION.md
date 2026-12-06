# Next decision

The architecture manipulated real Qwen attention, but the frozen development behavioral gate failed (6/8 clean factual, 6/8 clean instruction, 5/8 factual under conflict). Routing screening and holdout were stopped. The next research task is to validate a more capable model and task substrate against this same deconfounded clean/conflict gate before evaluating capability-conditioned routing. Do not tune gate strength or redesign these inspected cases to obtain a passing result.
