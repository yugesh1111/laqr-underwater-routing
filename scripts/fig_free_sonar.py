"""Figure for the free-sonar results (docs/31_free_sonar.md): (a) range error of the echoes a sender keeps,
(b) position error of the moored sensors, pooled over the held-out traces of ns3_port/run_free_sonar.sh.
Usage: python3 fig_free_sonar.py OUT_BASENAME trace.csv [trace.csv ...]   (writes OUT_BASENAME.pdf and .png)"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import free_sonar as fs  # noqa: E402

if __name__ == '__main__':
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    out, paths = sys.argv[1], sys.argv[2:]
    toa = fs.load_toa(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data',
                                   'uwa_channels_sample', 'toa_peak_minus_first.csv'))
    rerr = {k: [] for k in fs.NOISE}
    lerr = {k: [] for k in fs.NOISE}
    for path in paths:
        tr = fs.parse(path)
        a = fs.accepted(tr)
        static = 'sp0_' in os.path.basename(path)
        for name, (sites, turn, cb, zsd, gsd) in fs.NOISE.items():
            rng = np.random.default_rng(0)
            late = np.concatenate([toa[k] for k in sites]) if sites else np.zeros(0)
            an = fs.add_noise(a, rng, late, turn, cb * rng.choice([-1, 1]))
            rerr[name] += list(np.abs(an[:, 5] - an[:, 6]))
            if static:
                loc = fs.localize(tr, an, rng, zsd, gsd)
                lerr[name] += [float(np.linalg.norm(p - t)) for p, t in loc.values()]
    plt.rcParams.update({'font.family': 'serif', 'font.size': 8})
    fig, ax = plt.subplots(1, 2, figsize=(6.6, 2.4))
    style = {'exact': ('ns-3 timing', '-', 'black'), 'measured': ('measured channels, near', '--', 'black'),
             'pessimistic': ('pessimistic', ':', 'grey')}
    for name, (label, ls, col) in style.items():
        for k, (data, xmax) in enumerate(((rerr[name], 20), (lerr[name], 60))):
            x = np.sort(np.maximum(np.array(data), 1e-3))
            if len(x):
                ax[k].plot(x, np.arange(1, len(x) + 1) / len(x), ls, color=col, lw=1, label=label)
    ax[0].set_xlabel('range error (m)')
    ax[1].set_xlabel('position error (m)')
    ax[0].set_ylabel('fraction')
    ax[0].set_xlim(0, 20)
    ax[1].set_xlim(0, 60)
    for k, t in enumerate(('(a) ranges kept by the sender', '(b) moored sensors, 2-D position')):
        ax[k].set_ylim(0, 1)
        ax[k].grid(True, lw=0.3, color='0.8')
        ax[k].set_title(t, fontsize=8)
    ax[1].legend(loc='lower right', frameon=False, fontsize=7)
    fig.tight_layout()
    fig.savefig(out + '.pdf')
    fig.savefig(out + '.png', dpi=200)
    for name in fs.NOISE:
        r, l_ = np.array(rerr[name]), np.array(lerr[name])
        print('%-11s ranges %d: P50 %.2f P90 %.2f m | positions %d: P50 %.1f P90 %.1f m, within 10 m %.2f' %
              (name, len(r), *np.percentile(r, [50, 90]), len(l_), *np.percentile(l_, [50, 90]),
               (l_ <= 10).mean()))
