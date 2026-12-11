# Time-correlated fading: held-out seeds 0-9

Rician K = 9 drawn afresh per packet (iid) or with fades lasting Tc (Gauss-Markov, correlation exp(-dt/Tc); same marginal law). Frozen held-out configurations; 300 nodes, 3 m/s. Sensor energy. Paired by seed; 95% t interval (9 degrees of freedom); **bold** = the interval excludes zero.

## 2 sources: delivery (PDR) and sensor energy relative to QLFR

| Channel | QLFR | QLFR + 1 retry | LAQR-E | LAQR-E + notice | LAQR-E + memory + 2 retries + notice |
|---|---|---|---|---|---|
| iid (per packet) | 0.893 (1.00×) | 0.898 (1.09×) | 0.959 (0.82×) | 0.956 (0.65×) | 0.963 (0.62×) |
| Tc = 1 s | 0.892 (1.00×) | 0.902 (1.08×) | 0.954 (0.76×) | 0.947 (0.62×) | 0.961 (0.61×) |
| Tc = 5 s | 0.891 (1.00×) | 0.894 (1.08×) | 0.960 (0.75×) | 0.941 (0.60×) | 0.951 (0.61×) |

### Paired comparisons, 2 sources

| Comparison | iid (per packet) | Tc = 1 s | Tc = 5 s |
|---|---|---|---|
| QLFR + 1 retry vs QLFR | +0.5 ± 1.2 pts, **1.10 ± 0.04** | +1.0 ± 1.1 pts, **1.08 ± 0.03** | +0.3 ± 1.4 pts, **1.08 ± 0.03** |
| LAQR-E + notice vs QLFR | **+6.3 ± 1.6** pts, **0.65 ± 0.02** | **+5.5 ± 1.6** pts, **0.62 ± 0.02** | **+5.0 ± 2.2** pts, **0.60 ± 0.02** |
| LAQR-E + notice vs QLFR + 1 retry | **+5.8 ± 1.4** pts, **0.59 ± 0.02** | **+4.5 ± 1.3** pts, **0.57 ± 0.02** | **+4.7 ± 1.8** pts, **0.56 ± 0.02** |
| LAQR-E vs QLFR + 1 retry | **+6.1 ± 1.8** pts, **0.75 ± 0.03** | **+5.2 ± 1.5** pts, **0.70 ± 0.03** | **+6.6 ± 2.1** pts, **0.70 ± 0.03** |
| LAQR-E + memory + 2 retries + notice vs QLFR + 1 retry | **+6.5 ± 1.5** pts, **0.57 ± 0.01** | **+5.9 ± 1.4** pts, **0.56 ± 0.03** | **+5.7 ± 1.8** pts, **0.56 ± 0.03** |

### Correlated minus iid, 2 sources (ΔPDR, points)

| Protocol | Tc = 1 s | Tc = 5 s |
|---|---|---|
| QLFR | -0.1 ± 0.9 | -0.2 ± 1.6 |
| QLFR + 1 retry | +0.4 ± 0.5 | -0.4 ± 0.9 |
| LAQR-E | -0.5 ± 1.8 | +0.1 ± 2.6 |
| LAQR-E + notice | -0.9 ± 1.4 | -1.5 ± 2.4 |
| LAQR-E + memory + 2 retries + notice | -0.2 ± 1.5 | -1.2 ± 1.9 |

## 5 sources: delivery (PDR) and sensor energy relative to QLFR

| Channel | QLFR | QLFR + 1 retry | LAQR-E | LAQR-E + notice | LAQR-E + memory + 2 retries + notice |
|---|---|---|---|---|---|
| iid (per packet) | 0.837 (1.00×) | 0.890 (1.18×) | 0.933 (0.99×) | 0.954 (0.73×) | 0.972 (0.71×) |
| Tc = 1 s | 0.833 (1.00×) | 0.892 (1.17×) | 0.932 (0.95×) | 0.943 (0.72×) | 0.973 (0.71×) |
| Tc = 5 s | 0.855 (1.00×) | 0.898 (1.17×) | 0.930 (0.93×) | 0.949 (0.70×) | 0.975 (0.69×) |

### Paired comparisons, 5 sources

| Comparison | iid (per packet) | Tc = 1 s | Tc = 5 s |
|---|---|---|---|
| QLFR + 1 retry vs QLFR | **+5.3 ± 1.2** pts, **1.18 ± 0.04** | **+6.0 ± 1.8** pts, **1.17 ± 0.04** | **+4.4 ± 1.7** pts, **1.17 ± 0.03** |
| LAQR-E + notice vs QLFR | **+11.7 ± 1.5** pts, **0.73 ± 0.02** | **+11.0 ± 1.7** pts, **0.72 ± 0.02** | **+9.4 ± 1.9** pts, **0.70 ± 0.02** |
| LAQR-E + notice vs QLFR + 1 retry | **+6.4 ± 1.1** pts, **0.63 ± 0.03** | **+5.1 ± 1.1** pts, **0.62 ± 0.03** | **+5.1 ± 1.0** pts, **0.60 ± 0.02** |
| LAQR-E vs QLFR + 1 retry | **+4.2 ± 1.1** pts, **0.84 ± 0.04** | **+4.0 ± 1.5** pts, **0.81 ± 0.03** | **+3.2 ± 0.8** pts, **0.80 ± 0.03** |
| LAQR-E + memory + 2 retries + notice vs QLFR + 1 retry | **+8.1 ± 1.0** pts, **0.60 ± 0.03** | **+8.1 ± 1.4** pts, **0.61 ± 0.03** | **+7.7 ± 0.7** pts, **0.59 ± 0.02** |

### Correlated minus iid, 5 sources (ΔPDR, points)

| Protocol | Tc = 1 s | Tc = 5 s |
|---|---|---|
| QLFR | -0.4 ± 1.2 | **+1.8 ± 1.4** |
| QLFR + 1 retry | +0.2 ± 1.1 | **+0.8 ± 0.7** |
| LAQR-E | -0.0 ± 1.7 | -0.2 ± 1.5 |
| LAQR-E + notice | -1.1 ± 1.4 | -0.5 ± 1.4 |
| LAQR-E + memory + 2 retries + notice | +0.2 ± 1.0 | +0.4 ± 1.4 |

## 10 sources: delivery (PDR) and sensor energy relative to QLFR

| Channel | QLFR | QLFR + 1 retry | LAQR-E | LAQR-E + notice | LAQR-E + memory + 2 retries + notice |
|---|---|---|---|---|---|
| iid (per packet) | 0.614 (1.00×) | 0.804 (1.50×) | 0.804 (1.19×) | 0.865 (0.99×) | 0.938 (1.04×) |
| Tc = 1 s | 0.616 (1.00×) | 0.806 (1.49×) | 0.796 (1.16×) | 0.869 (0.96×) | 0.937 (1.02×) |
| Tc = 5 s | 0.634 (1.00×) | 0.804 (1.47×) | 0.809 (1.15×) | 0.882 (0.95×) | 0.944 (1.02×) |

### Paired comparisons, 10 sources

| Comparison | iid (per packet) | Tc = 1 s | Tc = 5 s |
|---|---|---|---|
| QLFR + 1 retry vs QLFR | **+19.0 ± 2.0** pts, **1.50 ± 0.02** | **+19.0 ± 1.7** pts, **1.49 ± 0.01** | **+17.0 ± 1.6** pts, **1.47 ± 0.02** |
| LAQR-E + notice vs QLFR | **+25.1 ± 1.5** pts, 0.99 ± 0.02 | **+25.3 ± 1.9** pts, **0.96 ± 0.03** | **+24.8 ± 1.4** pts, **0.95 ± 0.03** |
| LAQR-E + notice vs QLFR + 1 retry | **+6.1 ± 1.1** pts, **0.66 ± 0.02** | **+6.3 ± 2.5** pts, **0.64 ± 0.02** | **+7.8 ± 1.4** pts, **0.65 ± 0.02** |
| LAQR-E vs QLFR + 1 retry | +0.0 ± 1.6 pts, **0.79 ± 0.02** | -1.0 ± 2.0 pts, **0.78 ± 0.02** | +0.5 ± 1.4 pts, **0.79 ± 0.01** |
| LAQR-E + memory + 2 retries + notice vs QLFR + 1 retry | **+13.4 ± 1.4** pts, **0.70 ± 0.02** | **+13.0 ± 1.8** pts, **0.69 ± 0.02** | **+14.0 ± 1.6** pts, **0.69 ± 0.02** |

### Correlated minus iid, 10 sources (ΔPDR, points)

| Protocol | Tc = 1 s | Tc = 5 s |
|---|---|---|
| QLFR | +0.2 ± 2.2 | **+2.0 ± 1.4** |
| QLFR + 1 retry | +0.2 ± 1.8 | +0.0 ± 1.8 |
| LAQR-E | -0.8 ± 1.9 | +0.5 ± 1.2 |
| LAQR-E + notice | +0.4 ± 1.3 | **+1.7 ± 1.0** |
| LAQR-E + memory + 2 retries + notice | -0.1 ± 1.2 | +0.6 ± 0.8 |

## Holm check

Each comparison is one family over every (channel, sources) cell; paired t-test on per-seed ΔPDR, Holm-adjusted, 0.05.

| Comparison | Cells | Higher / lower (95% interval) | Higher / lower (after Holm) |
|---|---|---|---|
| QLFR + 1 retry vs QLFR | 9 | 6 / 0 | 6 / 0 |
| LAQR-E + notice vs QLFR | 9 | 9 / 0 | 9 / 0 |
| LAQR-E + notice vs QLFR + 1 retry | 9 | 9 / 0 | 9 / 0 |
| LAQR-E vs QLFR + 1 retry | 9 | 6 / 0 | 6 / 0 |
| LAQR-E + memory + 2 retries + notice vs QLFR + 1 retry | 9 | 9 / 0 | 9 / 0 |

