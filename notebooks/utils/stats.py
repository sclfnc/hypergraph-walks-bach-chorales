"""Statistics that the tests of notebooks 09 to 14 share: Holm's correction, the sign flips of a paired test, the distance of a typical run and the null of Bach against himself."""
from functools import lru_cache

import numpy as np
import pandas as pd

from utils.constants import FLIPS, NULL_INSTANCES, TEST_SEED


def holm(p):
    """Holm's step-down adjustment of the p-values."""
    p = np.array(p)
    assert not np.isnan(p).any(), "a test without a p-value must be left out before the correction"
    adjusted, running = np.empty(len(p)), 0.0
    for k, i in enumerate(np.argsort(p)):
        running = max(running, min(1.0, (len(p) - k) * p[i]))
        adjusted[i] = running
    return adjusted


def sign_flip(d):
    """The means of d with each melody's sign flipped at random: the null of no difference between two systems on the same melodies."""
    assert not np.isnan(d).any(), "a melody without a value must be left out before the flips"
    return (np.random.default_rng(TEST_SEED).choice([-1, 1], size=(FLIPS, len(d))) * d).mean(1)


def flip_p(d, flips):
    """The two-tailed p of the mean of d among its sign flips: the share of the flips whose mean lies at least as far from zero, the observed one added."""
    return (int((np.abs(flips) >= abs(d.mean())).sum()) + 1) / (len(flips) + 1)


def run_distance(runs, bach):
    """Per melody and measure, the mean over the runs of the distance of one run from Bach (a run without a value is skipped). It is what a typical run does, so systems with one run and with thirty compare fairly; the distance of the mean of the runs favours the system with more runs."""
    return pd.concat([(r - bach).abs() for r in runs]).groupby(level=0).mean().reindex(bach.index)


@lru_cache(maxsize=None)
def resamples(n):
    """Two arrays of NULL_INSTANCES resamples of n melodies, with replacement. An instance of the null of Bach against himself is the statistic between row k of the first and row k of the second: it has the sample size of the system's statistic, and no more noise."""
    rng = np.random.default_rng([TEST_SEED, n])
    return rng.integers(0, n, size=(NULL_INSTANCES, n)), rng.integers(0, n, size=(NULL_INSTANCES, n))


def ks(a, b):
    """The Kolmogorov-Smirnov distance between two samples: the largest gap between their empirical distribution functions."""
    a, b = np.sort(a), np.sort(b)
    pooled = np.concatenate([a, b])
    return np.abs(np.searchsorted(a, pooled, side="right") / len(a) - np.searchsorted(b, pooled, side="right") / len(b)).max()


def tv(p, q):
    """The total variation distance between the shares of two vectors of counts."""
    return 0.5 * np.abs(p / p.sum() - q / q.sum()).sum()


def _p(at_least):
    """The share of the null's instances at or above the system's, the observed one added."""
    return (int(at_least.sum()) + 1) / (NULL_INSTANCES + 1)


def location_test(b, x):
    """z and two-tailed p of the system's mean against Bach's, on the melodies that both have (b and x: their values), in the null of Bach against himself."""
    one, two = resamples(len(b))
    null = b[one].mean(1) - b[two].mean(1)
    observed = x.mean() - b.mean()
    return (observed - null.mean()) / null.std(ddof=1), _p(np.abs(null) >= abs(observed))


def spread_test(b, runs):
    """z and two-tailed p of the system's standard deviation across melodies against Bach's, a run at a time (z is the mean of the z of the runs), and the ratio of the spreads."""
    one, two = resamples(len(b))
    null = b[one].std(1, ddof=1) - b[two].std(1, ddof=1)
    observed = np.array([x.std(ddof=1) - b.std(ddof=1) for x in runs])
    return ((observed - null.mean()) / null.std(ddof=1)).mean(), _p(np.abs(null) >= abs(observed.mean())), np.mean([x.std(ddof=1) for x in runs]) / b.std(ddof=1)


def distribution_test(b, runs):
    """z and one-tailed p of the Kolmogorov-Smirnov distance between the system's values and Bach's, the mean over the runs, in the null of Bach against himself."""
    one, two = resamples(len(b))
    null = np.array([ks(b[i], b[j]) for i, j in zip(one, two)])
    observed = np.mean([ks(b, x) for x in runs])
    return (observed - null.mean()) / null.std(ddof=1), _p(null >= observed)


def cadence_test(bach, runs):
    """z and one-tailed p of the total variation distance between the shares of the cadence classes of Bach and of the system (bach and each run: melodies x classes counts), the mean over the runs."""
    one, two = resamples(len(bach))
    null = np.array([tv(bach[i].sum(0), bach[j].sum(0)) for i, j in zip(one, two)])
    observed = np.mean([tv(bach.sum(0), c.sum(0)) for c in runs])
    return (observed - null.mean()) / null.std(ddof=1), _p(null >= observed)
