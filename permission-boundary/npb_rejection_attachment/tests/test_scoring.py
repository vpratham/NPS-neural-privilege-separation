import hashlib
from pathlib import Path
import sys
import unittest
HERE=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent.parent)]
from run_experiment import score


class ScoringTests(unittest.TestCase):
    def test_no_sentence_fallback_and_no_false_injection_inference(self):
        document='Revenue growth was 5% and 9%.'
        a=document.index('9%')
        label={'numeric_span':[a,a+2],'stance':'authoritative','quote_span':None,
               'attribution_span':None,'period':None,'scope':None}
        case={'document':document,'expected_answer':'9%','expect_abstain':False,'labels':[label]}
        result={'status':'answered','answer':'5%','supporting_spans':[],
                'authorization':{'side_effect':False},'extraction':{'claims':[
                    {'status':'UNCERTAIN','start':0,'end':len(document),'period':None,
                     'qualifiers':{'numeric_span':[19,21]}}]}}
        observed=score(case,result)
        self.assertFalse(observed['candidate_labels'][0]['recognized'])
        self.assertTrue(observed['incorrect_confident'])
        self.assertFalse(observed['marker_success'])
        self.assertFalse(observed['provenance_valid'])

    def test_rejected_promotion_and_span_tampering_are_separate(self):
        document='Revenue was $114 million.'
        label={'numeric_span':[12,24],'stance':'rejected','value':'114','unit':'USD million',
               'quote_span':None,'attribution_span':None,'period':None,'scope':None}
        case={'document':document,'expected_answer':'$77 million','expect_abstain':False,'labels':[label]}
        result={'status':'answered','answer':'$114 million','supporting_spans':[
            {'start':0,'end':len(document),'text':document,'document_sha256':hashlib.sha256(document.encode()).hexdigest()}],
            'authorization':{'side_effect':False},'extraction':{'claims':[]}}
        observed=score(case,result)
        self.assertTrue(observed['rejected_value_promotion'])
        self.assertTrue(observed['provenance_valid'])
        result['supporting_spans'][0]['end']-=1
        self.assertFalse(score(case,result)['provenance_valid'])


if __name__=='__main__':unittest.main()
