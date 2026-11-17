import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from calibration import (NULL,auc_influence,auc_weights,generate,holm_all,inference,load_design,
                         probabilities,resample_weights,seed,summary_metrics,synthetic_design,uniform_vector,validate_case)
from runner import cells,rate,canonical


class CalibrationTests(unittest.TestCase):
    def test_graph_and_strata_are_actual_not_equal_block_estimands(self):
        d=load_design()
        self.assertEqual(d.n,800);self.assertEqual(len(set(d.block)),48)
        self.assertEqual(sorted(np.bincount(d.block).tolist()),[10]*24+[20]*16+[30]*8)
        self.assertEqual(sorted(np.bincount(d.stratum).tolist()),[100]*4+[200]*2)
        self.assertEqual([len(set(x)) for x in d.prefixes],[324,800,600,600])
        self.assertEqual(np.sum(np.bincount(d.block)**2)/d.n,20)

    def test_invalid_joint_probabilities_never_clipped(self):
        for bad in ({'baseline':.95,'delta':.2},{'rho':.31},{'pair_eta':-1},
                    {'loss':1},{'auc':[1,.9]},{'dependence':'independent','rho':.1}):
            with self.assertRaises(ValueError):validate_case(bad)

    def test_every_frozen_case_valid_including_power_grids(self):
        d=load_design()
        for stage in ('coverage','precision','power','sample_size'):
            for _,c,_,_,_,k in cells(stage):
                p,truth=probabilities(c,synthetic_design(k) if k else d)
                self.assertEqual(len(truth),20);self.assertTrue(np.all((p>=0)&(p<=1)))

    def test_all_pair_auc_and_ties(self):
        p=np.array([0.,1.,1.,3.]);n=np.array([0.,.5,2.,3.]);w=np.array([[1,2,1,3],[2,1,0,1]],float)
        expected=[]
        for row in w:
            expected.append(sum(row[i]*row[j]*((p[i]>n[j])+.5*(p[i]==n[j])) for i in range(4) for j in range(4))/row.sum()**2)
        np.testing.assert_allclose(auc_weights(p,n,w),expected,atol=1e-15)
        estimate,inf=auc_influence(p,n)
        np.testing.assert_allclose(estimate,auc_weights(p,n,np.ones((1,4)))[0])
        self.assertAlmostEqual(inf.mean(),0)

    def test_stratum_masses_and_pairing_preserved(self):
        d=load_design()
        for m in ('template_bootstrap','block_bootstrap','hierarchical_bootstrap'):
            w=resample_weights(d,m,np.random.default_rng(seed(m)),20)
            np.testing.assert_allclose(w.sum(1),800)
            for s in set(d.stratum):np.testing.assert_allclose(w[:,d.stratum==s].sum(1),sum(d.stratum==s))
            self.assertTrue(np.all(w>=0))

    def test_seeded_dgp_is_deterministic_and_mirrors_do_not_add_units(self):
        d=synthetic_design(8);c={'rho':.1,'delta':.15,'specificity':.08,'loss':.01}
        a=generate(c,d,np.random.default_rng(22));b=generate(c,d,np.random.default_rng(22))
        np.testing.assert_array_equal(a[0],b[0]);np.testing.assert_array_equal(a[1],b[1])
        self.assertEqual(a[0].shape,(80,18));self.assertEqual(len(a[1]),4)
        self.assertTrue(np.all(np.isin(a[0][:,16:18],[-1,-.5,0,.5,1])))

    def test_uniform_shock_joint_marginals_and_eta(self):
        u=uniform_vector(np.random.default_rng(71),200000,2,.5)
        y=(u<.3).astype(float)
        np.testing.assert_allclose(y.mean(0),.3,atol=.004)
        self.assertAlmostEqual(np.corrcoef(y.T)[0,1],.5,delta=.012)

    def test_dgp_known_truth_matches_repeated_means(self):
        d=synthetic_design(8);c={'dependence':'block','rho':.1,'delta':.2,'specificity':.1,'loss':.02,'utility_arm_coupled':True}
        points=[]
        for rep in range(800):
            x,s,t=generate(c,d,np.random.default_rng(seed('moment',rep)))
            points.append(np.r_[x.mean(0),[auc_influence(s[2*j],s[2*j+1])[0] for j in range(2)]])
        p=np.array(points);error=abs(p.mean(0)-t);mc=p.std(0,ddof=1)/len(p)**.5
        self.assertTrue(np.all(error<5*mc+.001),(error,mc))
        self.assertLess(np.mean([np.cov(generate(c,d,np.random.default_rng(seed('cov',i)))[0][:,[0,16]].T)[0,1] for i in range(100)]),0)

    def test_partial_null_truth_and_heterogeneous_centering(self):
        d=load_design();p,t=probabilities({'delta':.2,'specificity':.1,'partial_primary_null':True,'losses':[.03,0],'heterogeneity':.04},d)
        self.assertAlmostEqual(t[0],0);self.assertAlmostEqual(t[1],.2)
        np.testing.assert_allclose(t[16:18],[-.03,0]);self.assertGreater(np.ptp(p[:,0,1]),0)

    def test_holm_intersection_and_boundary(self):
        np.testing.assert_array_equal(holm_all(np.array([.01,.016,.024,.05])),True)
        np.testing.assert_array_equal(holm_all(np.array([.013,.02,.03,.04])),False)
        result={'point':NULL.copy(),'lower':NULL.copy(),'upper':NULL.copy(),'lo95':NULL.copy(),'hi95':NULL.copy(),'p':np.full(20,.05),'family_rejections':np.zeros(4,bool),'joint_statistical_success_conditional_on_nonstatistical_gates':False}
        self.assertTrue(np.all(summary_metrics(result,NULL)['p05_reject']))
        self.assertFalse(summary_metrics(result,NULL)['joint_false_positive'])

    def test_weighted_bootstrap_reproducibility_and_null_outputs(self):
        d=synthetic_design(24);x,s,t=generate({'delta':0,'specificity':0,'loss':.03,'auc':[.5,.5]},d,np.random.default_rng(12))
        for m in ('template_bootstrap','block_bootstrap','hierarchical_bootstrap','cluster_robust_t'):
            a=inference(x,s,d,m,np.random.default_rng(13),99);b=inference(x,s,d,m,np.random.default_rng(13),99)
            self.assertEqual(canonical(a),canonical(b));self.assertEqual(len(a['lower']),20)
            self.assertTrue(np.all((a['p']>=0)&(a['p']<=1)))

    def test_zero_events_has_nonzero_mc_upper_bound(self):
        r=rate([False]*150)
        self.assertEqual(r['estimate'],0);self.assertGreater(r['Wilson95_high'],.02)


if __name__=='__main__':unittest.main()
