"""Arrival-time error of a correlation-peak detector on measured underwater channels
(Underwater Acoustic Channel Library, Zenodo 10.5281/zenodo.21287414, CC BY 4.0).

For each channel snapshot and hydrophone, the power delay profile p(tau) = |h(t, tau)|^2 gives
  - tau_first: the first tap within 10 dB of the strongest (the leading edge, close to the direct path)
  - tau_peak:  the strongest tap (what a plain correlation-peak detector locks on to)
A detector that times a packet by its peak is late by tau_peak - tau_first. A two-way range has two such
detections (the forwarder's and the sender's), so its error is c * (e1 + e2) / 2.
Writes the per-site samples (seconds) to a CSV that scripts/free_sonar.py draws from.
Usage: python3 -I uwa_toa_spread.py OUT.csv site.mat [site.mat ...] [black_cir_first2s.npz]"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uacl_io import load  # noqa: E402


if __name__ == '__main__':
    out, paths = sys.argv[1], sys.argv[2:]
    rng = np.random.default_rng(1)
    rows = []
    for path in paths:
        name = os.path.basename(path).split('.')[0].replace('_cir_first2s', '')
        h, fs_t, fs_d, fc = load(path)
        p = np.abs(h) ** 2
        pk = p.argmax(axis=2)
        thr = p.max(axis=2, keepdims=True) / 10.0
        first = (p >= thr).argmax(axis=2)
        late = ((pk - first) / fs_d).ravel()
        s = rng.choice(late, size=min(2000, late.size), replace=False)
        rows += [(name, fc, v) for v in s]
        q = np.percentile(late, [50, 90, 99])
        print('%-9s fc %6.0f Hz  tap %5.1f us  peak-first P50/P90/P99 = %.2f/%.2f/%.2f ms '
              '(one-way range %.2f/%.2f/%.2f m)  n=%d' %
              (name, fc, 1e6 / fs_d, *(1e3 * q), *(1500 * q), late.size))
    with open(out, 'w') as f:
        f.write('site,fc_hz,peak_minus_first_s\n')
        for n, fc, v in rows:
            f.write('%s,%.0f,%.7f\n' % (n, fc, v))
