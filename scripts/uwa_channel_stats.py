"""Fading statistics of measured channels from the Underwater Acoustic Channel Library
(Zenodo 10.5281/zenodo.21287414). For each channel and hydrophone:
  - wideband gain G(t) = sum over delay taps |h(t,tau)|^2 (what a packet with an equaliser/rake sees)
  - strongest-tap gain (a pessimistic, narrowband-like view)
Reports moment-matched Rician K (Var(P)/E[P]^2 = (1+2K)/(1+K)^2), the 1% and 10% fade depths,
and the time over which the gain decorrelates (autocorrelation < 0.5).
Usage: python3 uwa_channel_stats.py file.mat [file.mat ...]"""
import sys, json
import numpy as np
from uwa_channels import load_channel

def k_moment(p):
    p = p / p.mean()
    r = p.var()            # = (1+2K)/(1+K)^2
    if r >= 1: return 0.0  # Rayleigh or worse
    # solve r K^2 + (2r-2) K + (r-1) = 0
    a, b, c = r, 2*r - 2, r - 1
    return float((-b + np.sqrt(b*b - 4*a*c)) / (2*a))

def decor_time(g, fs):
    x = g - g.mean(); n = len(x)
    ac = np.correlate(x, x, 'full')[n-1:] / (x.var() * n)
    idx = np.where(ac < 0.5)[0]
    return float(idx[0] / fs) if len(idx) else float('nan')

out = {}
for path in sys.argv[1:]:
    c = load_channel(path)
    h = np.asarray(c['h_hat'])
    h = h['real'] + 1j*h['imag'] if h.dtype.names else h
    fs_time = float(np.asarray(c['params']['fs_time']).squeeze())
    fc = float(np.asarray(c['params']['fc']).squeeze())
    # identify axes: time axis has length*1/fs_time = duration; delay taps the smallest
    shp = h.shape
    # h5py reads MATLAB arrays transposed: (T_delay?, M, K_time?) -> pick time axis as the largest
    t_ax = int(np.argmax(shp)); m_ax = int(np.argmin(shp)); d_ax = 3 - t_ax - m_ax
    h = np.moveaxis(h, (t_ax, m_ax, d_ax), (0, 1, 2))   # (time, hydrophone, delay)
    p = np.abs(h)**2
    wide = p.sum(axis=2)            # (time, M)
    strong = p.max(axis=2)
    res = {'fc_kHz': fc/1e3, 'fs_time_Hz': fs_time, 'duration_s': h.shape[0]/fs_time,
           'hydrophones': h.shape[1], 'delay_taps': h.shape[2]}
    for name, g in (('wideband', wide), ('strongest_tap', strong)):
        ks, f1, f10, tc = [], [], [], []
        for m in range(g.shape[1]):
            x = g[:, m] / g[:, m].mean()
            ks.append(k_moment(x))
            f1.append(10*np.log10(np.percentile(x, 1)))
            f10.append(10*np.log10(np.percentile(x, 10)))
            tc.append(decor_time(x, fs_time))
        res[name] = {'K_median': float(np.median(ks)), 'K_range': [float(min(ks)), float(max(ks))],
                     'fade1pct_dB': float(np.median(f1)), 'fade10pct_dB': float(np.median(f10)),
                     'decor_time_s': float(np.nanmedian(tc))}
    out[path.split('/')[-1]] = res
print(json.dumps(out, indent=1))
