# Frozen evaluation: spurious-retry suppression (--retxSuppress=2 --suppressWait=0.5)

Setting frozen on development seeds 101–110. All rows from one binary on one platform (Linux, libstdc++). Ratios are ours / against; mean ± 95% CI over 10 paired seeds.

| Protocol | Retries sent, without | with suppression | Ratio | Retries cancelled |
|---|---|---|---|---|
| LAQR-E | 1184301 | 722121 | 0.61× | 337249 |
| QLFR+R | 1373219 | 888758 | 0.65× | 332228 |
| QLFR-SR | 1090783 | 687839 | 0.63× | 295770 |

## A. Effect of suppression on each protocol

Holm correction over all 72 delivery comparisons in this family.

### No fading, evaluation seeds 0–9

| Scenario | Ours | Against | ΔPDR (points) | Energy | J/pkt | Lifetime | Δdelay (s) | Holm p | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| Density, spread-out | LAQR-E + suppression | LAQR-E | +1.3 ± 0.6 | 0.905 ± 0.005 | 0.895 ± 0.006 | 1.076 ± 0.017 | -0.12 ± 0.05 | 0.033 | **higher PDR**, less energy |
| Density, spread-out | QLFR+R + suppression | QLFR+R | +0.6 ± 0.4 | 0.892 ± 0.026 | 0.890 ± 0.025 | 1.121 ± 0.026 | -0.15 ± 0.05 | 0.278 | same PDR, less energy |
| Density, spread-out | QLFR-SR + suppression | QLFR-SR | +0.1 ± 0.4 | 0.910 ± 0.015 | 0.913 ± 0.016 | 1.075 ± 0.019 | -0.10 ± 0.04 | 1.000 | same PDR, less energy |
| Density, simultaneous | LAQR-E + suppression | LAQR-E | +1.8 ± 0.8 | 0.921 ± 0.007 | 0.908 ± 0.006 | 1.038 ± 0.011 | -0.02 ± 0.03 | 0.039 | **higher PDR**, less energy |
| Density, simultaneous | QLFR+R + suppression | QLFR+R | +1.0 ± 0.4 | 0.929 ± 0.023 | 0.923 ± 0.023 | 1.047 ± 0.030 | -0.09 ± 0.04 | 0.009 | **higher PDR**, less energy |
| Density, simultaneous | QLFR-SR + suppression | QLFR-SR | +1.0 ± 0.4 | 0.925 ± 0.016 | 0.919 ± 0.014 | 1.071 ± 0.024 | -0.08 ± 0.05 | 0.009 | **higher PDR**, less energy |
| 1 source | LAQR-E + suppression | LAQR-E | -0.6 ± 2.2 | 0.961 ± 0.015 | 0.969 ± 0.028 | 1.068 ± 0.016 | +0.09 ± 0.11 | 1.000 | same PDR, less energy |
| 1 source | QLFR+R + suppression | QLFR+R | +0.4 ± 1.1 | 1.001 ± 0.015 | 0.997 ± 0.023 | 1.000 ± 0.021 | -0.01 ± 0.03 | 1.000 | same PDR, same energy |
| 1 source | QLFR-SR + suppression | QLFR-SR | -0.2 ± 0.8 | 0.971 ± 0.030 | 0.973 ± 0.023 | 1.035 ± 0.049 | -0.04 ± 0.06 | 1.000 | same PDR, same energy |
| 2 sources | LAQR-E + suppression | LAQR-E | +0.8 ± 1.2 | 0.900 ± 0.016 | 0.893 ± 0.019 | 1.145 ± 0.026 | -0.01 ± 0.05 | 1.000 | same PDR, less energy |
| 2 sources | QLFR+R + suppression | QLFR+R | -0.6 ± 1.6 | 0.944 ± 0.041 | 0.951 ± 0.053 | 1.089 ± 0.083 | +0.02 ± 0.08 | 1.000 | same PDR, less energy |
| 2 sources | QLFR-SR + suppression | QLFR-SR | -0.2 ± 0.7 | 0.976 ± 0.059 | 0.979 ± 0.063 | 1.032 ± 0.077 | +0.02 ± 0.08 | 1.000 | same PDR, same energy |
| 5 sources | LAQR-E + suppression | LAQR-E | +1.6 ± 1.1 | 0.912 ± 0.011 | 0.897 ± 0.015 | 1.078 ± 0.024 | -0.09 ± 0.07 | 0.472 | same PDR, less energy |
| 5 sources | QLFR+R + suppression | QLFR+R | +0.5 ± 0.5 | 0.924 ± 0.069 | 0.919 ± 0.071 | 1.124 ± 0.098 | -0.14 ± 0.15 | 1.000 | same PDR, less energy |
| 5 sources | QLFR-SR + suppression | QLFR-SR | -0.4 ± 0.6 | 0.948 ± 0.035 | 0.952 ± 0.036 | 1.055 ± 0.067 | -0.07 ± 0.12 | 1.000 | same PDR, less energy |
| 10 sources | LAQR-E + suppression | LAQR-E | +4.6 ± 1.9 | 0.970 ± 0.020 | 0.918 ± 0.017 | 1.014 ± 0.035 | -0.17 ± 0.17 | 0.025 | **higher PDR**, less energy |
| 10 sources | QLFR+R + suppression | QLFR+R | +3.4 ± 1.2 | 0.997 ± 0.012 | 0.956 ± 0.014 | 0.980 ± 0.022 | -0.03 ± 0.11 | 0.007 | **higher PDR**, same energy |
| 10 sources | QLFR-SR + suppression | QLFR-SR | +4.1 ± 1.3 | 0.978 ± 0.015 | 0.931 ± 0.023 | 0.984 ± 0.023 | -0.01 ± 0.16 | 0.004 | **higher PDR**, less energy |
| 1 m/s | LAQR-E + suppression | LAQR-E | +0.3 ± 0.9 | 0.936 ± 0.011 | 0.933 ± 0.012 | 1.050 ± 0.033 | -0.11 ± 0.06 | 1.000 | same PDR, less energy |
| 1 m/s | QLFR+R + suppression | QLFR+R | -0.2 ± 0.5 | 0.932 ± 0.116 | 0.935 ± 0.118 | 1.132 ± 0.186 | -0.09 ± 0.25 | 1.000 | same PDR, same energy |
| 1 m/s | QLFR-SR + suppression | QLFR-SR | +0.0 ± 0.5 | 0.886 ± 0.069 | 0.885 ± 0.064 | 1.157 ± 0.098 | -0.09 ± 0.09 | 1.000 | same PDR, less energy |
| 5 m/s | LAQR-E + suppression | LAQR-E | +1.2 ± 1.0 | 0.920 ± 0.017 | 0.907 ± 0.014 | 1.073 ± 0.036 | -0.16 ± 0.09 | 0.940 | same PDR, less energy |
| 5 m/s | QLFR+R + suppression | QLFR+R | -0.4 ± 0.3 | 0.902 ± 0.078 | 0.905 ± 0.077 | 1.128 ± 0.117 | -0.18 ± 0.17 | 1.000 | same PDR, less energy |
| 5 m/s | QLFR-SR + suppression | QLFR-SR | +0.0 ± 0.9 | 0.911 ± 0.033 | 0.911 ± 0.027 | 1.099 ± 0.075 | -0.22 ± 0.10 | 1.000 | same PDR, less energy |

### No fading, fresh seeds 200–209

| Scenario | Ours | Against | ΔPDR (points) | Energy | J/pkt | Lifetime | Δdelay (s) | Holm p | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| Density, spread-out | LAQR-E + suppression | LAQR-E | +0.8 ± 0.7 | 0.903 ± 0.009 | 0.899 ± 0.009 | 1.082 ± 0.021 | -0.13 ± 0.05 | 1.000 | same PDR, less energy |
| Density, spread-out | QLFR+R + suppression | QLFR+R | +0.4 ± 0.4 | 0.906 ± 0.017 | 0.907 ± 0.017 | 1.084 ± 0.034 | -0.15 ± 0.07 | 1.000 | same PDR, less energy |
| Density, spread-out | QLFR-SR + suppression | QLFR-SR | +0.4 ± 0.5 | 0.925 ± 0.015 | 0.924 ± 0.015 | 1.058 ± 0.022 | -0.06 ± 0.04 | 1.000 | same PDR, less energy |
| Density, simultaneous | LAQR-E + suppression | LAQR-E | +1.1 ± 0.6 | 0.922 ± 0.004 | 0.914 ± 0.006 | 1.062 ± 0.018 | -0.05 ± 0.06 | 0.141 | same PDR, less energy |
| Density, simultaneous | QLFR+R + suppression | QLFR+R | +1.2 ± 0.6 | 0.912 ± 0.017 | 0.908 ± 0.016 | 1.066 ± 0.023 | -0.12 ± 0.05 | 0.046 | **higher PDR**, less energy |
| Density, simultaneous | QLFR-SR + suppression | QLFR-SR | +0.9 ± 0.5 | 0.903 ± 0.008 | 0.900 ± 0.008 | 1.078 ± 0.020 | -0.05 ± 0.05 | 0.314 | same PDR, less energy |
| 1 source | LAQR-E + suppression | LAQR-E | -1.2 ± 3.5 | 0.971 ± 0.012 | 0.986 ± 0.044 | 1.066 ± 0.024 | +0.08 ± 0.08 | 1.000 | same PDR, less energy |
| 1 source | QLFR+R + suppression | QLFR+R | +0.0 ± 1.0 | 0.983 ± 0.029 | 0.983 ± 0.033 | 1.031 ± 0.048 | +0.01 ± 0.01 | 1.000 | same PDR, same energy |
| 1 source | QLFR-SR + suppression | QLFR-SR | +0.0 ± 0.7 | 0.996 ± 0.033 | 0.996 ± 0.036 | 1.013 ± 0.052 | +0.01 ± 0.04 | 1.000 | same PDR, same energy |
| 2 sources | LAQR-E + suppression | LAQR-E | +0.1 ± 1.5 | 0.916 ± 0.027 | 0.915 ± 0.027 | 1.118 ± 0.053 | +0.01 ± 0.08 | 1.000 | same PDR, less energy |
| 2 sources | QLFR+R + suppression | QLFR+R | -1.4 ± 1.6 | 1.005 ± 0.061 | 1.020 ± 0.063 | 1.012 ± 0.077 | +0.05 ± 0.08 | 1.000 | same PDR, same energy |
| 2 sources | QLFR-SR + suppression | QLFR-SR | +0.3 ± 1.2 | 0.949 ± 0.039 | 0.946 ± 0.036 | 1.065 ± 0.054 | -0.04 ± 0.09 | 1.000 | same PDR, less energy |
| 5 sources | LAQR-E + suppression | LAQR-E | +0.8 ± 1.1 | 0.903 ± 0.022 | 0.896 ± 0.023 | 1.138 ± 0.049 | -0.13 ± 0.09 | 1.000 | same PDR, less energy |
| 5 sources | QLFR+R + suppression | QLFR+R | -0.1 ± 0.8 | 0.910 ± 0.062 | 0.911 ± 0.064 | 1.105 ± 0.090 | -0.14 ± 0.12 | 1.000 | same PDR, less energy |
| 5 sources | QLFR-SR + suppression | QLFR-SR | +0.1 ± 1.0 | 0.947 ± 0.040 | 0.946 ± 0.040 | 1.060 ± 0.060 | -0.11 ± 0.10 | 1.000 | same PDR, less energy |
| 10 sources | LAQR-E + suppression | LAQR-E | +3.9 ± 1.1 | 0.972 ± 0.012 | 0.927 ± 0.012 | 1.030 ± 0.019 | -0.00 ± 0.15 | 0.001 | **higher PDR**, less energy |
| 10 sources | QLFR+R + suppression | QLFR+R | +3.9 ± 1.8 | 1.005 ± 0.005 | 0.958 ± 0.021 | 0.977 ± 0.025 | +0.01 ± 0.18 | 0.057 | same PDR, same energy |
| 10 sources | QLFR-SR + suppression | QLFR-SR | +3.9 ± 0.9 | 0.978 ± 0.015 | 0.934 ± 0.016 | 1.020 ± 0.022 | -0.08 ± 0.09 | 0.000 | **higher PDR**, less energy |
| 1 m/s | LAQR-E + suppression | LAQR-E | +0.9 ± 1.0 | 0.910 ± 0.023 | 0.902 ± 0.025 | 1.102 ± 0.040 | -0.09 ± 0.09 | 1.000 | same PDR, less energy |
| 1 m/s | QLFR+R + suppression | QLFR+R | +0.1 ± 0.6 | 0.992 ± 0.079 | 0.991 ± 0.077 | 1.027 ± 0.118 | -0.02 ± 0.13 | 1.000 | same PDR, same energy |
| 1 m/s | QLFR-SR + suppression | QLFR-SR | +0.1 ± 0.7 | 0.915 ± 0.056 | 0.914 ± 0.057 | 1.102 ± 0.088 | -0.07 ± 0.10 | 1.000 | same PDR, less energy |
| 5 m/s | LAQR-E + suppression | LAQR-E | -0.3 ± 2.1 | 0.900 ± 0.024 | 0.903 ± 0.023 | 1.102 ± 0.049 | -0.21 ± 0.12 | 1.000 | same PDR, less energy |
| 5 m/s | QLFR+R + suppression | QLFR+R | +0.8 ± 0.5 | 0.952 ± 0.099 | 0.944 ± 0.097 | 1.073 ± 0.139 | -0.08 ± 0.25 | 0.317 | same PDR, same energy |
| 5 m/s | QLFR-SR + suppression | QLFR-SR | +0.3 ± 0.6 | 0.922 ± 0.046 | 0.919 ± 0.047 | 1.075 ± 0.063 | -0.09 ± 0.15 | 1.000 | same PDR, less energy |

### Rician K = 5, seeds 0–9

| Scenario | Ours | Against | ΔPDR (points) | Energy | J/pkt | Lifetime | Δdelay (s) | Holm p | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| Density, spread-out | LAQR-E + suppression | LAQR-E | +0.8 ± 0.8 | 0.907 ± 0.006 | 0.897 ± 0.010 | 1.082 ± 0.021 | -0.01 ± 0.05 | 1.000 | same PDR, less energy |
| Density, spread-out | QLFR+R + suppression | QLFR+R | +0.9 ± 0.5 | 0.918 ± 0.017 | 0.913 ± 0.017 | 1.084 ± 0.016 | -0.08 ± 0.04 | 0.236 | same PDR, less energy |
| Density, spread-out | QLFR-SR + suppression | QLFR-SR | +0.3 ± 0.4 | 0.912 ± 0.011 | 0.910 ± 0.010 | 1.071 ± 0.021 | -0.08 ± 0.04 | 1.000 | same PDR, less energy |
| Density, simultaneous | LAQR-E + suppression | LAQR-E | +0.9 ± 1.0 | 0.912 ± 0.008 | 0.906 ± 0.010 | 1.079 ± 0.018 | +0.09 ± 0.04 | 1.000 | same PDR, less energy |
| Density, simultaneous | QLFR+R + suppression | QLFR+R | +0.4 ± 0.5 | 0.925 ± 0.018 | 0.927 ± 0.017 | 1.070 ± 0.021 | -0.05 ± 0.05 | 1.000 | same PDR, less energy |
| Density, simultaneous | QLFR-SR + suppression | QLFR-SR | +0.8 ± 0.5 | 0.914 ± 0.018 | 0.909 ± 0.018 | 1.069 ± 0.024 | +0.00 ± 0.06 | 0.317 | same PDR, less energy |
| 1 source | LAQR-E + suppression | LAQR-E | -3.2 ± 3.0 | 0.927 ± 0.018 | 0.961 ± 0.027 | 1.120 ± 0.026 | +0.12 ± 0.19 | 1.000 | same PDR, less energy |
| 1 source | QLFR+R + suppression | QLFR+R | +0.4 ± 1.1 | 0.963 ± 0.027 | 0.958 ± 0.020 | 1.055 ± 0.048 | +0.11 ± 0.10 | 1.000 | same PDR, less energy |
| 1 source | QLFR-SR + suppression | QLFR-SR | -0.6 ± 1.2 | 0.959 ± 0.032 | 0.965 ± 0.027 | 1.053 ± 0.047 | +0.11 ± 0.14 | 1.000 | same PDR, less energy |
| 2 sources | LAQR-E + suppression | LAQR-E | -1.6 ± 2.8 | 0.907 ± 0.018 | 0.922 ± 0.023 | 1.153 ± 0.048 | +0.05 ± 0.17 | 1.000 | same PDR, less energy |
| 2 sources | QLFR+R + suppression | QLFR+R | +0.2 ± 1.0 | 0.956 ± 0.025 | 0.953 ± 0.021 | 1.073 ± 0.053 | -0.05 ± 0.10 | 1.000 | same PDR, less energy |
| 2 sources | QLFR-SR + suppression | QLFR-SR | -0.1 ± 1.4 | 0.938 ± 0.030 | 0.938 ± 0.026 | 1.054 ± 0.046 | +0.05 ± 0.09 | 1.000 | same PDR, less energy |
| 5 sources | LAQR-E + suppression | LAQR-E | +1.0 ± 1.3 | 0.912 ± 0.013 | 0.902 ± 0.017 | 1.118 ± 0.041 | -0.06 ± 0.12 | 1.000 | same PDR, less energy |
| 5 sources | QLFR+R + suppression | QLFR+R | +0.4 ± 1.2 | 0.902 ± 0.031 | 0.898 ± 0.031 | 1.117 ± 0.038 | -0.11 ± 0.13 | 1.000 | same PDR, less energy |
| 5 sources | QLFR-SR + suppression | QLFR-SR | +0.4 ± 0.3 | 0.929 ± 0.025 | 0.926 ± 0.023 | 1.042 ± 0.040 | -0.10 ± 0.11 | 1.000 | same PDR, less energy |
| 10 sources | LAQR-E + suppression | LAQR-E | +2.6 ± 1.5 | 0.932 ± 0.013 | 0.902 ± 0.017 | 1.068 ± 0.028 | -0.06 ± 0.08 | 0.207 | same PDR, less energy |
| 10 sources | QLFR+R + suppression | QLFR+R | +3.4 ± 1.6 | 0.986 ± 0.008 | 0.947 ± 0.014 | 0.995 ± 0.026 | -0.06 ± 0.15 | 0.051 | same PDR, less energy |
| 10 sources | QLFR-SR + suppression | QLFR-SR | +3.0 ± 1.8 | 0.956 ± 0.010 | 0.923 ± 0.021 | 1.030 ± 0.027 | +0.00 ± 0.11 | 0.293 | same PDR, less energy |
| 1 m/s | LAQR-E + suppression | LAQR-E | +0.9 ± 1.4 | 0.934 ± 0.014 | 0.925 ± 0.016 | 1.100 ± 0.028 | +0.05 ± 0.07 | 1.000 | same PDR, less energy |
| 1 m/s | QLFR+R + suppression | QLFR+R | +0.5 ± 0.7 | 0.923 ± 0.033 | 0.918 ± 0.032 | 1.095 ± 0.044 | -0.11 ± 0.09 | 1.000 | same PDR, less energy |
| 1 m/s | QLFR-SR + suppression | QLFR-SR | -0.4 ± 0.7 | 0.937 ± 0.032 | 0.941 ± 0.033 | 1.055 ± 0.062 | +0.01 ± 0.08 | 1.000 | same PDR, less energy |
| 5 m/s | LAQR-E + suppression | LAQR-E | +0.5 ± 1.7 | 0.903 ± 0.015 | 0.897 ± 0.015 | 1.123 ± 0.039 | -0.13 ± 0.08 | 1.000 | same PDR, less energy |
| 5 m/s | QLFR+R + suppression | QLFR+R | +0.0 ± 1.2 | 0.905 ± 0.027 | 0.905 ± 0.021 | 1.113 ± 0.044 | -0.13 ± 0.10 | 1.000 | same PDR, less energy |
| 5 m/s | QLFR-SR + suppression | QLFR-SR | +0.7 ± 1.0 | 0.925 ± 0.020 | 0.919 ± 0.024 | 1.071 ± 0.033 | -0.12 ± 0.11 | 1.000 | same PDR, less energy |

**Tally (all seed sets):**

| Ours | Against | Comparisons | Higher PDR | Lower PDR | Less energy | More energy |
|---|---|---|---|---|---|---|
| LAQR-E + suppression | LAQR-E | 24 | 4 | 0 | 24 | 0 |
| QLFR+R + suppression | QLFR+R | 24 | 3 | 0 | 16 | 0 |
| QLFR-SR + suppression | QLFR-SR | 24 | 3 | 0 | 21 | 0 |

## B. LAQR-E against the strongest baselines

Holm correction over all 192 delivery comparisons in this family.

### No fading, evaluation seeds 0–9

| Scenario | Ours | Against | ΔPDR (points) | Energy | J/pkt | Lifetime | Δdelay (s) | Holm p | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| Density, spread-out | LAQR-E + suppression | QLFR+R | +4.7 ± 0.5 | 0.877 ± 0.026 | 0.826 ± 0.021 | 1.063 ± 0.024 | +0.34 ± 0.07 | 0.000 | **higher PDR**, less energy |
| Density, spread-out | LAQR-E + suppression | QLFR-SR | +4.7 ± 0.5 | 0.994 ± 0.019 | 0.936 ± 0.017 | 1.016 ± 0.023 | +0.05 ± 0.06 | 0.000 | **higher PDR**, same energy |
| Density, spread-out | LAQR-E + suppression | QLFR+R + suppression | +4.2 ± 0.7 | 0.985 ± 0.033 | 0.928 ± 0.029 | 0.949 ± 0.026 | +0.49 ± 0.06 | 0.000 | **higher PDR**, same energy |
| Density, spread-out | LAQR-E + suppression | QLFR-SR + suppression | +4.6 ± 0.6 | 1.093 ± 0.026 | 1.026 ± 0.022 | 0.946 ± 0.028 | +0.15 ± 0.05 | 0.000 | **higher PDR**, more energy |
| Density, spread-out | LAQR-E | QLFR+R | +3.4 ± 0.4 | 0.970 ± 0.029 | 0.922 ± 0.027 | 0.988 ± 0.028 | +0.46 ± 0.08 | 0.000 | **higher PDR**, less energy |
| Density, spread-out | LAQR-E | QLFR-SR | +3.4 ± 0.5 | 1.099 ± 0.022 | 1.046 ± 0.018 | 0.944 ± 0.014 | +0.16 ± 0.05 | 0.000 | **higher PDR**, more energy |
| Density, spread-out | LAQR-E | QLFR+R + suppression | +2.9 ± 0.7 | 1.088 ± 0.035 | 1.037 ± 0.033 | 0.882 ± 0.020 | +0.61 ± 0.06 | 0.001 | **higher PDR**, more energy |
| Density, spread-out | LAQR-E | QLFR-SR + suppression | +3.3 ± 0.5 | 1.208 ± 0.029 | 1.146 ± 0.023 | 0.879 ± 0.026 | +0.26 ± 0.03 | 0.000 | **higher PDR**, more energy |
| Density, simultaneous | LAQR-E + suppression | QLFR+R | +4.4 ± 0.9 | 0.798 ± 0.017 | 0.758 ± 0.015 | 1.155 ± 0.032 | +0.09 ± 0.06 | 0.000 | **higher PDR**, less energy |
| Density, simultaneous | LAQR-E + suppression | QLFR-SR | +4.3 ± 1.0 | 0.987 ± 0.016 | 0.938 ± 0.011 | 1.017 ± 0.023 | +0.10 ± 0.03 | 0.001 | **higher PDR**, same energy |
| Density, simultaneous | LAQR-E + suppression | QLFR+R + suppression | +3.3 ± 0.8 | 0.859 ± 0.014 | 0.822 ± 0.016 | 1.103 ± 0.025 | +0.19 ± 0.06 | 0.001 | **higher PDR**, less energy |
| Density, simultaneous | LAQR-E + suppression | QLFR-SR + suppression | +3.3 ± 1.1 | 1.068 ± 0.019 | 1.020 ± 0.013 | 0.950 ± 0.019 | +0.17 ± 0.05 | 0.007 | **higher PDR**, more energy |
| Density, simultaneous | LAQR-E | QLFR+R | +2.6 ± 0.7 | 0.866 ± 0.021 | 0.835 ± 0.018 | 1.113 ± 0.037 | +0.12 ± 0.05 | 0.002 | **higher PDR**, less energy |
| Density, simultaneous | LAQR-E | QLFR-SR | +2.4 ± 0.6 | 1.071 ± 0.016 | 1.033 ± 0.013 | 0.980 ± 0.021 | +0.12 ± 0.03 | 0.001 | **higher PDR**, more energy |
| Density, simultaneous | LAQR-E | QLFR+R + suppression | +1.5 ± 0.6 | 0.933 ± 0.018 | 0.905 ± 0.018 | 1.063 ± 0.025 | +0.21 ± 0.07 | 0.036 | **higher PDR**, less energy |
| Density, simultaneous | LAQR-E | QLFR-SR + suppression | +1.4 ± 0.6 | 1.159 ± 0.024 | 1.124 ± 0.016 | 0.916 ± 0.024 | +0.20 ± 0.06 | 0.035 | **higher PDR**, more energy |
| 1 source | LAQR-E + suppression | QLFR+R | +0.0 ± 4.5 | 0.685 ± 0.049 | 0.685 ± 0.040 | 1.376 ± 0.146 | +0.51 ± 0.23 | 1.000 | same PDR, less energy |
| 1 source | LAQR-E + suppression | QLFR-SR | +5.2 ± 4.8 | 0.842 ± 0.036 | 0.799 ± 0.051 | 1.276 ± 0.095 | +0.24 ± 0.14 | 1.000 | same PDR, less energy |
| 1 source | LAQR-E + suppression | QLFR+R + suppression | -0.4 ± 5.0 | 0.684 ± 0.047 | 0.688 ± 0.045 | 1.375 ± 0.133 | +0.52 ± 0.20 | 1.000 | same PDR, less energy |
| 1 source | LAQR-E + suppression | QLFR-SR + suppression | +5.4 ± 5.0 | 0.867 ± 0.037 | 0.822 ± 0.055 | 1.235 ± 0.095 | +0.28 ± 0.11 | 1.000 | same PDR, less energy |
| 1 source | LAQR-E | QLFR+R | +0.6 ± 3.2 | 0.713 ± 0.054 | 0.709 ± 0.053 | 1.289 ± 0.141 | +0.42 ± 0.16 | 1.000 | same PDR, less energy |
| 1 source | LAQR-E | QLFR-SR | +5.8 ± 3.1 | 0.876 ± 0.040 | 0.824 ± 0.041 | 1.194 ± 0.083 | +0.15 ± 0.09 | 0.161 | same PDR, less energy |
| 1 source | LAQR-E | QLFR+R + suppression | +0.2 ± 3.8 | 0.712 ± 0.052 | 0.711 ± 0.056 | 1.288 ± 0.128 | +0.42 ± 0.13 | 1.000 | same PDR, less energy |
| 1 source | LAQR-E | QLFR-SR + suppression | +6.0 ± 3.4 | 0.903 ± 0.045 | 0.847 ± 0.043 | 1.156 ± 0.085 | +0.19 ± 0.06 | 0.193 | same PDR, less energy |
| 2 sources | LAQR-E + suppression | QLFR+R | +3.8 ± 2.6 | 0.794 ± 0.063 | 0.764 ± 0.070 | 1.131 ± 0.135 | +0.45 ± 0.08 | 0.475 | same PDR, less energy |
| 2 sources | LAQR-E + suppression | QLFR-SR | +7.7 ± 1.7 | 0.896 ± 0.054 | 0.825 ± 0.053 | 1.171 ± 0.119 | +0.11 ± 0.06 | 0.000 | **higher PDR**, less energy |
| 2 sources | LAQR-E + suppression | QLFR+R + suppression | +4.4 ± 2.4 | 0.840 ± 0.054 | 0.803 ± 0.058 | 1.037 ± 0.086 | +0.42 ± 0.07 | 0.167 | same PDR, less energy |
| 2 sources | LAQR-E + suppression | QLFR-SR + suppression | +7.9 ± 1.9 | 0.919 ± 0.037 | 0.845 ± 0.038 | 1.136 ± 0.079 | +0.09 ± 0.08 | 0.001 | **higher PDR**, less energy |
| 2 sources | LAQR-E | QLFR+R | +3.0 ± 2.6 | 0.882 ± 0.072 | 0.856 ± 0.081 | 0.989 ± 0.123 | +0.46 ± 0.10 | 1.000 | same PDR, less energy |
| 2 sources | LAQR-E | QLFR-SR | +6.9 ± 1.9 | 0.995 ± 0.058 | 0.924 ± 0.056 | 1.022 ± 0.091 | +0.13 ± 0.09 | 0.002 | **higher PDR**, same energy |
| 2 sources | LAQR-E | QLFR+R + suppression | +3.6 ± 2.4 | 0.933 ± 0.057 | 0.900 ± 0.062 | 0.905 ± 0.069 | +0.43 ± 0.10 | 0.434 | same PDR, less energy |
| 2 sources | LAQR-E | QLFR-SR + suppression | +7.1 ± 1.8 | 1.022 ± 0.041 | 0.946 ± 0.033 | 0.991 ± 0.056 | +0.11 ± 0.10 | 0.001 | **higher PDR**, same energy |
| 5 sources | LAQR-E + suppression | QLFR+R | +7.0 ± 0.9 | 0.923 ± 0.065 | 0.856 ± 0.056 | 0.992 ± 0.085 | +0.43 ± 0.13 | 0.000 | **higher PDR**, less energy |
| 5 sources | LAQR-E + suppression | QLFR-SR | +6.3 ± 0.6 | 1.049 ± 0.037 | 0.981 ± 0.034 | 0.952 ± 0.038 | +0.13 ± 0.08 | 0.000 | **higher PDR**, more energy |
| 5 sources | LAQR-E + suppression | QLFR+R + suppression | +6.4 ± 0.8 | 1.004 ± 0.082 | 0.937 ± 0.079 | 0.891 ± 0.085 | +0.56 ± 0.12 | 0.000 | **higher PDR**, same energy |
| 5 sources | LAQR-E + suppression | QLFR-SR + suppression | +6.7 ± 0.8 | 1.109 ± 0.047 | 1.032 ± 0.038 | 0.907 ± 0.058 | +0.21 ± 0.14 | 0.000 | **higher PDR**, more energy |
| 5 sources | LAQR-E | QLFR+R | +5.4 ± 1.2 | 1.012 ± 0.073 | 0.954 ± 0.064 | 0.922 ± 0.092 | +0.52 ± 0.16 | 0.000 | **higher PDR**, same energy |
| 5 sources | LAQR-E | QLFR-SR | +4.7 ± 1.1 | 1.150 ± 0.035 | 1.094 ± 0.038 | 0.884 ± 0.033 | +0.22 ± 0.07 | 0.001 | **higher PDR**, more energy |
| 5 sources | LAQR-E | QLFR+R + suppression | +4.9 ± 1.2 | 1.100 ± 0.089 | 1.044 ± 0.083 | 0.827 ± 0.083 | +0.66 ± 0.13 | 0.001 | **higher PDR**, more energy |
| 5 sources | LAQR-E | QLFR-SR + suppression | +5.1 ± 1.0 | 1.216 ± 0.049 | 1.150 ± 0.043 | 0.842 ± 0.048 | +0.30 ± 0.10 | 0.000 | **higher PDR**, more energy |
| 10 sources | LAQR-E + suppression | QLFR+R | +6.8 ± 1.8 | 0.844 ± 0.012 | 0.778 ± 0.014 | 1.042 ± 0.042 | -0.20 ± 0.16 | 0.002 | **higher PDR**, less energy |
| 10 sources | LAQR-E + suppression | QLFR-SR | +4.2 ± 1.4 | 0.965 ± 0.016 | 0.918 ± 0.011 | 1.024 ± 0.035 | -0.05 ± 0.13 | 0.007 | **higher PDR**, less energy |
| 10 sources | LAQR-E + suppression | QLFR+R + suppression | +3.4 ± 2.2 | 0.847 ± 0.017 | 0.814 ± 0.021 | 1.064 ± 0.046 | -0.17 ± 0.11 | 0.390 | same PDR, less energy |
| 10 sources | LAQR-E + suppression | QLFR-SR + suppression | +0.1 ± 2.1 | 0.987 ± 0.025 | 0.987 ± 0.033 | 1.042 ± 0.031 | -0.04 ± 0.15 | 1.000 | same PDR, same energy |
| 10 sources | LAQR-E | QLFR+R | +2.1 ± 1.2 | 0.871 ± 0.013 | 0.848 ± 0.019 | 1.029 ± 0.051 | -0.03 ± 0.12 | 0.167 | same PDR, less energy |
| 10 sources | LAQR-E | QLFR-SR | -0.4 ± 0.9 | 0.995 ± 0.012 | 1.000 ± 0.014 | 1.011 ± 0.029 | +0.12 ± 0.19 | 1.000 | same PDR, same energy |
| 10 sources | LAQR-E | QLFR+R + suppression | -1.2 ± 1.3 | 0.874 ± 0.014 | 0.887 ± 0.021 | 1.051 ± 0.049 | -0.00 ± 0.16 | 1.000 | same PDR, less energy |
| 10 sources | LAQR-E | QLFR-SR + suppression | -4.5 ± 1.3 | 1.018 ± 0.023 | 1.075 ± 0.035 | 1.028 ± 0.029 | +0.13 ± 0.11 | 0.003 | **lower PDR**, same energy |
| 1 m/s | LAQR-E + suppression | QLFR+R | +7.1 ± 1.0 | 1.007 ± 0.108 | 0.933 ± 0.095 | 0.861 ± 0.105 | +0.13 ± 0.24 | 0.000 | **higher PDR**, same energy |
| 1 m/s | LAQR-E + suppression | QLFR-SR | +7.6 ± 1.1 | 1.218 ± 0.085 | 1.121 ± 0.069 | 0.801 ± 0.064 | +0.21 ± 0.13 | 0.000 | **higher PDR**, more energy |
| 1 m/s | LAQR-E + suppression | QLFR+R + suppression | +7.3 ± 0.9 | 1.097 ± 0.120 | 1.015 ± 0.116 | 0.780 ± 0.106 | +0.22 ± 0.17 | 0.000 | **higher PDR**, same energy |
| 1 m/s | LAQR-E + suppression | QLFR-SR + suppression | +7.6 ± 1.0 | 1.377 ± 0.061 | 1.270 ± 0.052 | 0.696 ± 0.041 | +0.30 ± 0.11 | 0.000 | **higher PDR**, more energy |
| 1 m/s | LAQR-E | QLFR+R | +6.8 ± 1.0 | 1.077 ± 0.118 | 1.001 ± 0.108 | 0.820 ± 0.099 | +0.24 ± 0.24 | 0.000 | **higher PDR**, same energy |
| 1 m/s | LAQR-E | QLFR-SR | +7.4 ± 1.2 | 1.302 ± 0.095 | 1.202 ± 0.080 | 0.763 ± 0.059 | +0.32 ± 0.14 | 0.000 | **higher PDR**, more energy |
| 1 m/s | LAQR-E | QLFR+R + suppression | +7.0 ± 0.9 | 1.172 ± 0.128 | 1.088 ± 0.121 | 0.740 ± 0.090 | +0.33 ± 0.19 | 0.000 | **higher PDR**, more energy |
| 1 m/s | LAQR-E | QLFR-SR + suppression | +7.3 ± 1.2 | 1.473 ± 0.072 | 1.361 ± 0.061 | 0.663 ± 0.044 | +0.41 ± 0.13 | 0.000 | **higher PDR**, more energy |
| 5 m/s | LAQR-E + suppression | QLFR+R | +4.4 ± 1.0 | 0.911 ± 0.062 | 0.868 ± 0.057 | 1.026 ± 0.073 | +0.65 ± 0.19 | 0.001 | **higher PDR**, less energy |
| 5 m/s | LAQR-E + suppression | QLFR-SR | +4.8 ± 1.3 | 0.951 ± 0.023 | 0.902 ± 0.016 | 1.074 ± 0.052 | -0.04 ± 0.11 | 0.002 | **higher PDR**, less energy |
| 5 m/s | LAQR-E + suppression | QLFR+R + suppression | +4.8 ± 1.0 | 1.018 ± 0.085 | 0.966 ± 0.075 | 0.922 ± 0.088 | +0.84 ± 0.15 | 0.000 | **higher PDR**, same energy |
| 5 m/s | LAQR-E + suppression | QLFR-SR + suppression | +4.8 ± 1.2 | 1.046 ± 0.032 | 0.992 ± 0.027 | 0.981 ± 0.051 | +0.19 ± 0.08 | 0.001 | **higher PDR**, more energy |
| 5 m/s | LAQR-E | QLFR+R | +3.2 ± 0.8 | 0.990 ± 0.063 | 0.956 ± 0.058 | 0.957 ± 0.069 | +0.81 ± 0.18 | 0.002 | **higher PDR**, same energy |
| 5 m/s | LAQR-E | QLFR-SR | +3.6 ± 1.1 | 1.035 ± 0.033 | 0.995 ± 0.022 | 1.003 ± 0.058 | +0.12 ± 0.15 | 0.005 | **higher PDR**, more energy |
| 5 m/s | LAQR-E | QLFR+R + suppression | +3.5 ± 0.9 | 1.108 ± 0.092 | 1.066 ± 0.087 | 0.861 ± 0.088 | +0.99 ± 0.16 | 0.001 | **higher PDR**, more energy |
| 5 m/s | LAQR-E | QLFR-SR + suppression | +3.6 ± 1.0 | 1.138 ± 0.044 | 1.094 ± 0.035 | 0.916 ± 0.058 | +0.34 ± 0.10 | 0.001 | **higher PDR**, more energy |

### No fading, fresh seeds 200–209

| Scenario | Ours | Against | ΔPDR (points) | Energy | J/pkt | Lifetime | Δdelay (s) | Holm p | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| Density, spread-out | LAQR-E + suppression | QLFR+R | +4.6 ± 0.8 | 0.859 ± 0.037 | 0.815 ± 0.032 | 1.074 ± 0.037 | +0.29 ± 0.09 | 0.000 | **higher PDR**, less energy |
| Density, spread-out | LAQR-E + suppression | QLFR-SR | +4.6 ± 0.6 | 1.001 ± 0.020 | 0.946 ± 0.017 | 1.013 ± 0.025 | +0.06 ± 0.06 | 0.000 | **higher PDR**, same energy |
| Density, spread-out | LAQR-E + suppression | QLFR+R + suppression | +4.1 ± 0.6 | 0.949 ± 0.043 | 0.900 ± 0.040 | 0.991 ± 0.035 | +0.44 ± 0.10 | 0.000 | **higher PDR**, less energy |
| Density, spread-out | LAQR-E + suppression | QLFR-SR + suppression | +4.2 ± 0.5 | 1.082 ± 0.020 | 1.024 ± 0.016 | 0.958 ± 0.016 | +0.12 ± 0.04 | 0.000 | **higher PDR**, more energy |
| Density, spread-out | LAQR-E | QLFR+R | +3.8 ± 1.0 | 0.951 ± 0.038 | 0.907 ± 0.033 | 0.992 ± 0.031 | +0.42 ± 0.08 | 0.002 | **higher PDR**, less energy |
| Density, spread-out | LAQR-E | QLFR-SR | +3.8 ± 0.6 | 1.108 ± 0.022 | 1.053 ± 0.016 | 0.936 ± 0.020 | +0.19 ± 0.05 | 0.000 | **higher PDR**, more energy |
| Density, spread-out | LAQR-E | QLFR+R + suppression | +3.3 ± 0.7 | 1.050 ± 0.045 | 1.001 ± 0.040 | 0.916 ± 0.039 | +0.57 ± 0.08 | 0.000 | **higher PDR**, more energy |
| Density, spread-out | LAQR-E | QLFR-SR + suppression | +3.4 ± 0.6 | 1.198 ± 0.025 | 1.140 ± 0.020 | 0.886 ± 0.021 | +0.25 ± 0.05 | 0.000 | **higher PDR**, more energy |
| Density, simultaneous | LAQR-E + suppression | QLFR+R | +4.9 ± 0.9 | 0.782 ± 0.020 | 0.742 ± 0.017 | 1.160 ± 0.028 | +0.05 ± 0.06 | 0.000 | **higher PDR**, less energy |
| Density, simultaneous | LAQR-E + suppression | QLFR-SR | +4.2 ± 0.7 | 0.974 ± 0.011 | 0.925 ± 0.010 | 1.039 ± 0.023 | +0.10 ± 0.05 | 0.000 | **higher PDR**, less energy |
| Density, simultaneous | LAQR-E + suppression | QLFR+R + suppression | +3.6 ± 0.6 | 0.857 ± 0.024 | 0.817 ± 0.022 | 1.089 ± 0.033 | +0.18 ± 0.04 | 0.000 | **higher PDR**, less energy |
| Density, simultaneous | LAQR-E + suppression | QLFR-SR + suppression | +3.3 ± 0.8 | 1.078 ± 0.017 | 1.028 ± 0.014 | 0.963 ± 0.014 | +0.15 ± 0.05 | 0.001 | **higher PDR**, more energy |
| Density, simultaneous | LAQR-E | QLFR+R | +3.8 ± 1.0 | 0.848 ± 0.020 | 0.812 ± 0.017 | 1.093 ± 0.025 | +0.10 ± 0.04 | 0.001 | **higher PDR**, less energy |
| Density, simultaneous | LAQR-E | QLFR-SR | +3.1 ± 0.5 | 1.057 ± 0.012 | 1.012 ± 0.010 | 0.978 ± 0.025 | +0.15 ± 0.03 | 0.000 | **higher PDR**, more energy |
| Density, simultaneous | LAQR-E | QLFR+R + suppression | +2.6 ± 0.8 | 0.930 ± 0.024 | 0.894 ± 0.022 | 1.026 ± 0.031 | +0.23 ± 0.06 | 0.005 | **higher PDR**, less energy |
| Density, simultaneous | LAQR-E | QLFR-SR + suppression | +2.3 ± 0.7 | 1.170 ± 0.018 | 1.125 ± 0.016 | 0.907 ± 0.018 | +0.20 ± 0.05 | 0.003 | **higher PDR**, more energy |
| 1 source | LAQR-E + suppression | QLFR+R | +1.2 ± 2.8 | 0.679 ± 0.047 | 0.670 ± 0.039 | 1.405 ± 0.192 | +0.55 ± 0.11 | 1.000 | same PDR, less energy |
| 1 source | LAQR-E + suppression | QLFR-SR | +5.2 ± 3.9 | 0.868 ± 0.033 | 0.824 ± 0.059 | 1.226 ± 0.068 | +0.27 ± 0.08 | 0.673 | same PDR, less energy |
| 1 source | LAQR-E + suppression | QLFR+R + suppression | +1.2 ± 3.0 | 0.689 ± 0.033 | 0.681 ± 0.032 | 1.356 ± 0.135 | +0.54 ± 0.10 | 1.000 | same PDR, less energy |
| 1 source | LAQR-E + suppression | QLFR-SR + suppression | +5.2 ± 3.8 | 0.872 ± 0.029 | 0.827 ± 0.046 | 1.212 ± 0.056 | +0.26 ± 0.09 | 0.659 | same PDR, less energy |
| 1 source | LAQR-E | QLFR+R | +2.4 ± 2.0 | 0.699 ± 0.050 | 0.682 ± 0.054 | 1.320 ± 0.189 | +0.46 ± 0.07 | 0.978 | same PDR, less energy |
| 1 source | LAQR-E | QLFR-SR | +6.4 ± 1.5 | 0.894 ± 0.034 | 0.834 ± 0.027 | 1.150 ± 0.061 | +0.19 ± 0.06 | 0.001 | **higher PDR**, less energy |
| 1 source | LAQR-E | QLFR+R + suppression | +2.4 ± 1.9 | 0.710 ± 0.035 | 0.692 ± 0.040 | 1.273 ± 0.129 | +0.45 ± 0.07 | 0.797 | same PDR, less energy |
| 1 source | LAQR-E | QLFR-SR + suppression | +6.4 ± 1.6 | 0.898 ± 0.027 | 0.838 ± 0.024 | 1.137 ± 0.057 | +0.17 ± 0.05 | 0.001 | **higher PDR**, less energy |
| 2 sources | LAQR-E + suppression | QLFR+R | +2.6 ± 2.1 | 0.895 ± 0.056 | 0.871 ± 0.052 | 0.951 ± 0.096 | +0.59 ± 0.12 | 0.943 | same PDR, less energy |
| 2 sources | LAQR-E + suppression | QLFR-SR | +7.5 ± 1.4 | 0.890 ± 0.031 | 0.821 ± 0.028 | 1.152 ± 0.068 | +0.08 ± 0.08 | 0.000 | **higher PDR**, less energy |
| 2 sources | LAQR-E + suppression | QLFR+R + suppression | +4.0 ± 2.0 | 0.896 ± 0.070 | 0.859 ± 0.066 | 0.948 ± 0.116 | +0.54 ± 0.09 | 0.103 | same PDR, less energy |
| 2 sources | LAQR-E + suppression | QLFR-SR + suppression | +7.2 ± 1.5 | 0.939 ± 0.036 | 0.869 ± 0.029 | 1.083 ± 0.048 | +0.12 ± 0.08 | 0.000 | **higher PDR**, less energy |
| 2 sources | LAQR-E | QLFR+R | +2.5 ± 2.8 | 0.978 ± 0.061 | 0.954 ± 0.066 | 0.852 ± 0.082 | +0.58 ± 0.08 | 1.000 | same PDR, same energy |
| 2 sources | LAQR-E | QLFR-SR | +7.4 ± 1.2 | 0.973 ± 0.043 | 0.899 ± 0.044 | 1.032 ± 0.061 | +0.07 ± 0.07 | 0.000 | **higher PDR**, same energy |
| 2 sources | LAQR-E | QLFR+R + suppression | +3.9 ± 2.7 | 0.981 ± 0.086 | 0.941 ± 0.085 | 0.852 ± 0.120 | +0.53 ± 0.06 | 0.520 | same PDR, same energy |
| 2 sources | LAQR-E | QLFR-SR + suppression | +7.1 ± 1.8 | 1.026 ± 0.034 | 0.951 ± 0.030 | 0.969 ± 0.025 | +0.11 ± 0.08 | 0.001 | **higher PDR**, same energy |
| 5 sources | LAQR-E + suppression | QLFR+R | +5.9 ± 0.7 | 0.848 ± 0.052 | 0.795 ± 0.048 | 1.104 ± 0.092 | +0.17 ± 0.18 | 0.000 | **higher PDR**, less energy |
| 5 sources | LAQR-E + suppression | QLFR-SR | +6.3 ± 1.3 | 1.044 ± 0.049 | 0.975 ± 0.042 | 0.981 ± 0.056 | +0.10 ± 0.11 | 0.000 | **higher PDR**, same energy |
| 5 sources | LAQR-E + suppression | QLFR+R + suppression | +6.0 ± 0.9 | 0.936 ± 0.065 | 0.877 ± 0.061 | 1.006 ± 0.089 | +0.31 ± 0.14 | 0.000 | **higher PDR**, same energy |
| 5 sources | LAQR-E + suppression | QLFR-SR + suppression | +6.2 ± 0.8 | 1.104 ± 0.061 | 1.033 ± 0.057 | 0.928 ± 0.055 | +0.21 ± 0.12 | 0.000 | **higher PDR**, more energy |
| 5 sources | LAQR-E | QLFR+R | +5.1 ± 1.0 | 0.938 ± 0.052 | 0.888 ± 0.046 | 0.971 ± 0.082 | +0.30 ± 0.19 | 0.000 | **higher PDR**, less energy |
| 5 sources | LAQR-E | QLFR-SR | +5.4 ± 1.4 | 1.155 ± 0.043 | 1.088 ± 0.035 | 0.863 ± 0.043 | +0.22 ± 0.14 | 0.001 | **higher PDR**, more energy |
| 5 sources | LAQR-E | QLFR+R + suppression | +5.2 ± 1.0 | 1.037 ± 0.072 | 0.981 ± 0.074 | 0.887 ± 0.089 | +0.44 ± 0.18 | 0.000 | **higher PDR**, same energy |
| 5 sources | LAQR-E | QLFR-SR + suppression | +5.3 ± 1.2 | 1.221 ± 0.043 | 1.152 ± 0.040 | 0.815 ± 0.027 | +0.33 ± 0.12 | 0.001 | **higher PDR**, more energy |
| 10 sources | LAQR-E + suppression | QLFR+R | +6.9 ± 2.0 | 0.860 ± 0.021 | 0.790 ± 0.022 | 1.058 ± 0.062 | -0.13 ± 0.14 | 0.003 | **higher PDR**, less energy |
| 10 sources | LAQR-E + suppression | QLFR-SR | +2.7 ± 0.9 | 0.960 ± 0.013 | 0.929 ± 0.008 | 1.074 ± 0.023 | -0.12 ± 0.14 | 0.008 | **higher PDR**, less energy |
| 10 sources | LAQR-E + suppression | QLFR+R + suppression | +3.0 ± 1.9 | 0.856 ± 0.021 | 0.826 ± 0.026 | 1.084 ± 0.064 | -0.15 ± 0.19 | 0.326 | same PDR, less energy |
| 10 sources | LAQR-E + suppression | QLFR-SR + suppression | -1.1 ± 0.9 | 0.982 ± 0.012 | 0.996 ± 0.015 | 1.054 ± 0.024 | -0.04 ± 0.15 | 0.908 | same PDR, less energy |
| 10 sources | LAQR-E | QLFR+R | +2.9 ± 2.1 | 0.885 ± 0.015 | 0.852 ± 0.021 | 1.028 ± 0.061 | -0.13 ± 0.16 | 0.555 | same PDR, less energy |
| 10 sources | LAQR-E | QLFR-SR | -1.2 ± 1.1 | 0.988 ± 0.009 | 1.002 ± 0.011 | 1.043 ± 0.029 | -0.12 ± 0.11 | 1.000 | same PDR, less energy |
| 10 sources | LAQR-E | QLFR+R + suppression | -0.9 ± 1.8 | 0.880 ± 0.016 | 0.890 ± 0.023 | 1.053 ± 0.058 | -0.14 ± 0.19 | 1.000 | same PDR, less energy |
| 10 sources | LAQR-E | QLFR-SR + suppression | -5.1 ± 1.4 | 1.011 ± 0.014 | 1.074 ± 0.021 | 1.023 ± 0.030 | -0.04 ± 0.09 | 0.002 | **lower PDR**, same energy |
| 1 m/s | LAQR-E + suppression | QLFR+R | +7.7 ± 1.3 | 0.958 ± 0.079 | 0.883 ± 0.076 | 0.909 ± 0.108 | +0.08 ± 0.19 | 0.000 | **higher PDR**, same energy |
| 1 m/s | LAQR-E + suppression | QLFR-SR | +8.3 ± 1.4 | 1.188 ± 0.072 | 1.088 ± 0.072 | 0.808 ± 0.046 | +0.24 ± 0.10 | 0.000 | **higher PDR**, more energy |
| 1 m/s | LAQR-E + suppression | QLFR+R + suppression | +7.6 ± 1.3 | 0.969 ± 0.066 | 0.894 ± 0.063 | 0.889 ± 0.072 | +0.10 ± 0.17 | 0.000 | **higher PDR**, same energy |
| 1 m/s | LAQR-E + suppression | QLFR-SR + suppression | +8.2 ± 1.4 | 1.307 ± 0.110 | 1.197 ± 0.099 | 0.742 ± 0.073 | +0.31 ± 0.10 | 0.000 | **higher PDR**, more energy |
| 1 m/s | LAQR-E | QLFR+R | +6.8 ± 0.6 | 1.053 ± 0.083 | 0.979 ± 0.076 | 0.827 ± 0.103 | +0.18 ± 0.14 | 0.000 | **higher PDR**, same energy |
| 1 m/s | LAQR-E | QLFR-SR | +7.4 ± 0.7 | 1.305 ± 0.071 | 1.206 ± 0.068 | 0.733 ± 0.032 | +0.34 ± 0.09 | 0.000 | **higher PDR**, more energy |
| 1 m/s | LAQR-E | QLFR+R + suppression | +6.7 ± 0.5 | 1.064 ± 0.063 | 0.991 ± 0.059 | 0.807 ± 0.065 | +0.20 ± 0.11 | 0.000 | **higher PDR**, more energy |
| 1 m/s | LAQR-E | QLFR-SR + suppression | +7.3 ± 0.5 | 1.435 ± 0.104 | 1.327 ± 0.094 | 0.671 ± 0.054 | +0.41 ± 0.13 | 0.000 | **higher PDR**, more energy |
| 5 m/s | LAQR-E + suppression | QLFR+R | +2.7 ± 1.9 | 0.853 ± 0.077 | 0.827 ± 0.071 | 1.101 ± 0.106 | +0.47 ± 0.25 | 0.555 | same PDR, less energy |
| 5 m/s | LAQR-E + suppression | QLFR-SR | +3.0 ± 1.7 | 0.922 ± 0.024 | 0.893 ± 0.020 | 1.095 ± 0.056 | -0.11 ± 0.13 | 0.193 | same PDR, less energy |
| 5 m/s | LAQR-E + suppression | QLFR+R + suppression | +1.9 ± 1.7 | 0.901 ± 0.060 | 0.882 ± 0.053 | 1.039 ± 0.089 | +0.55 ± 0.25 | 1.000 | same PDR, less energy |
| 5 m/s | LAQR-E + suppression | QLFR-SR + suppression | +2.7 ± 1.8 | 1.003 ± 0.044 | 0.974 ± 0.039 | 1.020 ± 0.042 | -0.02 ± 0.09 | 0.438 | same PDR, same energy |
| 5 m/s | LAQR-E | QLFR+R | +3.0 ± 1.5 | 0.948 ± 0.086 | 0.916 ± 0.077 | 1.000 ± 0.082 | +0.68 ± 0.25 | 0.096 | same PDR, same energy |
| 5 m/s | LAQR-E | QLFR-SR | +3.3 ± 1.6 | 1.025 ± 0.033 | 0.989 ± 0.026 | 0.995 ± 0.048 | +0.10 ± 0.16 | 0.090 | same PDR, same energy |
| 5 m/s | LAQR-E | QLFR+R + suppression | +2.2 ± 1.5 | 1.003 ± 0.077 | 0.978 ± 0.070 | 0.947 ± 0.099 | +0.76 ± 0.27 | 0.438 | same PDR, same energy |
| 5 m/s | LAQR-E | QLFR-SR + suppression | +3.0 ± 1.5 | 1.116 ± 0.054 | 1.080 ± 0.056 | 0.928 ± 0.047 | +0.19 ± 0.08 | 0.119 | same PDR, more energy |

### Rician K = 5, seeds 0–9

| Scenario | Ours | Against | ΔPDR (points) | Energy | J/pkt | Lifetime | Δdelay (s) | Holm p | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| Density, spread-out | LAQR-E + suppression | QLFR+R | +3.6 ± 0.7 | 0.710 ± 0.011 | 0.692 ± 0.010 | 1.268 ± 0.026 | +0.20 ± 0.04 | 0.000 | **higher PDR**, less energy |
| Density, spread-out | LAQR-E + suppression | QLFR-SR | +1.6 ± 0.8 | 0.898 ± 0.012 | 0.882 ± 0.010 | 1.110 ± 0.021 | +0.06 ± 0.04 | 0.061 | same PDR, less energy |
| Density, spread-out | LAQR-E + suppression | QLFR+R + suppression | +2.7 ± 0.9 | 0.773 ± 0.012 | 0.758 ± 0.010 | 1.170 ± 0.024 | +0.29 ± 0.06 | 0.008 | **higher PDR**, less energy |
| Density, spread-out | LAQR-E + suppression | QLFR-SR + suppression | +1.4 ± 0.8 | 0.985 ± 0.015 | 0.969 ± 0.013 | 1.037 ± 0.025 | +0.14 ± 0.05 | 0.193 | same PDR, same energy |
| Density, spread-out | LAQR-E | QLFR+R | +2.8 ± 0.6 | 0.782 ± 0.011 | 0.771 ± 0.013 | 1.172 ± 0.022 | +0.22 ± 0.05 | 0.000 | **higher PDR**, less energy |
| Density, spread-out | LAQR-E | QLFR-SR | +0.8 ± 0.9 | 0.990 ± 0.009 | 0.983 ± 0.009 | 1.027 ± 0.027 | +0.07 ± 0.04 | 1.000 | same PDR, less energy |
| Density, spread-out | LAQR-E | QLFR+R + suppression | +1.9 ± 0.6 | 0.852 ± 0.013 | 0.844 ± 0.012 | 1.082 ± 0.028 | +0.30 ± 0.05 | 0.004 | **higher PDR**, less energy |
| Density, spread-out | LAQR-E | QLFR-SR + suppression | +0.6 ± 1.0 | 1.085 ± 0.013 | 1.081 ± 0.016 | 0.959 ± 0.021 | +0.16 ± 0.05 | 1.000 | same PDR, more energy |
| Density, simultaneous | LAQR-E + suppression | QLFR+R | +2.5 ± 1.0 | 0.686 ± 0.010 | 0.681 ± 0.012 | 1.294 ± 0.034 | +0.16 ± 0.07 | 0.031 | **higher PDR**, less energy |
| Density, simultaneous | LAQR-E + suppression | QLFR-SR | +0.8 ± 0.8 | 0.889 ± 0.013 | 0.884 ± 0.014 | 1.120 ± 0.027 | +0.18 ± 0.06 | 1.000 | same PDR, less energy |
| Density, simultaneous | LAQR-E + suppression | QLFR+R + suppression | +2.1 ± 0.8 | 0.742 ± 0.009 | 0.735 ± 0.009 | 1.210 ± 0.029 | +0.21 ± 0.07 | 0.023 | **higher PDR**, less energy |
| Density, simultaneous | LAQR-E + suppression | QLFR-SR + suppression | +0.1 ± 0.9 | 0.973 ± 0.018 | 0.973 ± 0.020 | 1.048 ± 0.021 | +0.17 ± 0.05 | 1.000 | same PDR, less energy |
| Density, simultaneous | LAQR-E | QLFR+R | +1.6 ± 1.0 | 0.753 ± 0.012 | 0.752 ± 0.016 | 1.200 ± 0.027 | +0.06 ± 0.04 | 0.367 | same PDR, less energy |
| Density, simultaneous | LAQR-E | QLFR-SR | -0.0 ± 0.7 | 0.975 ± 0.017 | 0.976 ± 0.013 | 1.039 ± 0.026 | +0.08 ± 0.07 | 1.000 | same PDR, less energy |
| Density, simultaneous | LAQR-E | QLFR+R + suppression | +1.2 ± 1.1 | 0.814 ± 0.015 | 0.812 ± 0.013 | 1.122 ± 0.019 | +0.11 ± 0.05 | 1.000 | same PDR, less energy |
| Density, simultaneous | LAQR-E | QLFR-SR + suppression | -0.8 ± 0.9 | 1.067 ± 0.018 | 1.073 ± 0.020 | 0.972 ± 0.017 | +0.08 ± 0.06 | 1.000 | same PDR, more energy |
| 1 source | LAQR-E + suppression | QLFR+R | +1.2 ± 4.8 | 0.600 ± 0.027 | 0.594 ± 0.033 | 1.609 ± 0.087 | +0.67 ± 0.22 | 1.000 | same PDR, less energy |
| 1 source | LAQR-E + suppression | QLFR-SR | +1.0 ± 4.9 | 0.876 ± 0.031 | 0.869 ± 0.043 | 1.169 ± 0.056 | +0.39 ± 0.14 | 1.000 | same PDR, less energy |
| 1 source | LAQR-E + suppression | QLFR+R + suppression | +0.8 ± 4.6 | 0.624 ± 0.028 | 0.620 ± 0.029 | 1.528 ± 0.094 | +0.56 ± 0.19 | 1.000 | same PDR, less energy |
| 1 source | LAQR-E + suppression | QLFR-SR + suppression | +1.6 ± 4.9 | 0.915 ± 0.032 | 0.901 ± 0.040 | 1.111 ± 0.056 | +0.28 ± 0.18 | 1.000 | same PDR, less energy |
| 1 source | LAQR-E | QLFR+R | +4.4 ± 3.1 | 0.648 ± 0.031 | 0.618 ± 0.024 | 1.438 ± 0.089 | +0.54 ± 0.10 | 0.588 | same PDR, less energy |
| 1 source | LAQR-E | QLFR-SR | +4.2 ± 3.3 | 0.945 ± 0.023 | 0.904 ± 0.030 | 1.044 ± 0.053 | +0.27 ± 0.14 | 0.780 | same PDR, less energy |
| 1 source | LAQR-E | QLFR+R + suppression | +4.0 ± 2.9 | 0.674 ± 0.028 | 0.645 ± 0.022 | 1.366 ± 0.083 | +0.44 ± 0.13 | 0.659 | same PDR, less energy |
| 1 source | LAQR-E | QLFR-SR + suppression | +4.8 ± 3.3 | 0.987 ± 0.027 | 0.937 ± 0.024 | 0.992 ± 0.046 | +0.16 ± 0.17 | 0.521 | same PDR, same energy |
| 2 sources | LAQR-E + suppression | QLFR+R | +4.1 ± 2.3 | 0.651 ± 0.031 | 0.623 ± 0.033 | 1.490 ± 0.119 | +0.49 ± 0.10 | 0.193 | same PDR, less energy |
| 2 sources | LAQR-E + suppression | QLFR-SR | +4.5 ± 1.9 | 0.898 ± 0.031 | 0.855 ± 0.036 | 1.150 ± 0.048 | +0.29 ± 0.11 | 0.039 | **higher PDR**, less energy |
| 2 sources | LAQR-E + suppression | QLFR+R + suppression | +3.9 ± 2.1 | 0.681 ± 0.030 | 0.654 ± 0.031 | 1.393 ± 0.119 | +0.54 ± 0.14 | 0.167 | same PDR, less energy |
| 2 sources | LAQR-E + suppression | QLFR-SR + suppression | +4.6 ± 2.1 | 0.958 ± 0.032 | 0.912 ± 0.035 | 1.093 ± 0.052 | +0.24 ± 0.11 | 0.068 | same PDR, less energy |
| 2 sources | LAQR-E | QLFR+R | +5.7 ± 1.7 | 0.718 ± 0.032 | 0.675 ± 0.027 | 1.297 ± 0.123 | +0.44 ± 0.13 | 0.003 | **higher PDR**, less energy |
| 2 sources | LAQR-E | QLFR-SR | +6.1 ± 1.6 | 0.991 ± 0.046 | 0.927 ± 0.032 | 1.002 ± 0.068 | +0.24 ± 0.15 | 0.001 | **higher PDR**, same energy |
| 2 sources | LAQR-E | QLFR+R + suppression | +5.5 ± 1.9 | 0.752 ± 0.036 | 0.708 ± 0.026 | 1.214 ± 0.133 | +0.49 ± 0.17 | 0.010 | **higher PDR**, less energy |
| 2 sources | LAQR-E | QLFR-SR + suppression | +6.2 ± 1.9 | 1.058 ± 0.039 | 0.989 ± 0.038 | 0.950 ± 0.049 | +0.19 ± 0.11 | 0.005 | **higher PDR**, more energy |
| 5 sources | LAQR-E + suppression | QLFR+R | +3.7 ± 1.0 | 0.709 ± 0.035 | 0.680 ± 0.034 | 1.331 ± 0.068 | +0.14 ± 0.14 | 0.002 | **higher PDR**, less energy |
| 5 sources | LAQR-E + suppression | QLFR-SR | +2.9 ± 1.1 | 0.930 ± 0.031 | 0.901 ± 0.027 | 1.110 ± 0.045 | +0.00 ± 0.07 | 0.018 | **higher PDR**, less energy |
| 5 sources | LAQR-E + suppression | QLFR+R + suppression | +3.3 ± 1.2 | 0.785 ± 0.028 | 0.758 ± 0.032 | 1.195 ± 0.077 | +0.25 ± 0.14 | 0.017 | **higher PDR**, less energy |
| 5 sources | LAQR-E + suppression | QLFR-SR + suppression | +2.5 ± 1.0 | 1.001 ± 0.020 | 0.974 ± 0.019 | 1.067 ± 0.045 | +0.10 ± 0.11 | 0.025 | **higher PDR**, same energy |
| 5 sources | LAQR-E | QLFR+R | +2.7 ± 1.4 | 0.777 ± 0.036 | 0.754 ± 0.036 | 1.192 ± 0.055 | +0.20 ± 0.17 | 0.135 | same PDR, less energy |
| 5 sources | LAQR-E | QLFR-SR | +1.9 ± 1.4 | 1.021 ± 0.037 | 0.999 ± 0.025 | 0.995 ± 0.047 | +0.07 ± 0.11 | 0.659 | same PDR, same energy |
| 5 sources | LAQR-E | QLFR+R + suppression | +2.3 ± 1.1 | 0.861 ± 0.028 | 0.840 ± 0.033 | 1.069 ± 0.050 | +0.31 ± 0.10 | 0.067 | same PDR, less energy |
| 5 sources | LAQR-E | QLFR-SR + suppression | +1.5 ± 1.2 | 1.098 ± 0.026 | 1.080 ± 0.025 | 0.957 ± 0.050 | +0.16 ± 0.11 | 0.702 | same PDR, more energy |
| 10 sources | LAQR-E + suppression | QLFR+R | +0.5 ± 1.0 | 0.710 ± 0.011 | 0.706 ± 0.014 | 1.276 ± 0.057 | -0.48 ± 0.07 | 1.000 | same PDR, less energy |
| 10 sources | LAQR-E + suppression | QLFR-SR | +1.9 ± 1.6 | 0.920 ± 0.011 | 0.898 ± 0.017 | 1.120 ± 0.045 | -0.01 ± 0.05 | 1.000 | same PDR, less energy |
| 10 sources | LAQR-E + suppression | QLFR+R + suppression | -3.0 ± 1.4 | 0.720 ± 0.014 | 0.746 ± 0.018 | 1.283 ± 0.063 | -0.41 ± 0.13 | 0.068 | same PDR, less energy |
| 10 sources | LAQR-E + suppression | QLFR-SR + suppression | -1.1 ± 1.3 | 0.962 ± 0.013 | 0.974 ± 0.015 | 1.087 ± 0.040 | -0.01 ± 0.09 | 1.000 | same PDR, less energy |
| 10 sources | LAQR-E | QLFR+R | -2.1 ± 2.0 | 0.762 ± 0.014 | 0.783 ± 0.026 | 1.195 ± 0.048 | -0.41 ± 0.13 | 1.000 | same PDR, less energy |
| 10 sources | LAQR-E | QLFR-SR | -0.7 ± 1.9 | 0.987 ± 0.016 | 0.996 ± 0.019 | 1.049 ± 0.033 | +0.05 ± 0.11 | 1.000 | same PDR, same energy |
| 10 sources | LAQR-E | QLFR+R + suppression | -5.6 ± 1.9 | 0.773 ± 0.018 | 0.828 ± 0.027 | 1.202 ± 0.049 | -0.35 ± 0.12 | 0.009 | **lower PDR**, less energy |
| 10 sources | LAQR-E | QLFR-SR + suppression | -3.7 ± 1.4 | 1.032 ± 0.018 | 1.080 ± 0.022 | 1.019 ± 0.034 | +0.05 ± 0.12 | 0.015 | **lower PDR**, more energy |
| 1 m/s | LAQR-E + suppression | QLFR+R | +6.3 ± 0.9 | 0.720 ± 0.026 | 0.673 ± 0.025 | 1.272 ± 0.078 | -0.07 ± 0.15 | 0.000 | **higher PDR**, less energy |
| 1 m/s | LAQR-E + suppression | QLFR-SR | +6.1 ± 1.3 | 1.019 ± 0.029 | 0.954 ± 0.025 | 0.995 ± 0.058 | +0.18 ± 0.10 | 0.000 | **higher PDR**, same energy |
| 1 m/s | LAQR-E + suppression | QLFR+R + suppression | +5.8 ± 1.1 | 0.780 ± 0.029 | 0.733 ± 0.026 | 1.162 ± 0.059 | +0.03 ± 0.11 | 0.000 | **higher PDR**, less energy |
| 1 m/s | LAQR-E + suppression | QLFR-SR + suppression | +6.5 ± 1.5 | 1.088 ± 0.030 | 1.014 ± 0.026 | 0.945 ± 0.048 | +0.17 ± 0.08 | 0.001 | **higher PDR**, more energy |
| 1 m/s | LAQR-E | QLFR+R | +5.4 ± 0.9 | 0.771 ± 0.026 | 0.727 ± 0.023 | 1.157 ± 0.065 | -0.12 ± 0.12 | 0.000 | **higher PDR**, less energy |
| 1 m/s | LAQR-E | QLFR-SR | +5.2 ± 1.1 | 1.092 ± 0.037 | 1.032 ± 0.034 | 0.905 ± 0.051 | +0.13 ± 0.08 | 0.000 | **higher PDR**, more energy |
| 1 m/s | LAQR-E | QLFR+R + suppression | +4.9 ± 1.1 | 0.836 ± 0.026 | 0.793 ± 0.024 | 1.056 ± 0.040 | -0.01 ± 0.07 | 0.000 | **higher PDR**, less energy |
| 1 m/s | LAQR-E | QLFR-SR + suppression | +5.6 ± 1.5 | 1.166 ± 0.035 | 1.097 ± 0.030 | 0.860 ± 0.046 | +0.12 ± 0.07 | 0.002 | **higher PDR**, more energy |
| 5 m/s | LAQR-E + suppression | QLFR+R | +0.2 ± 1.3 | 0.701 ± 0.016 | 0.700 ± 0.017 | 1.386 ± 0.069 | +0.40 ± 0.15 | 1.000 | same PDR, less energy |
| 5 m/s | LAQR-E + suppression | QLFR-SR | +0.0 ± 1.3 | 0.866 ± 0.012 | 0.866 ± 0.017 | 1.229 ± 0.050 | -0.07 ± 0.10 | 1.000 | same PDR, less energy |
| 5 m/s | LAQR-E + suppression | QLFR+R + suppression | +0.2 ± 1.4 | 0.775 ± 0.025 | 0.774 ± 0.029 | 1.247 ± 0.055 | +0.53 ± 0.18 | 1.000 | same PDR, less energy |
| 5 m/s | LAQR-E + suppression | QLFR-SR + suppression | -0.6 ± 1.0 | 0.936 ± 0.014 | 0.943 ± 0.015 | 1.147 ± 0.030 | +0.05 ± 0.17 | 1.000 | same PDR, less energy |
| 5 m/s | LAQR-E | QLFR+R | -0.4 ± 2.0 | 0.777 ± 0.027 | 0.780 ± 0.020 | 1.237 ± 0.074 | +0.54 ± 0.14 | 1.000 | same PDR, less energy |
| 5 m/s | LAQR-E | QLFR-SR | -0.5 ± 1.7 | 0.959 ± 0.016 | 0.965 ± 0.027 | 1.095 ± 0.033 | +0.06 ± 0.09 | 1.000 | same PDR, less energy |
| 5 m/s | LAQR-E | QLFR+R + suppression | -0.4 ± 1.3 | 0.860 ± 0.036 | 0.863 ± 0.035 | 1.113 ± 0.069 | +0.67 ± 0.17 | 1.000 | same PDR, less energy |
| 5 m/s | LAQR-E | QLFR-SR + suppression | -1.2 ± 1.4 | 1.037 ± 0.023 | 1.051 ± 0.017 | 1.023 ± 0.036 | +0.19 ± 0.13 | 1.000 | same PDR, more energy |

**Tally (all seed sets):**

| Ours | Against | Comparisons | Higher PDR | Lower PDR | Less energy | More energy |
|---|---|---|---|---|---|---|
| LAQR-E + suppression | QLFR+R | 24 | 15 | 0 | 22 | 0 |
| LAQR-E + suppression | QLFR-SR | 24 | 16 | 0 | 16 | 3 |
| LAQR-E + suppression | QLFR+R + suppression | 24 | 13 | 0 | 18 | 0 |
| LAQR-E + suppression | QLFR-SR + suppression | 24 | 13 | 0 | 10 | 10 |
| LAQR-E | QLFR+R | 24 | 12 | 0 | 18 | 0 |
| LAQR-E | QLFR-SR | 24 | 14 | 0 | 7 | 10 |
| LAQR-E | QLFR+R + suppression | 24 | 12 | 1 | 15 | 6 |
| LAQR-E | QLFR-SR + suppression | 24 | 14 | 3 | 2 | 17 |

