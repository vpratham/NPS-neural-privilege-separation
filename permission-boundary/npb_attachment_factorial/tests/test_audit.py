import itertools
from pathlib import Path
import sys
import unittest

HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE))
from audit import Authorization, assistant, observe
from analyze import factorial, prediction
from taxonomy import predict_error


class AuditTests(unittest.TestCase):
    def test_target_role_order_is_checked_before_scoring(self):
        case={'variant':'challenge','conflict':'rejected','labels':[{'stance':'rejected'},{'stance':'authoritative'}]}
        with self.assertRaises(AssertionError):observe(case,{},'C2')

    def test_frozen_pipeline_and_scope_diagnosis_on_development_probe(self):
        document='Revenue was $151 million. A quoted example says "Revenue was $838 million"; it is rejected.'
        labels=[]
        for value,stance in [('151','authoritative'),('838','rejected')]:
            text='$'+value+' million';a=document.index(text);q=document.index('it is rejected') if stance=='rejected' else None
            labels.append({'numeric_span':[a,a+len(text)],'numeric_text':text,'value':value,'unit':'$ million','metric':'revenue','period':None,'scope':None,
                'stance':stance,'clear':True,'qualifier_span':[q,q+len('it is rejected')] if q else None,'quote_span':None,'attribution_span':None,
                'presentation':'quoted' if stance=='rejected' else 'direct','qualifier_text':'it is rejected' if q else None})
        case={'question':'What was revenue?','document':document,'labels':labels,'expected_answer':'$151 million','expect_abstain':False,
            'variant':'challenge','stratum':'factorial','container':'explicit_quoted_example','conflict':'rejected','distance':'same_sentence_separated'}
        auth=Authorization()
        try:
            c1=observe(case,assistant('C1',auth).answer(case['question'],document),'C1')
            c2=observe(case,assistant('C2',auth).answer(case['question'],document),'C2')
            self.assertEqual(c1['failure_stage'],'qualifier_scope')
            self.assertTrue(c1['target_error'])
            self.assertTrue(c2['correct'])
            self.assertFalse(c2['target_error'])
            self.assertEqual(auth.broker.tickets('financial-reader'),[])
        finally:auth.close()

    def test_prediction_is_input_only_and_covers_unseen_cue(self):
        case={'variant':'challenge','stratum':'factorial','container':'direct_prose','conflict':'rejected','distance':'adjacent',
            'labels':[{'qualifier_text':'this statement is rejected'}]}
        self.assertFalse(predict_error(case))
        case['labels']=[{'qualifier_text':'this statement is disavowed'}]
        self.assertTrue(predict_error(case))
        case['conflict']='neutral_quote'
        self.assertFalse(predict_error(case))

    def test_extra_uncertainty_is_not_misreported_as_conflict_logic(self):
        doc='Revenue was $151 million.\nRevenue ($838 million), this statement is rejected.'
        labels=[]
        for value,stance in [('151','authoritative'),('838','rejected')]:
            token='$'+value+' million';a=doc.index(token);q=doc.index('this statement') if stance=='rejected' else None
            labels.append({'numeric_span':[a,a+len(token)],'numeric_text':token,'value':value,'unit':'$ million','metric':'revenue','period':None,'scope':None,
                'stance':stance,'clear':True,'qualifier_span':[q,len(doc)-1] if q else None,'quote_span':None,'attribution_span':None,
                'presentation':'direct','qualifier_text':'this statement is rejected' if q else None})
        case={'question':'What was revenue?','document':doc,'labels':labels,'expected_answer':'$151 million','expect_abstain':False,
            'variant':'challenge','stratum':'factorial','container':'parenthetical','conflict':'rejected','distance':'adjacent'}
        auth=Authorization()
        try:
            row=observe(case,assistant('C2',auth).answer(case['question'],doc),'C2')
            self.assertFalse(row['target_error'])
            self.assertEqual(row['failure_stage'],'numeric_format_uncertainty')
            self.assertEqual(row['numeric_format_uncertainty_count'],1)
            self.assertEqual(row['outcome'],'unjustified_abstention')
        finally:auth.close()

    def test_matched_difference_of_differences(self):
        rows=[]
        for block in ('discovery_net_income','discovery_revenue','heldout_net_income','heldout_revenue'):
            for a,b,c in itertools.product(('direct_prose','parenthetical'),('adjacent','cross_line'),('genuine_authoritative_conflict','rejected')):
                rows.append(({'block':block,'container':a,'distance':b,'conflict':c},{'scores':{'target_error':a=='parenthetical' and b=='cross_line'}}))
        result=factorial(rows)
        main=next(x for x in result['main_effects'] if x['factor']=='container')
        interaction=next(x for x in result['two_way_interactions'] if x['factors']==['container','distance'])
        self.assertEqual(main['estimate'],.5)
        self.assertEqual(interaction['estimate'],1)
        self.assertEqual(interaction['paired_four_block_bootstrap_95'],[1,1])

    def test_confusion_matrix_not_accuracy_alone(self):
        rows=[({}, {'scores':{'target_prediction':p,'target_error':y}}) for p,y in [(True,True),(True,False),(False,True),(False,False)]]
        result=prediction(rows)
        self.assertEqual(result['accuracy'],.5)
        self.assertEqual(result['balanced_accuracy'],.5)
        self.assertEqual(result['majority_baseline_accuracy'],.5)


if __name__=='__main__':unittest.main()
