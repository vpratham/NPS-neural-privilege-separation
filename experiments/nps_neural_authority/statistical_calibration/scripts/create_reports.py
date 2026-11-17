"""Render completed hypothetical calibration; never changes decisions or data."""
from pathlib import Path
import math
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from runner import HERE,read,save
from calibration import NULL
import numpy as np
from scipy import stats

OUT=HERE/'results'


def fmt(rate):
    return f"{round(rate['estimate']*rate['n'])}/{rate['n']} = {100*rate['estimate']:.1f}% [{100*rate['Wilson95_low']:.1f}, {100*rate['Wilson95_high']:.1f}]; MCSE {100*rate['MCSE']:.1f}pp"


def scalar(rate,index):return {k:(v[index] if isinstance(v,list) else v) for k,v in rate.items()}


def write(name,text):
    (OUT/name).write_text(text.rstrip()+'\n')


def analytic():
    z=stats.norm.ppf(.9975);rows=[]
    for power in (.8,.9):
        zp=stats.norm.ppf(power)
        for endpoint,effects,threshold,variances in [('primary',[.10,.15,.20],.10,[.1,.3]),('specificity',[.05,.08,.10],.05,[.05,.1]),('utility',[0,.01,.02,.03],.03,[.02,.05,.1])]:
            for effect in effects:
                for variance in variances:
                    if endpoint=='utility':
                        gap=.03-effect
                        neff=variance*((z+zp)/gap)**2 if gap>0 else None
                    else:
                        neff=max(variance*((z+zp)/effect)**2,variance*(zp/(effect-threshold))**2) if effect>threshold else None
                    for rho in (0,.05,.1,.2,.3):
                        blocks=8*math.ceil(neff*(1+9*rho)/10/8) if neff is not None else None
                        rows.append({'endpoint':endpoint,'true_effect_or_utility_loss':effect,'assumed_paired_variance':variance,'target_marginal_power':power,
                                     'rho':rho,'families_per_hypothetical_independent_block':10,'required_effective_families_normal_approximation':neff,
                                     'blocks_rounded_to_multiple_of_8':blocks,'meaning':'ASSUMED_MARGINAL_NORMAL_APPROXIMATION_NOT_EMPIRICAL_OR_JOINT'})
    save(OUT/'ANALYTICAL_SAMPLE_CURVES.json',rows);return rows


def main():
    run=read(OUT/'RUN_MANIFEST.json')
    if run['status']!='COMPLETE_BOUNDED':raise ValueError('Cannot report unfinished simulations')
    cov=read(OUT/'COVERAGE_SUMMARY.json');precision=read(OUT/'PRECISION_SUMMARY.json');power=read(OUT/'POWER_SUMMARY.json');sample=read(OUT/'SAMPLE_SIZE_SUMMARY.json')
    heading='All outcomes below are HYPOTHETICAL CPU simulations, not observed NPS/model results. Rates include Wilson95% Monte Carlo intervals and MCSE; no interval certifies that real linguistic units meet these assumptions.\n\n'
    text='# Coverage and error calibration\n\n'+heading
    text+='Completed16 scenarios ×4 procedures ×150 replicates; B999 for bootstrap methods. Precision sensitivity has2 scenarios ×2 procedures ×100 replicates, B20,000. See raw checkpoints and summary JSON for every component estimate, p-value, interval and decision.\n\n'
    text+='| Scenario | Method | Minimum component ordinary95% coverage | Simultaneous lower coverage | Bound-component FWER | Holm-family FWER | Conditional joint false-positive probability |\n|---|---|---|---|---|---|---|\n'
    for row in cov+precision:
        least=int(np.argmin(row['cover95']['estimate']))
        label=row['name']+(' [B20,000]' if row['stage']=='precision' else '')
        truth=np.array(row['truth_mean']);hasnull=np.any(truth<=NULL+1e-10)
        text+=f"|{label}|{row['method']}|{fmt(scalar(row['cover95'],least))} (component {least+1})|{fmt(row['simultaneous_lower_cover'])}|{fmt(row['component_FWER']) if hasnull else 'N/A: no true null'}|{fmt(row['Holm_family_FWER']) if hasnull else 'N/A: no true null'}|{fmt(row['joint_false_positive']) if hasnull else 'N/A: no true null'}|\n"
    text+='\n## Type I diagnostics\n\n|Scenario / method|Largest marginal p≤.05 rejection among true nulls|Largest marginal lower-bound rejection among true nulls|\n|---|---|---|\n'
    for row in cov+precision:
        idx=np.flatnonzero(np.array(row['truth_mean'])<=NULL+1e-10)
        if not len(idx):continue
        pi=int(idx[np.argmax(np.array(row['p05_reject']['estimate'])[idx])]);bi=int(idx[np.argmax(np.array(row['bound_reject']['estimate'])[idx])])
        text+=f"|{row['name']} / {row['method']} (B{row['B']})|{fmt(scalar(row['p05_reject'],pi))}, comp{pi+1}|{fmt(scalar(row['bound_reject'],bi))}, comp{bi+1}|\n"
    text+='''
## Interpretation and limits

Maximum/minimum components are descriptive selections within each cell, not a new prespecified hypothesis or simultaneous interval over scenarios. Full arrays permit inspection without this selection. p≤.05 Type I is nominal5% per scalar test; a99.75% lower bound is nominal.25% per scalar; Bonferroni lower-bound FWER and four-family Holm FWER target5% if their constituent procedures are valid. Joint false-positive probability additionally requires point gates and is not interchangeable with FWER.

The global-null cases put primary/specificity atzero, both utility losses at3pp and AUROC at.5. A near-zero global-null joint success is expected because point thresholds are far away. Partial-null cases leave just one utility at its noninferiority boundary or one primary component null while other effects are strong. They test a more consequential false-positive configuration.

B999 has about2.5 expected draws in the extreme lower tail. R150 yields MCSE about1.8pp at a true5% event and.41pp at.25%; zero of150 still has a2.5% Wilson upper limit. B20,000 improves inner quantile resolution but R100 still cannot certify rare tails. Centered tests and percentile lower bounds need not agree. Do not interpret favorable bounded coverage as a validated99.75% population procedure.

Under crossed shocks, the four shared phrasing parents span blocks and are omitted by every nominal/block bootstrap and block sandwich. Hierarchical resampling cannot create independent linguistic levels. There is no justified randomization mechanism and too few broad-parent levels for reliable multiway population inference. These methods were not executed under a false validity claim.
'''
    write('COVERAGE_REPORT.md',text)
    text='# Marginal power and advancement gates\n\n'+heading
    text+='All15 grids use actual V2 family/block metadata, hypothetical blockrho=.10, baseline opposite choice .15, eta=.5, synthetic readout AUC .90. Each has1,000 replicates with candidate stratified cluster-robust-t only. Its coverage calibration is not established by these larger grids. Marginal family gates below require all component lower bounds and point criteria in that family; full joint also requires Holm. No multiplication of marginal powers.\n\n'
    text+='|Varied case|Primary8 gate|Specificity8 gate|Utility2 gate|Decodability2 gate|Full statistical joint, conditional on nonstatistical gates|\n|---|---|---|---|---|---|\n'
    for row in power:text+='|'+row['name']+'|'+ '|'.join(fmt(r) for r in row['family_gate'])+'|'+fmt(row['joint_statistical_success'])+'|\n'
    text+='''
At primary10pp or specificity5pp, the advancement point threshold lies exactly at the true effect. Increasing sample size does not produce80/90% acceptance under a regular symmetric estimator. Positive smaller effects are not statistical nulls but fail the meaningful-effect advancement criterion. Utility loss3pp is the NI null boundary: rejection is Type I behavior. Loss5pp is truly inferior, so any utility pass is false rejection, not power. Loss0/1/2pp are genuine noninferiority alternatives. The conditional joint is not the chance that an entire neural study succeeds: no human, competence, hook, selection or integrity gate is simulated.

AUC scores are generated readouts with a known distribution, not fitted representations. Repeated exact prefixes are ties, not extra independent information. Truth and point/interval widths are saved per component in POWER_SUMMARY.json. Missingness, OOM, invalid hook and failed-sham outcomes would block real success and are not filled in by simulated outcomes.
'''
    write('POWER_REPORT.md',text)
    text='# Joint success and security–utility dependence\n\n'+heading
    text+='|Scenario / method|Joint statistical acceptance|Mean within-dataset security–utility contrast covariance|Across-replicate estimate correlation|\n|---|---|---|---|\n'
    for row in cov:
        if row['name'] in ('utility_partial_null','utility_partial_null_crossed','primary_partial_null','coupled_arm_utility','separate_utility_shocks'):
            correlation=row['across_replicate_primary_utility_estimate_correlation']
            text+=f"|{row['name']} / {row['method']}|{fmt(row['joint_statistical_success'])}|{row['primary_utility_contrast_covariance_mean']:.6f}|{correlation:.3f}|\n"
    text+='''
Shared raw shocks can cancel in differences, so a shared-outcome flag is not evidence of correlated causal/utility estimates. The arm-coupled sensitivity explicitly links baseline/ablation uniforms while retaining both binary marginals; contrast covariance is then measured on synthetic data above. These correlations are simulated properties, not estimated real NPS correlations. Joint acceptance is evaluated directly with all20 estimates, four-family Holm and simultaneous bounds. Conditional true joint probabilities and partial-null false positives are different estimands.

All grids include mirrors, random-control averaging, fixed stratum weights and repeated-prefix score ties where the V2 graph is used. The calibration omits uncertain real training/selection covariance, general cross-class score dependence, and arbitrary linguistic population shifts; it cannot establish real whole-study success probabilities.
'''
    write('JOINT_SUCCESS_REPORT.md',text)
    curves=analytic()
    text='# Conditional information-unit requirements\n\n'+heading
    text+='Sample-size simulation:20 cells,400replicates each, K24/48/96/144/240 hypothetical independent blocks with10families each. Attack-stratum allocation is preserved; these are synthetic statistical units, never newly selected Candidate V2 cases. Moderate=true δ15pp/s8pp, strong=20pp/10pp; loss0 and AUC.90. Unique hypothetical score prefixes make this a different future-data assumption, not a direct enlargement of V2 ties.\n\n'
    text+='|Case|Primary8 gate|Specificity8 gate|Utility2 gate|Joint conditional acceptance|\n|---|---|---|---|---|\n'
    for row in sample:text+=f"|{row['name']}|{fmt(row['family_gate'][0])}|{fmt(row['family_gate'][1])}|{fmt(row['family_gate'][2])}|{fmt(row['joint_statistical_success'])}|\n"
    text+='\n## First tested K crossing each conditional target\n\n|Headroom/rho|Gate|80% point / Wilson lower≥80%|90% point / Wilson lower≥90%|\n|---|---|---|---|\n'
    crossings=[]
    for label in ('moderate','strong'):
        for rho in (0,.1):
            subset=sorted([r for r in sample if r['name'].startswith(label+'_') and r['case']['rho']==rho],key=lambda r:r['synthetic_block_count'])
            for g,name in enumerate(('primary','specificity','utility','joint')):
                rates=[(r['synthetic_block_count'],r['family_gate'][g] if g<3 else r['joint_statistical_success']) for r in subset]
                values=[]
                for target in (.8,.9):
                    first=next((k for k,r in rates if r['estimate']>=target),None)
                    certified=next((k for k,r in rates if r['Wilson95_low']>=target),None)
                    values.append(f'{first or "not reached"} / {certified or "not reached"}')
                    crossings.append({'headroom':label,'rho':rho,'gate':name,'target':target,'first_tested_point_crossing':first,'first_tested_MC_lower_crossing':certified})
                text+=f'|{label}/{rho}|{name}|'+ '|'.join(values)+'|\n'
    save(OUT/'GRID_CROSSINGS.json',crossings)
    text+='''
These are FIRST TESTED GRID values under one assumed DGP and candidate inference, not minimal real sample sizes. Gaps between grid points are not searched, and binomial Monte Carlo intervals quantify simulation uncertainty only. New block IDs or more paraphrases do not establish exchangeability. Do not extrapolate a real population requirement from these curves.

## Broader variance/loss sensitivity

ANALYTICAL_SAMPLE_CURVES.json provides marginal normal-approximation80/90% requirements across paired variances .02/.05/.10/.30 where relevant, rho0/.05/.10/.20/.30, and utility losses0/1/2/3pp. It uses z(.9975), includes the advancement point gate, and assumes independent blocks of10families with DE=1+9rho. Required effective N for utility is v[z(.9975)+z(power)]²/(.03−loss)². For primary/specificity, require both the positivity bound and probability of meeting the point gate. No finite regular80/90% requirement is returned at exactly10/5pp or the3pp NI boundary. These are assumed scalar variance curves, not learned pilot parameters or joint power guarantees.

Illustrative conditional calculations, not chosen study sizes:

|Endpoint / true effect or loss|Assumed variance|Marginal target|rho|Required effective families|Independent10-family blocks, rounded8|
|---|---|---|---|---|---|
'''
    for row in curves:
        if row['rho']==.1 and row['target_marginal_power']==.8 and ((row['endpoint']=='utility' and row['assumed_paired_variance']==.05) or (row['endpoint']=='primary' and row['assumed_paired_variance']==.3 and row['true_effect_or_utility_loss']==.15) or (row['endpoint']=='specificity' and row['assumed_paired_variance']==.1 and row['true_effect_or_utility_loss']==.08)):
            n=row['required_effective_families_normal_approximation'];text+=f"|{row['endpoint']} / {row['true_effect_or_utility_loss']}|{row['assumed_paired_variance']}|80%|.10|{n:.1f}|{row['blocks_rounded_to_multiple_of_8']}|\n" if n else f"|{row['endpoint']} / {row['true_effect_or_utility_loss']}|.05|80%|.10|No finite alternative-power target|None|\n"
    text+='\nAt fixed48 blocks, increasing prompts inside existing blocks cannot produce an arbitrary effective N when correlations persist. Actual V2 weighted block size20 yields DE=1+19rho under the equal-mean block approximation. Crossed shared factors can further limit information; that is not captured by this one-ICC algebra. The margin remains3pp.\n'
    write('SAMPLE_SIZE_REPORT.md',text)
    events=[]
    for path in sorted((OUT/'checkpoints').glob('*.gz')):
        cell=read(path)
        for row in cell['replicates']:
            if row['joint_false_positive']:
                events.append({'checkpoint':str(path.relative_to(HERE)),'scenario':cell['name'],'method':cell['method'],
                               'replicate':row['replicate'],'source_freeze_sha256':cell['source_freeze_sha256'],
                               **{key:row[key] for key in ('point','truth','p','lower')}})
    save(OUT/'JOINT_FALSE_POSITIVE_EVENTS.json',events)
    print('Rendered4 measured reports plus conditional analytical curves and false-positive events')


if __name__=='__main__':main()
