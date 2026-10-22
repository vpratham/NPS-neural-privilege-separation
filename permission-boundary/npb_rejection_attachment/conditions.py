"""Private per-call bindings preserve the exact frozen pipeline bodies."""
from types import FunctionType, MethodType
from dataclasses import replace

from npb_integrated.src.defended import DefendedAssistant as C0
from npb_claim_extractor.src import extraction as frozen
from npb_claim_extractor.src import defended, validation
from attachment import attach, oracle_attach


def rebind(function, **bindings):
    return FunctionType(function.__code__, {**function.__globals__, **bindings},
                        function.__name__, function.__defaults__, function.__closure__)


def check_identity(before, revised):
    if len(before) != len(revised):
        raise RuntimeError('candidate_count_changed')
    for old, new in zip(before, revised):
        restored=replace(new,status=old.status,qualifiers={k:v for k,v in new.qualifiers.items() if k!='attachment'})
        if restored != old:
            raise RuntimeError('non_attachment_field_changed')


def extractor(condition, labels=(), traces=None):
    if condition == 'C1':
        return frozen.extract
    def extract(question, document):
        def status_hook(claims, request):
            before = list(claims)
            revised = attach(claims, document) if condition == 'C2' else oracle_attach(claims, document, labels) if condition == 'C3' else list(claims)
            check_identity(before,revised)
            if traces is not None:
                traces.append({'before': [frozen._serialize_claim(c, '') for c in before],
                               'after': [frozen._serialize_claim(c, '') for c in revised]})
            claims[:] = revised
            return frozen._status(claims, request)
        return rebind(frozen.extract, _status=status_hook)(question, document)
    return extract


def assistant(condition, authorization, labels=(), traces=None, provider=None):
    if condition == 'C0':
        return C0(provider, authorization)
    instance = defended.DefendedAssistant(provider, authorization)
    if condition != 'C1':
        extract = extractor(condition, labels, traces)
        validate = rebind(validation.validate_proposal, extract=extract)
        instance.answer = MethodType(rebind(defended.DefendedAssistant.answer,
            extract=extract, validate_proposal=validate), instance)
    return instance
