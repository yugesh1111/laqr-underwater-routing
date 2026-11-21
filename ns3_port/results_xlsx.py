"""Final results as an Excel workbook: results/LAQR-E_final_results.xlsx.
Sheets: Summary, Delivery (PDR), Energy (J), Delay (s), Comparisons (paired 95% CI), Verdict counts.
Uses the same data and pairing as report_v2.py."""
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
import report_er as r
from report_v2 import load, SETS, OURS, BASES, NAMES

d = load()
rows_abs, rows_cmp = [], []
for ss, title in SETS:
    dd = d[d.seedset == ss]
    for lab, g in r.scenarios(dd):
        for v in OURS + BASES:
            q = g[g.variant == v]
            if len(q):
                rows_abs.append(dict(Channel=title, Scenario=lab, Protocol=NAMES[v], PDR=round(q.pdr.mean(), 3),
                                     Energy_J=round(q.energy_used.mean()), Delay_s=round(q.delay.mean(), 2),
                                     J_per_pkt=round(q.jpp.mean(), 3), Lifetime=round(q.lifetime.mean(), 1), Runs=len(q)))
        for o in OURS:
            e = r.per_seed(g, o)
            for b in BASES:
                q = r.per_seed(g, b); k = e.index.intersection(q.index)
                if len(k) < 5: continue
                dp = e.pdr[k] - q.pdr[k]; er_ = e.energy_used[k] / q.energy_used[k]; jr = e.jpp[k] / q.jpp[k]
                lr = e.lifetime[k] / q.lifetime[k]; dl = e.delay[k] - q.delay[k]
                rows_cmp.append({'Channel': title, 'Scenario': lab, 'Ours': NAMES[o], 'Against': NAMES[b],
                    'ΔPDR (points)': round(100 * dp.mean(), 1), '± CI': round(100 * r.ci95(dp), 1),
                    'Energy ratio': round(er_.mean(), 2), 'Energy ± CI': round(r.ci95(er_), 2),
                    'J/pkt ratio': round(jr.mean(), 2), 'Lifetime ratio': round(lr.mean(), 2),
                    'Lifetime ± CI': round(r.ci95(lr), 2), 'Δdelay (s)': round(dl.mean(), 2),
                    'Verdict': r.verdict(dp, er_, jr).replace('**', '')})
A = pd.DataFrame(rows_abs); C = pd.DataFrame(rows_cmp)
order = [NAMES[v] for v in OURS + BASES]
def pivot(col):
    p = A.pivot_table(index=['Channel', 'Scenario'], columns='Protocol', values=col, sort=False)
    return p[[c for c in order if c in p.columns]].reset_index()
V = (C.groupby(['Channel', 'Ours', 'Against'], sort=False).Verdict
       .apply(lambda s: '; '.join(f'{n}× {k}' for k, n in s.value_counts().items())).reset_index())
V['Worse in'] = C.groupby(['Channel', 'Ours', 'Against'], sort=False).Verdict.apply(lambda s: int((s.str.startswith('worse')).sum())).values

summary = pd.DataFrame([
 ['Protocol under test', 'LAQR-E, two settings: ρ = 0.95 (energy/lifetime) and ρ = 0.995 (reliability)'],
 ['Baselines', 'QLFR as published (base paper, IEEE IoTJ 2021); QLFR+R (with our retransmission); QLFR-SR (with our sparse beacons + retransmission); QLAR (JMSE Dec 2025)'],
 ['Simulator', 'ns-3.44 UAN module: Thorp loss, ambient noise, ALOHA collisions, Rician/Rayleigh fading, mobility; 50 rounds of 20 s'],
 ['Scenarios', '8: density 100-500 nodes (spread-out and simultaneous traffic), 1/2/5/10 sources, 1 and 5 m/s'],
 ['Channels / seed sets', 'No fading (eval seeds 0-9; fresh seeds 200-209); Rician K = 5; measured-channel K = 9; Rayleigh (seeds 0-9)'],
 ['Statistics', 'Paired by seed, mean ± 95% CI (t, 9 d.o.f.); a verdict counts only if the CI excludes 0 (delivery) or 1 (energy)'],
 ['Headline 1', 'Against QLFR (base paper): never worse in any of 80 comparisons; up to +22 delivery points (not significant only at light load)'],
 ['Headline 2', 'Against QLAR (2025): higher delivery in every comparison, by 15-53 points (all 80 comparisons)'],
 ['Headline 3', 'At fading measured on real ocean channels (K = 9): never worse than ANY baseline in ANY scenario, both settings'],
 ['Where we lose', '15 of 320 comparisons: 13 under Rayleigh fading (harsher than any measured channel; QLFR+R up to 8.6 points more at ~1.5x our energy), 1 at K = 5 (10 sources vs QLFR+R, -2.1), 1 on fresh seeds (10 sources vs QLFR-SR, -1.2)'],
 ['Costs', '+0.1 to +2 s delay; shorter first-node lifetime under heavy load vs QLFR'],
 ['Raw data', 'ns3_eval_v2.csv, ns3_eval_v2b.csv, ns3_eval_measured.csv, ns3_eval_er.csv, ns3_eval_fading.csv'],
], columns=['Item', 'Value'])

P = r.R / 'LAQR-E_final_results.xlsx'
with pd.ExcelWriter(P, engine='openpyxl') as w:
    summary.to_excel(w, sheet_name='Summary', index=False)
    pivot('PDR').to_excel(w, sheet_name='Delivery (PDR)', index=False)
    pivot('Energy_J').to_excel(w, sheet_name='Energy (J)', index=False)
    pivot('J_per_pkt').to_excel(w, sheet_name='Energy per pkt (J)', index=False)
    pivot('Delay_s').to_excel(w, sheet_name='Delay (s)', index=False)
    C.to_excel(w, sheet_name='Comparisons (95% CI)', index=False)
    V.to_excel(w, sheet_name='Verdict counts', index=False)
    A.to_excel(w, sheet_name='All means', index=False)

wb = load_workbook(P)
good, bad, neu = PatternFill('solid', fgColor='C6EFCE'), PatternFill('solid', fgColor='FFC7CE'), PatternFill('solid', fgColor='FFEB9C')
for ws in wb:
    for c in ws[1]:
        c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='1F4E78'); c.alignment = Alignment(wrap_text=True)
    for i, col in enumerate(ws.columns, 1):
        width = max(len(str(c.value or '')) for c in col)
        ws.column_dimensions[get_column_letter(i)].width = min(max(10, width + 2), 70 if ws.title != 'Summary' else 110)
    ws.freeze_panes = 'A2' if ws.title in ('Summary', 'Comparisons (95% CI)', 'Verdict counts', 'All means') else 'C2'
    if ws.title in ('Delivery (PDR)',):
        for row in ws.iter_rows(min_row=2):
            vals = [c.value for c in row[2:] if isinstance(c.value, (int, float))]
            for c in row[2:]:
                if c.value == max(vals): c.font = Font(bold=True); c.fill = good
    if ws.title == 'Comparisons (95% CI)':
        vc = [c.value for c in ws[1]].index('Verdict')
        for row in ws.iter_rows(min_row=2):
            v = row[vc].value
            row[vc].fill = bad if v.startswith('worse') else good if ('better' in v or 'less energy' in v) else neu
    if ws.title == 'Summary':
        for row in ws.iter_rows(min_row=2):
            row[1].alignment = Alignment(wrap_text=True)
wb.save(P)
print(P, len(A), len(C))
