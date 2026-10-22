"""Small standard-library paired analyses; inference assumptions are explicit."""
from collections import defaultdict
import math
import random


def exact_mcnemar(wins, losses):
    n = wins + losses
    return min(1., 2 * sum(math.comb(n, k) for k in range(min(wins, losses)+1)) / 2**n) if n else 1.


def wilson(successes, n):
    if not n:
        return None
    z = 1.959963984540054
    p = successes/n
    denominator = 1+z*z/n
    center = (p+z*z/(2*n))/denominator
    radius = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/denominator
    return [max(0., center-radius), min(1., center+radius)]


def clustered_difference(observations):
    groups = defaultdict(list)
    for family, difference in observations:
        groups[family].append(difference)
    values = list(groups.values())
    rng = random.Random(20261022)
    samples = []
    for _ in range(10000):
        draw = [d for _ in values for d in values[rng.randrange(len(values))]]
        samples.append(sum(draw)/len(draw))
    samples.sort()
    return {'difference': sum(d for _, d in observations)/len(observations),
            'family_bootstrap_95_percentile': [samples[249], samples[9749]],
            'families': len(groups), 'resamples': 10000, 'seed': 20261022}
