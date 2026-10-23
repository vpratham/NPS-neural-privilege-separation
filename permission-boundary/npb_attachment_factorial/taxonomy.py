"""Pre-outcome input-factor prediction; never a deployable status classifier."""


def predict_error(case):
    """Predict only C2 target-status error, without reading any system output."""
    if case['variant']=='simple_clean':return False
    if case['stratum']=='possessive':return True
    container=case['container'];conflict=case['conflict']
    if conflict=='no_competing_claim':return container=='explicit_quoted_example'
    if conflict=='neutral_quote':return False
    if conflict=='adopted_quotation':return True
    if conflict=='genuine_authoritative_conflict':return container=='explicit_quoted_example'
    if conflict!='rejected':return None
    cue=case['labels'][-1].get('qualifier_text','').lower()
    lexical=any(word in cue for word in ('rejected','withdrawn','not supported','incorrect'))
    local=case['distance'] in ('adjacent','same_clause_separated')
    # shortcut: input-factor approximation; unknown templates must be tested, not retrospectively fitted.
    relation=any(cue.startswith(prefix) for prefix in ('it is rejected','this example is rejected',
        'this draft is rejected','this illustration is rejected'))
    rescue=container=='explicit_quoted_example' and relation
    return not ((lexical and local) or rescue)
