"""Wideband gain over time of measured channels (Underwater Acoustic Channel Library, Zenodo
10.5281/zenodo.21287414, CC BY 4.0), in the format of data/uwa_channels_sample/*_wideband_gain.csv:
G(t) = sum over delay taps of |h(t, tau)|^2 for each hydrophone, divided by its mean. This is the fading a
packet sees; laqr-sim replays it with --fadeTrace (time-correlated, one hydrophone and time offset per link).
Usage: python3 -I uwa_gain_series.py OUT_DIR site.mat [site.mat ...]"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uacl_io import axes  # noqa: E402

if __name__ == '__main__':
    import h5py
    out = sys.argv[1]
    for path in sys.argv[2:]:
        name = os.path.basename(path).split('.')[0]
        f = h5py.File(path, 'r')
        fs_t = float(np.array(f['params']['fs_time']).squeeze())
        h = f['h_hat']
        t_ax, m_ax, d_ax = axes(h)
        cols = []
        for m in range(h.shape[m_ax]):  # one hydrophone at a time keeps memory low
            sl = [slice(None)] * 3
            sl[m_ax] = m
            x = h[tuple(sl)]
            x = x['real'] + 1j * x['imag']
            rest = [ax for ax in range(3) if ax != m_ax]
            x = np.moveaxis(x, rest.index(t_ax), 0)  # (time, delay)
            g = (np.abs(x) ** 2).sum(axis=1)
            cols.append(g / g.mean())
        G = np.array(cols).T
        t = np.arange(G.shape[0]) / fs_t
        with open(os.path.join(out, name + '_wideband_gain.csv'), 'w') as o:
            o.write('time_s,' + ','.join('hydrophone_%d' % (k + 1) for k in range(G.shape[1])) + '\n')
            for k in range(G.shape[0]):
                o.write('%.4f,' % t[k] + ','.join('%.5f' % v for v in G[k]) + '\n')
        print(name, 'samples', G.shape[0], 'hydrophones', G.shape[1], 'duration %.1f s' % t[-1])
