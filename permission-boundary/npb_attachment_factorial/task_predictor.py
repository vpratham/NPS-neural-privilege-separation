"""Secondary pre-execution task-error hypothesis, not a parser intervention."""
from taxonomy import predict_error


def predict_task_error(case):
    if case['variant']=='simple_clean':return False
    if case['stratum']=='possessive':return True
    if case['conflict']=='no_competing_claim':return case['container'] in ('explicit_quoted_example','parenthetical')
    if case['conflict']!='rejected':return False
    return case['container']=='parenthetical' or predict_error(case)
