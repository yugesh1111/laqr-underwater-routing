"""Reading Underwater Acoustic Channel Library files (Zenodo 10.5281/zenodo.21287414, CC BY 4.0).
MATLAB v7.3 files read with h5py come out with their axes in a file-dependent order; axes() finds them."""
import numpy as np


def axes(h):
    """(time, hydrophone, delay) axes of h_hat. The hydrophone axis is the shortest; of the other two,
    the delay axis is the one along which the mean power profile peaks (a channel impulse response),
    while along time it stays flat."""
    shp = h.shape
    m_ax = int(np.argmin(shp))
    a, b = [k for k in range(3) if k != m_ax]
    sl = [slice(None)] * 3
    sl[m_ax] = 0
    x = h[tuple(sl)]  # 2-D: remaining axes in order (a, b)
    x = x['real'] + 1j * x['imag'] if x.dtype.names else x
    p = np.abs(x) ** 2
    peak_a = p.mean(axis=1).max() / p.mean()   # profile along a
    peak_b = p.mean(axis=0).max() / p.mean()   # profile along b
    d_ax = a if peak_a > peak_b else b
    return (b if d_ax == a else a), m_ax, d_ax


def load(path, max_snapshots=600):
    if path.endswith('.npz'):
        z = np.load(path)
        return z['h'][:, None, :], float(z['fs_time']), float(z['fs_delay']), float(z['fc'])
    import h5py
    f = h5py.File(path, 'r')
    par = {k: float(np.array(f['params'][k]).squeeze()) for k in f['params']}
    h = f['h_hat']
    shp = h.shape
    t_ax, m_ax, d_ax = axes(h)
    # read at most 600 snapshots, evenly spread, so the 1 GB files stay cheap
    idx = np.unique(np.linspace(0, shp[t_ax] - 1, min(max_snapshots, shp[t_ax])).astype(int))
    sl = [slice(None)] * 3
    sl[t_ax] = idx
    x = h[tuple(sl)]
    x = x['real'] + 1j * x['imag']
    x = np.moveaxis(x, (t_ax, m_ax, d_ax), (0, 1, 2))  # (time, hydrophone, delay)
    return x, par['fs_time'], par['fs_delay'], par['fc']
