"""Holm step-down correction for the paired comparisons of the newer reports (journal plan, step 12).

A family is one comparison (for example LAQR-E + notice vs LAQR-E) over all the scenario cells a table shows; a
delivery difference counts after correction only if its Holm-adjusted p is below 0.05. p comes from the paired
t-test on the per-seed differences (two-sided, n - 1 degrees of freedom), the same test as the 95% t intervals.
"""

import numpy as np
from scipy import stats


def paired_p(diff):
    """Two-sided p of the one-sample t-test of per-seed differences against zero."""
    d = np.asarray(diff, float)
    if len(d) < 2:
        return float("nan")
    if d.std(ddof=1) == 0:
        return 0.0 if d.mean() != 0 else 1.0
    return float(stats.ttest_1samp(d, 0.0).pvalue)


def holm(p):
    """Holm step-down adjusted p-values (NaN entries stay NaN and do not count towards the family size)."""
    p = np.asarray(p, float)
    adj = np.full(len(p), np.nan)
    ok = np.where(~np.isnan(p))[0]
    m = len(ok)
    running = 0.0
    for rank, i in enumerate(ok[np.argsort(p[ok])]):
        running = max(running, min(1.0, (m - rank) * p[i]))
        adj[i] = running
    return adj


def t95(n):
    """Two-sided 95% t quantile with n - 1 degrees of freedom."""
    return float(stats.t.ppf(0.975, n - 1))


def holm_counts(diffs):
    """For one family of per-seed difference arrays: (higher, lower) by the raw 95% test and after Holm."""
    ps = [paired_p(d) for d in diffs]
    adj = holm(ps)
    means = [float(np.mean(d)) for d in diffs]
    raw = (sum(p < 0.05 and m > 0 for p, m in zip(ps, means)), sum(p < 0.05 and m < 0 for p, m in zip(ps, means)))
    cor = (sum(q < 0.05 and m > 0 for q, m in zip(adj, means)), sum(q < 0.05 and m < 0 for q, m in zip(adj, means)))
    return raw, cor, len(diffs)
