"""Figure for the final evaluation: delivery ratio per scenario and protocol, one panel per channel."""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, pandas as pd
A = pd.read_excel('results/LAQR-E_final_results.xlsx', sheet_name='All means')
chans = list(dict.fromkeys(A.Channel))
short = {c: c.split(',')[0].replace('Measured-channel fading', 'Measured K = 9').replace('Rician K = 5', 'Rician K = 5') for c in chans}
short = {c: t for c, t in zip(chans, ['No fading (eval)', 'No fading (fresh)', 'Rician K = 5', 'Measured K = 9', 'Rayleigh'])}
sc = list(dict.fromkeys(A.Scenario))
lab = {'Density 100–500, spread-out': 'Dens.\nspread', 'Density 100–500, simultaneous': 'Dens.\nsimult.', '1 source': '1 src', '2 sources': '2 src',
       '5 sources': '5 src', '10 sources': '10 src', '1 m/s': '1 m/s', '5 m/s': '5 m/s'}
style = {'LAQR-E (ρ 0.95)': ('#1f4e9e', 'o', '-'), 'LAQR-E fading profile (ρ 0.995)': ('#c0392b', 's', '-'),
         'QLFR as published': ('#555555', '^', '--'), 'QLFR+R': ('#999999', 'v', '--'),
         'QLFR-SR (sparse beacons + retx)': ('#e69f00', 'D', '--'), 'QLAR (JMSE 2025)': ('#2a9d8f', 'x', ':')}
names = {'LAQR-E (ρ 0.95)': 'LAQR-E ρ=0.95', 'LAQR-E fading profile (ρ 0.995)': 'LAQR-E ρ=0.995', 'QLFR as published': 'QLFR',
         'QLFR+R': 'QLFR+R', 'QLFR-SR (sparse beacons + retx)': 'QLFR-SR', 'QLAR (JMSE 2025)': 'QLAR'}
fig, ax = plt.subplots(1, len(chans), figsize=(15, 3.2), sharey=True)
for a, c in zip(ax, chans):
    d = A[A.Channel == c]
    for p, (col, m, ls) in style.items():
        q = d[d.Protocol == p].set_index('Scenario').reindex(sc)
        a.plot(range(len(sc)), q.PDR, color=col, marker=m, ls=ls, lw=1.2, ms=4, label=names[p])
    a.set_title(short[c], fontsize=10); a.set_xticks(range(len(sc))); a.set_xticklabels([lab[s] for s in sc], fontsize=6.5)
    a.grid(alpha=0.3); a.set_ylim(0.3, 1.0)
ax[0].set_ylabel('Delivery ratio')
ax[0].legend(fontsize=7, loc='lower left', ncol=2)
plt.tight_layout()
plt.savefig('../docs/paper/overleaf/figures/final_pdr.pdf'); print('ok')
