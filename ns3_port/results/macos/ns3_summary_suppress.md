# Frozen evaluation: spurious-retry suppression (--retxSuppress=2 --suppressWait=0.5)

Setting frozen on development seeds 101–110. All rows from one binary on one platform (macOS, libc++). Ratios are ours / against; mean ± 95% CI over 10 paired seeds.

| Protocol | Retries sent, without | with suppression | Ratio | Retries cancelled |
|---|---|---|---|---|
| LAQR-E | 1183128 | 727753 | 0.62× | 338725 |
| QLFR+R | 1399238 | 892485 | 0.64× | 336248 |
| QLFR-SR | 1089606 | 687001 | 0.63× | 293079 |

## A. Effect of suppression on each protocol

Holm correction over all 72 delivery comparisons in this family.

### No fading, evaluation seeds 0–9

| Scenario | Ours | Against | ΔPDR (points) | Energy | J/pkt | Lifetime | Δdelay (s) | Holm p | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| Density, spread-out | LAQR-E + suppression | LAQR-E | +0.9 ± 0.6 | 0.904 ± 0.012 | 0.898 ± 0.009 | 1.080 ± 0.025 | -0.13 ± 0.06 | 0.376 | same PDR, less energy |
| Density, spread-out | QLFR+R + suppression | QLFR+R | +0.4 ± 0.5 | 0.896 ± 0.024 | 0.895 ± 0.023 | 1.107 ± 0.043 | -0.17 ± 0.06 | 1.000 | same PDR, less energy |
| Density, spread-out | QLFR-SR + suppression | QLFR-SR | +0.3 ± 0.4 | 0.905 ± 0.024 | 0.905 ± 0.022 | 1.081 ± 0.026 | -0.12 ± 0.05 | 1.000 | same PDR, less energy |
| Density, simultaneous | LAQR-E + suppression | LAQR-E | +1.4 ± 0.6 | 0.924 ± 0.008 | 0.912 ± 0.009 | 1.059 ± 0.013 | -0.05 ± 0.04 | 0.022 | **higher PDR**, less energy |
| Density, simultaneous | QLFR+R + suppression | QLFR+R | +1.1 ± 0.5 | 0.913 ± 0.018 | 0.909 ± 0.016 | 1.066 ± 0.024 | -0.11 ± 0.03 | 0.031 | **higher PDR**, less energy |
| Density, simultaneous | QLFR-SR + suppression | QLFR-SR | +0.9 ± 0.4 | 0.917 ± 0.018 | 0.914 ± 0.016 | 1.058 ± 0.020 | -0.02 ± 0.05 | 0.022 | **higher PDR**, less energy |
| 1 source | LAQR-E + suppression | LAQR-E | -0.4 ± 1.8 | 0.964 ± 0.017 | 0.969 ± 0.022 | 1.078 ± 0.028 | +0.10 ± 0.09 | 1.000 | same PDR, less energy |
| 1 source | QLFR+R + suppression | QLFR+R | -0.4 ± 0.9 | 1.003 ± 0.021 | 1.007 ± 0.028 | 1.005 ± 0.029 | +0.02 ± 0.02 | 1.000 | same PDR, same energy |
| 1 source | QLFR-SR + suppression | QLFR-SR | -0.6 ± 1.0 | 0.958 ± 0.031 | 0.965 ± 0.030 | 1.054 ± 0.044 | -0.01 ± 0.06 | 1.000 | same PDR, less energy |
| 2 sources | LAQR-E + suppression | LAQR-E | +0.1 ± 1.4 | 0.909 ± 0.029 | 0.908 ± 0.029 | 1.131 ± 0.049 | +0.03 ± 0.08 | 1.000 | same PDR, less energy |
| 2 sources | QLFR+R + suppression | QLFR+R | +0.5 ± 0.8 | 0.992 ± 0.068 | 0.986 ± 0.063 | 1.027 ± 0.095 | +0.06 ± 0.07 | 1.000 | same PDR, same energy |
| 2 sources | QLFR-SR + suppression | QLFR-SR | -0.2 ± 0.8 | 0.953 ± 0.049 | 0.955 ± 0.047 | 1.062 ± 0.059 | -0.05 ± 0.11 | 1.000 | same PDR, same energy |
| 5 sources | LAQR-E + suppression | LAQR-E | +0.6 ± 1.3 | 0.907 ± 0.026 | 0.902 ± 0.026 | 1.088 ± 0.034 | -0.21 ± 0.10 | 1.000 | same PDR, less energy |
| 5 sources | QLFR+R + suppression | QLFR+R | -0.3 ± 0.5 | 0.886 ± 0.064 | 0.889 ± 0.064 | 1.158 ± 0.100 | -0.18 ± 0.12 | 1.000 | same PDR, less energy |
| 5 sources | QLFR-SR + suppression | QLFR-SR | -0.2 ± 0.8 | 0.916 ± 0.042 | 0.918 ± 0.046 | 1.070 ± 0.053 | -0.12 ± 0.08 | 1.000 | same PDR, less energy |
| 10 sources | LAQR-E + suppression | LAQR-E | +3.2 ± 1.6 | 0.979 ± 0.010 | 0.942 ± 0.017 | 1.008 ± 0.020 | -0.11 ± 0.10 | 0.077 | same PDR, less energy |
| 10 sources | QLFR+R + suppression | QLFR+R | +2.8 ± 1.4 | 1.001 ± 0.006 | 0.967 ± 0.012 | 0.991 ± 0.016 | -0.12 ± 0.14 | 0.086 | same PDR, same energy |
| 10 sources | QLFR-SR + suppression | QLFR-SR | +4.2 ± 1.5 | 0.979 ± 0.020 | 0.931 ± 0.017 | 1.003 ± 0.031 | -0.11 ± 0.07 | 0.009 | **higher PDR**, less energy |
| 1 m/s | LAQR-E + suppression | LAQR-E | -0.9 ± 0.7 | 0.913 ± 0.021 | 0.922 ± 0.024 | 1.082 ± 0.038 | -0.11 ± 0.07 | 0.825 | same PDR, less energy |
| 1 m/s | QLFR+R + suppression | QLFR+R | +0.4 ± 0.4 | 0.887 ± 0.078 | 0.883 ± 0.077 | 1.172 ± 0.120 | -0.18 ± 0.14 | 1.000 | same PDR, less energy |
| 1 m/s | QLFR-SR + suppression | QLFR-SR | -0.2 ± 0.5 | 0.862 ± 0.057 | 0.864 ± 0.059 | 1.183 ± 0.081 | -0.13 ± 0.07 | 1.000 | same PDR, less energy |
| 5 m/s | LAQR-E + suppression | LAQR-E | +0.9 ± 1.7 | 0.914 ± 0.019 | 0.905 ± 0.018 | 1.089 ± 0.030 | -0.09 ± 0.07 | 1.000 | same PDR, less energy |
| 5 m/s | QLFR+R + suppression | QLFR+R | -0.2 ± 0.6 | 0.868 ± 0.050 | 0.870 ± 0.054 | 1.182 ± 0.080 | -0.31 ± 0.13 | 1.000 | same PDR, less energy |
| 5 m/s | QLFR-SR + suppression | QLFR-SR | -0.3 ± 0.6 | 0.919 ± 0.046 | 0.923 ± 0.049 | 1.069 ± 0.067 | -0.10 ± 0.18 | 1.000 | same PDR, less energy |

### No fading, fresh seeds 200–209

| Scenario | Ours | Against | ΔPDR (points) | Energy | J/pkt | Lifetime | Δdelay (s) | Holm p | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| Density, spread-out | LAQR-E + suppression | LAQR-E | +1.0 ± 0.8 | 0.904 ± 0.009 | 0.898 ± 0.013 | 1.081 ± 0.015 | -0.12 ± 0.04 | 0.819 | same PDR, less energy |
| Density, spread-out | QLFR+R + suppression | QLFR+R | +0.6 ± 0.5 | 0.893 ± 0.022 | 0.892 ± 0.022 | 1.101 ± 0.020 | -0.16 ± 0.03 | 1.000 | same PDR, less energy |
| Density, spread-out | QLFR-SR + suppression | QLFR-SR | +0.4 ± 0.6 | 0.921 ± 0.015 | 0.921 ± 0.014 | 1.069 ± 0.024 | -0.09 ± 0.05 | 1.000 | same PDR, less energy |
| Density, simultaneous | LAQR-E + suppression | LAQR-E | +1.4 ± 0.7 | 0.919 ± 0.008 | 0.910 ± 0.007 | 1.062 ± 0.012 | -0.07 ± 0.05 | 0.102 | same PDR, less energy |
| Density, simultaneous | QLFR+R + suppression | QLFR+R | +1.5 ± 0.6 | 0.925 ± 0.023 | 0.919 ± 0.023 | 1.054 ± 0.020 | -0.09 ± 0.05 | 0.029 | **higher PDR**, less energy |
| Density, simultaneous | QLFR-SR + suppression | QLFR-SR | +0.7 ± 0.4 | 0.908 ± 0.015 | 0.905 ± 0.016 | 1.082 ± 0.029 | -0.06 ± 0.06 | 0.150 | same PDR, less energy |
| 1 source | LAQR-E + suppression | LAQR-E | +0.2 ± 2.3 | 0.956 ± 0.020 | 0.954 ± 0.026 | 1.072 ± 0.029 | +0.08 ± 0.05 | 1.000 | same PDR, less energy |
| 1 source | QLFR+R + suppression | QLFR+R | -0.4 ± 1.1 | 0.990 ± 0.035 | 0.994 ± 0.043 | 1.026 ± 0.055 | -0.00 ± 0.04 | 1.000 | same PDR, same energy |
| 1 source | QLFR-SR + suppression | QLFR-SR | +0.2 ± 0.8 | 0.960 ± 0.032 | 0.958 ± 0.032 | 1.052 ± 0.039 | +0.02 ± 0.06 | 1.000 | same PDR, less energy |
| 2 sources | LAQR-E + suppression | LAQR-E | +0.1 ± 1.0 | 0.922 ± 0.027 | 0.921 ± 0.026 | 1.118 ± 0.045 | +0.02 ± 0.07 | 1.000 | same PDR, less energy |
| 2 sources | QLFR+R + suppression | QLFR+R | +0.6 ± 1.6 | 0.966 ± 0.066 | 0.960 ± 0.073 | 1.074 ± 0.107 | +0.05 ± 0.06 | 1.000 | same PDR, same energy |
| 2 sources | QLFR-SR + suppression | QLFR-SR | +0.4 ± 0.6 | 0.983 ± 0.039 | 0.978 ± 0.040 | 1.030 ± 0.061 | +0.05 ± 0.05 | 1.000 | same PDR, same energy |
| 5 sources | LAQR-E + suppression | LAQR-E | +1.6 ± 1.0 | 0.913 ± 0.022 | 0.898 ± 0.024 | 1.090 ± 0.026 | -0.14 ± 0.08 | 0.335 | same PDR, less energy |
| 5 sources | QLFR+R + suppression | QLFR+R | +0.1 ± 0.6 | 0.867 ± 0.081 | 0.867 ± 0.085 | 1.201 ± 0.109 | -0.28 ± 0.21 | 1.000 | same PDR, less energy |
| 5 sources | QLFR-SR + suppression | QLFR-SR | +0.3 ± 0.8 | 0.928 ± 0.044 | 0.925 ± 0.041 | 1.077 ± 0.085 | -0.08 ± 0.11 | 1.000 | same PDR, less energy |
| 10 sources | LAQR-E + suppression | LAQR-E | +4.9 ± 1.1 | 0.977 ± 0.010 | 0.921 ± 0.017 | 0.993 ± 0.030 | -0.09 ± 0.12 | 0.000 | **higher PDR**, less energy |
| 10 sources | QLFR+R + suppression | QLFR+R | +4.5 ± 0.9 | 1.002 ± 0.006 | 0.946 ± 0.012 | 0.984 ± 0.017 | +0.03 ± 0.13 | 0.000 | **higher PDR**, same energy |
| 10 sources | QLFR-SR + suppression | QLFR-SR | +3.9 ± 1.4 | 0.981 ± 0.019 | 0.936 ± 0.025 | 0.990 ± 0.026 | -0.08 ± 0.10 | 0.011 | **higher PDR**, same energy |
| 1 m/s | LAQR-E + suppression | LAQR-E | +1.0 ± 0.7 | 0.917 ± 0.019 | 0.908 ± 0.017 | 1.106 ± 0.038 | -0.11 ± 0.06 | 0.639 | same PDR, less energy |
| 1 m/s | QLFR+R + suppression | QLFR+R | -0.0 ± 0.6 | 0.865 ± 0.075 | 0.865 ± 0.074 | 1.203 ± 0.132 | -0.25 ± 0.20 | 1.000 | same PDR, less energy |
| 1 m/s | QLFR-SR + suppression | QLFR-SR | +0.7 ± 0.7 | 0.935 ± 0.063 | 0.927 ± 0.060 | 1.078 ± 0.071 | -0.03 ± 0.12 | 1.000 | same PDR, less energy |
| 5 m/s | LAQR-E + suppression | LAQR-E | +1.2 ± 2.3 | 0.918 ± 0.014 | 0.906 ± 0.021 | 1.093 ± 0.039 | -0.13 ± 0.10 | 1.000 | same PDR, less energy |
| 5 m/s | QLFR+R + suppression | QLFR+R | -0.1 ± 0.5 | 0.905 ± 0.047 | 0.906 ± 0.047 | 1.104 ± 0.076 | -0.20 ± 0.13 | 1.000 | same PDR, less energy |
| 5 m/s | QLFR-SR + suppression | QLFR-SR | +0.5 ± 0.9 | 0.925 ± 0.043 | 0.920 ± 0.038 | 1.059 ± 0.065 | -0.16 ± 0.16 | 1.000 | same PDR, less energy |

### Rician K = 5, seeds 0–9

| Scenario | Ours | Against | ΔPDR (points) | Energy | J/pkt | Lifetime | Δdelay (s) | Holm p | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| Density, spread-out | LAQR-E + suppression | LAQR-E | +0.4 ± 0.6 | 0.908 ± 0.009 | 0.904 ± 0.010 | 1.099 ± 0.015 | -0.00 ± 0.06 | 1.000 | same PDR, less energy |
| Density, spread-out | QLFR+R + suppression | QLFR+R | +0.5 ± 0.5 | 0.919 ± 0.013 | 0.916 ± 0.013 | 1.076 ± 0.020 | -0.08 ± 0.04 | 1.000 | same PDR, less energy |
| Density, spread-out | QLFR-SR + suppression | QLFR-SR | +0.4 ± 0.5 | 0.917 ± 0.013 | 0.917 ± 0.013 | 1.073 ± 0.023 | -0.04 ± 0.04 | 1.000 | same PDR, less energy |
| Density, simultaneous | LAQR-E + suppression | LAQR-E | +1.2 ± 0.8 | 0.918 ± 0.006 | 0.903 ± 0.009 | 1.087 ± 0.014 | +0.06 ± 0.05 | 0.512 | same PDR, less energy |
| Density, simultaneous | QLFR+R + suppression | QLFR+R | +0.8 ± 0.8 | 0.925 ± 0.011 | 0.921 ± 0.014 | 1.066 ± 0.014 | -0.03 ± 0.05 | 1.000 | same PDR, less energy |
| Density, simultaneous | QLFR-SR + suppression | QLFR-SR | +0.5 ± 0.6 | 0.909 ± 0.010 | 0.906 ± 0.010 | 1.073 ± 0.028 | +0.03 ± 0.05 | 1.000 | same PDR, less energy |
| 1 source | LAQR-E + suppression | LAQR-E | +0.0 ± 2.8 | 0.925 ± 0.011 | 0.926 ± 0.031 | 1.120 ± 0.032 | +0.18 ± 0.26 | 1.000 | same PDR, less energy |
| 1 source | QLFR+R + suppression | QLFR+R | -0.6 ± 0.7 | 0.960 ± 0.020 | 0.966 ± 0.020 | 1.071 ± 0.033 | +0.08 ± 0.10 | 1.000 | same PDR, less energy |
| 1 source | QLFR-SR + suppression | QLFR-SR | +0.2 ± 0.8 | 0.965 ± 0.022 | 0.963 ± 0.024 | 1.051 ± 0.031 | +0.01 ± 0.16 | 1.000 | same PDR, less energy |
| 2 sources | LAQR-E + suppression | LAQR-E | -1.6 ± 1.6 | 0.906 ± 0.030 | 0.921 ± 0.024 | 1.139 ± 0.061 | -0.01 ± 0.10 | 1.000 | same PDR, less energy |
| 2 sources | QLFR+R + suppression | QLFR+R | +0.8 ± 0.9 | 0.963 ± 0.019 | 0.955 ± 0.019 | 1.038 ± 0.019 | +0.03 ± 0.14 | 1.000 | same PDR, less energy |
| 2 sources | QLFR-SR + suppression | QLFR-SR | +0.1 ± 0.9 | 0.908 ± 0.026 | 0.907 ± 0.023 | 1.137 ± 0.048 | -0.06 ± 0.11 | 1.000 | same PDR, less energy |
| 5 sources | LAQR-E + suppression | LAQR-E | +0.0 ± 1.7 | 0.913 ± 0.021 | 0.913 ± 0.025 | 1.113 ± 0.042 | -0.03 ± 0.06 | 1.000 | same PDR, less energy |
| 5 sources | QLFR+R + suppression | QLFR+R | +0.1 ± 0.8 | 0.921 ± 0.042 | 0.920 ± 0.040 | 1.093 ± 0.070 | -0.07 ± 0.11 | 1.000 | same PDR, less energy |
| 5 sources | QLFR-SR + suppression | QLFR-SR | -0.6 ± 0.8 | 0.908 ± 0.033 | 0.914 ± 0.032 | 1.120 ± 0.055 | -0.03 ± 0.09 | 1.000 | same PDR, less energy |
| 10 sources | LAQR-E + suppression | LAQR-E | +2.1 ± 2.0 | 0.949 ± 0.011 | 0.924 ± 0.017 | 1.036 ± 0.030 | +0.01 ± 0.11 | 1.000 | same PDR, less energy |
| 10 sources | QLFR+R + suppression | QLFR+R | +3.8 ± 1.5 | 0.983 ± 0.004 | 0.939 ± 0.015 | 1.010 ± 0.023 | -0.09 ± 0.10 | 0.023 | **higher PDR**, less energy |
| 10 sources | QLFR-SR + suppression | QLFR-SR | +3.6 ± 1.1 | 0.957 ± 0.014 | 0.916 ± 0.015 | 1.011 ± 0.024 | +0.05 ± 0.12 | 0.004 | **higher PDR**, less energy |
| 1 m/s | LAQR-E + suppression | LAQR-E | +0.0 ± 1.2 | 0.925 ± 0.009 | 0.925 ± 0.008 | 1.118 ± 0.040 | -0.05 ± 0.08 | 1.000 | same PDR, less energy |
| 1 m/s | QLFR+R + suppression | QLFR+R | +0.0 ± 0.7 | 0.968 ± 0.025 | 0.968 ± 0.023 | 1.026 ± 0.042 | -0.08 ± 0.11 | 1.000 | same PDR, less energy |
| 1 m/s | QLFR-SR + suppression | QLFR-SR | -0.2 ± 1.0 | 0.901 ± 0.036 | 0.904 ± 0.033 | 1.143 ± 0.058 | +0.02 ± 0.10 | 1.000 | same PDR, less energy |
| 5 m/s | LAQR-E + suppression | LAQR-E | +2.0 ± 1.2 | 0.915 ± 0.011 | 0.895 ± 0.015 | 1.106 ± 0.033 | +0.03 ± 0.08 | 0.270 | same PDR, less energy |
| 5 m/s | QLFR+R + suppression | QLFR+R | +0.1 ± 1.4 | 0.913 ± 0.022 | 0.913 ± 0.030 | 1.095 ± 0.045 | -0.13 ± 0.07 | 1.000 | same PDR, less energy |
| 5 m/s | QLFR-SR + suppression | QLFR-SR | +0.6 ± 0.7 | 0.903 ± 0.028 | 0.897 ± 0.029 | 1.101 ± 0.048 | -0.14 ± 0.11 | 1.000 | same PDR, less energy |

**Tally (all seed sets):**

| Ours | Against | Comparisons | Higher PDR | Lower PDR | Less energy | More energy |
|---|---|---|---|---|---|---|
| LAQR-E + suppression | LAQR-E | 24 | 2 | 0 | 24 | 0 |
| QLFR+R + suppression | QLFR+R | 24 | 4 | 0 | 18 | 0 |
| QLFR-SR + suppression | QLFR-SR | 24 | 4 | 0 | 21 | 0 |

## B. LAQR-E against the strongest baselines

Holm correction over all 192 delivery comparisons in this family.

### No fading, evaluation seeds 0–9

| Scenario | Ours | Against | ΔPDR (points) | Energy | J/pkt | Lifetime | Δdelay (s) | Holm p | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| Density, spread-out | LAQR-E + suppression | QLFR+R | +3.8 ± 1.0 | 0.837 ± 0.025 | 0.794 ± 0.021 | 1.128 ± 0.045 | +0.23 ± 0.11 | 0.001 | **higher PDR**, less energy |
| Density, spread-out | LAQR-E + suppression | QLFR-SR | +4.6 ± 0.7 | 0.979 ± 0.033 | 0.925 ± 0.028 | 1.028 ± 0.038 | +0.01 ± 0.07 | 0.000 | **higher PDR**, same energy |
| Density, spread-out | LAQR-E + suppression | QLFR+R + suppression | +3.3 ± 1.0 | 0.935 ± 0.035 | 0.889 ± 0.031 | 1.021 ± 0.051 | +0.40 ± 0.12 | 0.003 | **higher PDR**, less energy |
| Density, spread-out | LAQR-E + suppression | QLFR-SR + suppression | +4.3 ± 0.6 | 1.082 ± 0.014 | 1.022 ± 0.010 | 0.952 ± 0.022 | +0.13 ± 0.04 | 0.000 | **higher PDR**, more energy |
| Density, spread-out | LAQR-E | QLFR+R | +2.8 ± 1.0 | 0.926 ± 0.024 | 0.885 ± 0.021 | 1.045 ± 0.050 | +0.36 ± 0.08 | 0.012 | **higher PDR**, less energy |
| Density, spread-out | LAQR-E | QLFR-SR | +3.7 ± 0.5 | 1.083 ± 0.030 | 1.030 ± 0.027 | 0.952 ± 0.028 | +0.13 ± 0.04 | 0.000 | **higher PDR**, more energy |
| Density, spread-out | LAQR-E | QLFR+R + suppression | +2.4 ± 1.0 | 1.034 ± 0.036 | 0.990 ± 0.034 | 0.946 ± 0.054 | +0.53 ± 0.11 | 0.027 | **higher PDR**, same energy |
| Density, spread-out | LAQR-E | QLFR-SR + suppression | +3.3 ± 0.4 | 1.197 ± 0.009 | 1.138 ± 0.007 | 0.881 ± 0.018 | +0.25 ± 0.05 | 0.000 | **higher PDR**, more energy |
| Density, simultaneous | LAQR-E + suppression | QLFR+R | +3.9 ± 1.1 | 0.793 ± 0.018 | 0.754 ± 0.016 | 1.189 ± 0.049 | +0.05 ± 0.10 | 0.002 | **higher PDR**, less energy |
| Density, simultaneous | LAQR-E + suppression | QLFR-SR | +4.3 ± 0.4 | 0.986 ± 0.010 | 0.938 ± 0.008 | 1.014 ± 0.020 | +0.10 ± 0.05 | 0.000 | **higher PDR**, less energy |
| Density, simultaneous | LAQR-E + suppression | QLFR+R + suppression | +2.8 ± 1.1 | 0.869 ± 0.029 | 0.830 ± 0.027 | 1.116 ± 0.043 | +0.17 ± 0.09 | 0.019 | **higher PDR**, less energy |
| Density, simultaneous | LAQR-E + suppression | QLFR-SR + suppression | +3.3 ± 0.6 | 1.076 ± 0.019 | 1.027 ± 0.016 | 0.959 ± 0.017 | +0.12 ± 0.05 | 0.000 | **higher PDR**, more energy |
| Density, simultaneous | LAQR-E | QLFR+R | +2.5 ± 1.2 | 0.858 ± 0.019 | 0.827 ± 0.015 | 1.123 ± 0.045 | +0.10 ± 0.09 | 0.069 | same PDR, less energy |
| Density, simultaneous | LAQR-E | QLFR-SR | +2.9 ± 0.6 | 1.067 ± 0.016 | 1.029 ± 0.013 | 0.957 ± 0.021 | +0.15 ± 0.05 | 0.000 | **higher PDR**, more energy |
| Density, simultaneous | LAQR-E | QLFR+R + suppression | +1.4 ± 1.3 | 0.941 ± 0.033 | 0.911 ± 0.028 | 1.054 ± 0.044 | +0.22 ± 0.09 | 0.774 | same PDR, less energy |
| Density, simultaneous | LAQR-E | QLFR-SR + suppression | +1.9 ± 0.6 | 1.164 ± 0.018 | 1.126 ± 0.013 | 0.905 ± 0.017 | +0.17 ± 0.04 | 0.004 | **higher PDR**, more energy |
| 1 source | LAQR-E + suppression | QLFR+R | +0.0 ± 3.7 | 0.686 ± 0.049 | 0.687 ± 0.058 | 1.374 ± 0.142 | +0.53 ± 0.10 | 1.000 | same PDR, less energy |
| 1 source | LAQR-E + suppression | QLFR-SR | +5.6 ± 2.2 | 0.822 ± 0.036 | 0.774 ± 0.034 | 1.311 ± 0.067 | +0.24 ± 0.07 | 0.023 | **higher PDR**, less energy |
| 1 source | LAQR-E + suppression | QLFR+R + suppression | +0.4 ± 3.9 | 0.684 ± 0.048 | 0.682 ± 0.054 | 1.371 ± 0.153 | +0.50 ± 0.11 | 1.000 | same PDR, less energy |
| 1 source | LAQR-E + suppression | QLFR-SR + suppression | +6.2 ± 2.3 | 0.858 ± 0.027 | 0.803 ± 0.034 | 1.245 ± 0.059 | +0.25 ± 0.07 | 0.014 | **higher PDR**, less energy |
| 1 source | LAQR-E | QLFR+R | +0.4 ± 3.0 | 0.711 ± 0.045 | 0.709 ± 0.054 | 1.275 ± 0.131 | +0.42 ± 0.08 | 1.000 | same PDR, less energy |
| 1 source | LAQR-E | QLFR-SR | +6.0 ± 1.9 | 0.853 ± 0.035 | 0.800 ± 0.036 | 1.216 ± 0.059 | +0.14 ± 0.04 | 0.005 | **higher PDR**, less energy |
| 1 source | LAQR-E | QLFR+R + suppression | +0.8 ± 3.2 | 0.709 ± 0.043 | 0.703 ± 0.051 | 1.271 ± 0.137 | +0.40 ± 0.09 | 1.000 | same PDR, less energy |
| 1 source | LAQR-E | QLFR-SR + suppression | +6.6 ± 1.8 | 0.890 ± 0.030 | 0.830 ± 0.037 | 1.156 ± 0.057 | +0.15 ± 0.07 | 0.002 | **higher PDR**, less energy |
| 2 sources | LAQR-E + suppression | QLFR+R | +4.8 ± 2.3 | 0.826 ± 0.064 | 0.787 ± 0.070 | 1.088 ± 0.129 | +0.52 ± 0.09 | 0.063 | same PDR, less energy |
| 2 sources | LAQR-E + suppression | QLFR-SR | +7.5 ± 1.1 | 0.878 ± 0.042 | 0.811 ± 0.033 | 1.186 ± 0.062 | +0.10 ± 0.09 | 0.000 | **higher PDR**, less energy |
| 2 sources | LAQR-E + suppression | QLFR+R + suppression | +4.3 ± 2.1 | 0.836 ± 0.061 | 0.801 ± 0.071 | 1.067 ± 0.128 | +0.46 ± 0.11 | 0.075 | same PDR, less energy |
| 2 sources | LAQR-E + suppression | QLFR-SR + suppression | +7.7 ± 1.1 | 0.923 ± 0.038 | 0.850 ± 0.032 | 1.121 ± 0.070 | +0.14 ± 0.08 | 0.000 | **higher PDR**, less energy |
| 2 sources | LAQR-E | QLFR+R | +4.7 ± 2.2 | 0.910 ± 0.072 | 0.868 ± 0.081 | 0.963 ± 0.115 | +0.49 ± 0.11 | 0.067 | same PDR, less energy |
| 2 sources | LAQR-E | QLFR-SR | +7.4 ± 1.0 | 0.967 ± 0.040 | 0.893 ± 0.037 | 1.050 ± 0.054 | +0.06 ± 0.06 | 0.000 | **higher PDR**, same energy |
| 2 sources | LAQR-E | QLFR+R + suppression | +4.2 ± 2.1 | 0.920 ± 0.069 | 0.883 ± 0.082 | 0.946 ± 0.119 | +0.43 ± 0.10 | 0.074 | same PDR, less energy |
| 2 sources | LAQR-E | QLFR-SR + suppression | +7.6 ± 0.7 | 1.016 ± 0.040 | 0.937 ± 0.040 | 0.991 ± 0.043 | +0.11 ± 0.10 | 0.000 | **higher PDR**, same energy |
| 5 sources | LAQR-E + suppression | QLFR+R | +5.8 ± 0.9 | 0.853 ± 0.047 | 0.802 ± 0.044 | 1.058 ± 0.062 | +0.27 ± 0.20 | 0.000 | **higher PDR**, less energy |
| 5 sources | LAQR-E + suppression | QLFR-SR | +6.3 ± 1.0 | 1.027 ± 0.046 | 0.960 ± 0.047 | 0.976 ± 0.047 | +0.06 ± 0.14 | 0.000 | **higher PDR**, same energy |
| 5 sources | LAQR-E + suppression | QLFR+R + suppression | +6.1 ± 0.7 | 0.972 ± 0.093 | 0.911 ± 0.089 | 0.924 ± 0.085 | +0.44 ± 0.25 | 0.000 | **higher PDR**, same energy |
| 5 sources | LAQR-E + suppression | QLFR-SR + suppression | +6.5 ± 1.3 | 1.122 ± 0.039 | 1.047 ± 0.038 | 0.913 ± 0.030 | +0.18 ± 0.09 | 0.000 | **higher PDR**, more energy |
| 5 sources | LAQR-E | QLFR+R | +5.2 ± 1.3 | 0.941 ± 0.048 | 0.889 ± 0.041 | 0.975 ± 0.071 | +0.47 ± 0.19 | 0.001 | **higher PDR**, less energy |
| 5 sources | LAQR-E | QLFR-SR | +5.7 ± 1.3 | 1.133 ± 0.053 | 1.066 ± 0.057 | 0.898 ± 0.049 | +0.27 ± 0.09 | 0.000 | **higher PDR**, more energy |
| 5 sources | LAQR-E | QLFR+R + suppression | +5.6 ± 1.1 | 1.070 ± 0.089 | 1.008 ± 0.083 | 0.851 ± 0.085 | +0.65 ± 0.19 | 0.000 | **higher PDR**, same energy |
| 5 sources | LAQR-E | QLFR-SR + suppression | +5.9 ± 0.9 | 1.238 ± 0.037 | 1.161 ± 0.027 | 0.840 ± 0.036 | +0.38 ± 0.09 | 0.000 | **higher PDR**, more energy |
| 10 sources | LAQR-E + suppression | QLFR+R | +5.5 ± 1.3 | 0.840 ± 0.013 | 0.785 ± 0.018 | 1.068 ± 0.057 | -0.22 ± 0.19 | 0.001 | **higher PDR**, less energy |
| 10 sources | LAQR-E + suppression | QLFR-SR | +2.9 ± 1.8 | 0.969 ± 0.014 | 0.935 ± 0.021 | 1.027 ± 0.032 | -0.14 ± 0.14 | 0.224 | same PDR, less energy |
| 10 sources | LAQR-E + suppression | QLFR+R + suppression | +2.7 ± 1.7 | 0.839 ± 0.011 | 0.812 ± 0.021 | 1.077 ± 0.056 | -0.10 ± 0.09 | 0.271 | same PDR, less energy |
| 10 sources | LAQR-E + suppression | QLFR-SR + suppression | -1.3 ± 1.2 | 0.990 ± 0.022 | 1.006 ± 0.028 | 1.025 ± 0.032 | -0.03 ± 0.14 | 0.774 | same PDR, same energy |
| 10 sources | LAQR-E | QLFR+R | +2.2 ± 0.7 | 0.858 ± 0.017 | 0.834 ± 0.018 | 1.061 ± 0.064 | -0.10 ± 0.20 | 0.006 | **higher PDR**, less energy |
| 10 sources | LAQR-E | QLFR-SR | -0.3 ± 2.1 | 0.989 ± 0.018 | 0.993 ± 0.024 | 1.020 ± 0.036 | -0.03 ± 0.09 | 1.000 | same PDR, same energy |
| 10 sources | LAQR-E | QLFR+R + suppression | -0.5 ± 1.7 | 0.857 ± 0.016 | 0.863 ± 0.022 | 1.070 ± 0.061 | +0.02 ± 0.10 | 1.000 | same PDR, less energy |
| 10 sources | LAQR-E | QLFR-SR + suppression | -4.6 ± 1.6 | 1.011 ± 0.025 | 1.068 ± 0.023 | 1.018 ± 0.040 | +0.08 ± 0.11 | 0.012 | **lower PDR**, same energy |
| 1 m/s | LAQR-E + suppression | QLFR+R | +7.0 ± 0.7 | 0.927 ± 0.085 | 0.860 ± 0.079 | 0.933 ± 0.081 | +0.02 ± 0.18 | 0.000 | **higher PDR**, same energy |
| 1 m/s | LAQR-E + suppression | QLFR-SR | +7.3 ± 0.9 | 1.148 ± 0.069 | 1.063 ± 0.065 | 0.847 ± 0.057 | +0.21 ± 0.07 | 0.000 | **higher PDR**, more energy |
| 1 m/s | LAQR-E + suppression | QLFR+R + suppression | +6.7 ± 0.9 | 1.058 ± 0.127 | 0.985 ± 0.119 | 0.811 ± 0.102 | +0.20 ± 0.21 | 0.000 | **higher PDR**, same energy |
| 1 m/s | LAQR-E + suppression | QLFR-SR + suppression | +7.5 ± 0.8 | 1.339 ± 0.099 | 1.236 ± 0.090 | 0.720 ± 0.055 | +0.34 ± 0.05 | 0.000 | **higher PDR**, more energy |
| 1 m/s | LAQR-E | QLFR+R | +7.9 ± 0.7 | 1.015 ± 0.091 | 0.933 ± 0.080 | 0.863 ± 0.070 | +0.12 ± 0.19 | 0.000 | **higher PDR**, same energy |
| 1 m/s | LAQR-E | QLFR-SR | +8.2 ± 1.1 | 1.259 ± 0.087 | 1.155 ± 0.080 | 0.784 ± 0.051 | +0.32 ± 0.11 | 0.000 | **higher PDR**, more energy |
| 1 m/s | LAQR-E | QLFR+R + suppression | +7.6 ± 0.8 | 1.159 ± 0.141 | 1.069 ± 0.129 | 0.750 ± 0.093 | +0.30 ± 0.23 | 0.000 | **higher PDR**, more energy |
| 1 m/s | LAQR-E | QLFR-SR + suppression | +8.4 ± 0.8 | 1.467 ± 0.111 | 1.341 ± 0.094 | 0.666 ± 0.049 | +0.44 ± 0.09 | 0.000 | **higher PDR**, more energy |
| 5 m/s | LAQR-E + suppression | QLFR+R | +4.4 ± 1.1 | 0.854 ± 0.051 | 0.814 ± 0.045 | 1.126 ± 0.067 | +0.54 ± 0.22 | 0.001 | **higher PDR**, less energy |
| 5 m/s | LAQR-E + suppression | QLFR-SR | +4.6 ± 0.9 | 0.974 ± 0.052 | 0.927 ± 0.050 | 1.021 ± 0.066 | +0.12 ± 0.18 | 0.000 | **higher PDR**, same energy |
| 5 m/s | LAQR-E + suppression | QLFR+R + suppression | +4.5 ± 1.0 | 0.989 ± 0.074 | 0.942 ± 0.075 | 0.959 ± 0.078 | +0.85 ± 0.21 | 0.000 | **higher PDR**, same energy |
| 5 m/s | LAQR-E + suppression | QLFR-SR + suppression | +4.8 ± 1.3 | 1.061 ± 0.041 | 1.007 ± 0.044 | 0.958 ± 0.058 | +0.21 ± 0.12 | 0.002 | **higher PDR**, more energy |
| 5 m/s | LAQR-E | QLFR+R | +3.5 ± 1.1 | 0.935 ± 0.055 | 0.900 ± 0.056 | 1.035 ± 0.068 | +0.63 ± 0.20 | 0.004 | **higher PDR**, less energy |
| 5 m/s | LAQR-E | QLFR-SR | +3.7 ± 1.3 | 1.066 ± 0.050 | 1.025 ± 0.052 | 0.936 ± 0.041 | +0.20 ± 0.18 | 0.009 | **higher PDR**, more energy |
| 5 m/s | LAQR-E | QLFR+R + suppression | +3.6 ± 1.1 | 1.083 ± 0.086 | 1.042 ± 0.087 | 0.883 ± 0.083 | +0.94 ± 0.22 | 0.005 | **higher PDR**, same energy |
| 5 m/s | LAQR-E | QLFR-SR + suppression | +4.0 ± 0.9 | 1.162 ± 0.050 | 1.113 ± 0.047 | 0.879 ± 0.045 | +0.30 ± 0.12 | 0.000 | **higher PDR**, more energy |

### No fading, fresh seeds 200–209

| Scenario | Ours | Against | ΔPDR (points) | Energy | J/pkt | Lifetime | Δdelay (s) | Holm p | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| Density, spread-out | LAQR-E + suppression | QLFR+R | +4.3 ± 0.6 | 0.848 ± 0.031 | 0.805 ± 0.027 | 1.083 ± 0.039 | +0.27 ± 0.07 | 0.000 | **higher PDR**, less energy |
| Density, spread-out | LAQR-E + suppression | QLFR-SR | +4.6 ± 0.4 | 1.009 ± 0.017 | 0.952 ± 0.015 | 0.998 ± 0.015 | +0.06 ± 0.04 | 0.000 | **higher PDR**, same energy |
| Density, spread-out | LAQR-E + suppression | QLFR+R + suppression | +3.7 ± 0.6 | 0.951 ± 0.038 | 0.902 ± 0.035 | 0.984 ± 0.037 | +0.43 ± 0.08 | 0.000 | **higher PDR**, less energy |
| Density, spread-out | LAQR-E + suppression | QLFR-SR + suppression | +4.2 ± 0.8 | 1.096 ± 0.025 | 1.034 ± 0.021 | 0.934 ± 0.016 | +0.15 ± 0.06 | 0.000 | **higher PDR**, more energy |
| Density, spread-out | LAQR-E | QLFR+R | +3.3 ± 0.8 | 0.938 ± 0.037 | 0.897 ± 0.035 | 1.002 ± 0.038 | +0.39 ± 0.10 | 0.001 | **higher PDR**, less energy |
| Density, spread-out | LAQR-E | QLFR-SR | +3.6 ± 0.6 | 1.116 ± 0.014 | 1.061 ± 0.016 | 0.923 ± 0.019 | +0.18 ± 0.05 | 0.000 | **higher PDR**, more energy |
| Density, spread-out | LAQR-E | QLFR+R + suppression | +2.7 ± 0.5 | 1.052 ± 0.047 | 1.006 ± 0.045 | 0.911 ± 0.033 | +0.56 ± 0.10 | 0.000 | **higher PDR**, more energy |
| Density, spread-out | LAQR-E | QLFR-SR + suppression | +3.2 ± 0.6 | 1.212 ± 0.021 | 1.152 ± 0.014 | 0.864 ± 0.020 | +0.27 ± 0.06 | 0.000 | **higher PDR**, more energy |
| Density, simultaneous | LAQR-E + suppression | QLFR+R | +4.9 ± 0.9 | 0.799 ± 0.025 | 0.758 ± 0.026 | 1.143 ± 0.035 | +0.08 ± 0.09 | 0.000 | **higher PDR**, less energy |
| Density, simultaneous | LAQR-E + suppression | QLFR-SR | +4.2 ± 1.0 | 0.974 ± 0.027 | 0.924 ± 0.022 | 1.030 ± 0.030 | +0.06 ± 0.04 | 0.001 | **higher PDR**, same energy |
| Density, simultaneous | LAQR-E + suppression | QLFR+R + suppression | +3.4 ± 0.8 | 0.864 ± 0.025 | 0.825 ± 0.027 | 1.085 ± 0.028 | +0.17 ± 0.10 | 0.001 | **higher PDR**, less energy |
| Density, simultaneous | LAQR-E + suppression | QLFR-SR + suppression | +3.5 ± 0.7 | 1.073 ± 0.024 | 1.021 ± 0.017 | 0.952 ± 0.014 | +0.12 ± 0.05 | 0.000 | **higher PDR**, more energy |
| Density, simultaneous | LAQR-E | QLFR+R | +3.5 ± 0.6 | 0.870 ± 0.029 | 0.833 ± 0.027 | 1.076 ± 0.033 | +0.15 ± 0.09 | 0.000 | **higher PDR**, less energy |
| Density, simultaneous | LAQR-E | QLFR-SR | +2.7 ± 0.8 | 1.060 ± 0.030 | 1.015 ± 0.022 | 0.970 ± 0.032 | +0.13 ± 0.05 | 0.004 | **higher PDR**, more energy |
| Density, simultaneous | LAQR-E | QLFR+R + suppression | +2.0 ± 0.6 | 0.941 ± 0.030 | 0.907 ± 0.027 | 1.022 ± 0.029 | +0.24 ± 0.12 | 0.005 | **higher PDR**, less energy |
| Density, simultaneous | LAQR-E | QLFR-SR + suppression | +2.0 ± 0.8 | 1.167 ± 0.026 | 1.122 ± 0.018 | 0.896 ± 0.018 | +0.19 ± 0.07 | 0.021 | **higher PDR**, more energy |
| 1 source | LAQR-E + suppression | QLFR+R | +3.4 ± 2.4 | 0.674 ± 0.051 | 0.651 ± 0.055 | 1.396 ± 0.146 | +0.49 ± 0.05 | 0.430 | same PDR, less energy |
| 1 source | LAQR-E + suppression | QLFR-SR | +7.6 ± 2.2 | 0.812 ± 0.025 | 0.749 ± 0.028 | 1.310 ± 0.058 | +0.21 ± 0.08 | 0.003 | **higher PDR**, less energy |
| 1 source | LAQR-E + suppression | QLFR+R + suppression | +3.8 ± 2.4 | 0.680 ± 0.039 | 0.653 ± 0.041 | 1.361 ± 0.118 | +0.49 ± 0.06 | 0.248 | same PDR, less energy |
| 1 source | LAQR-E + suppression | QLFR-SR + suppression | +7.4 ± 1.9 | 0.848 ± 0.037 | 0.783 ± 0.032 | 1.249 ± 0.076 | +0.19 ± 0.07 | 0.001 | **higher PDR**, less energy |
| 1 source | LAQR-E | QLFR+R | +3.2 ± 2.5 | 0.705 ± 0.055 | 0.683 ± 0.059 | 1.304 ± 0.152 | +0.41 ± 0.05 | 0.613 | same PDR, less energy |
| 1 source | LAQR-E | QLFR-SR | +7.4 ± 1.9 | 0.850 ± 0.038 | 0.786 ± 0.033 | 1.223 ± 0.058 | +0.13 ± 0.05 | 0.001 | **higher PDR**, less energy |
| 1 source | LAQR-E | QLFR+R + suppression | +3.6 ± 2.5 | 0.712 ± 0.044 | 0.685 ± 0.045 | 1.270 ± 0.118 | +0.41 ± 0.05 | 0.390 | same PDR, less energy |
| 1 source | LAQR-E | QLFR-SR + suppression | +7.2 ± 1.9 | 0.888 ± 0.049 | 0.822 ± 0.042 | 1.165 ± 0.069 | +0.11 ± 0.04 | 0.002 | **higher PDR**, less energy |
| 2 sources | LAQR-E + suppression | QLFR+R | +5.3 ± 2.5 | 0.839 ± 0.077 | 0.795 ± 0.085 | 1.074 ± 0.118 | +0.57 ± 0.06 | 0.064 | same PDR, less energy |
| 2 sources | LAQR-E + suppression | QLFR-SR | +8.5 ± 1.1 | 0.907 ± 0.027 | 0.828 ± 0.031 | 1.118 ± 0.053 | +0.11 ± 0.05 | 0.000 | **higher PDR**, less energy |
| 2 sources | LAQR-E + suppression | QLFR+R + suppression | +4.7 ± 2.3 | 0.871 ± 0.070 | 0.831 ± 0.080 | 1.009 ± 0.117 | +0.52 ± 0.11 | 0.069 | same PDR, less energy |
| 2 sources | LAQR-E + suppression | QLFR-SR + suppression | +8.1 ± 1.4 | 0.925 ± 0.033 | 0.848 ± 0.036 | 1.090 ± 0.064 | +0.06 ± 0.06 | 0.000 | **higher PDR**, less energy |
| 2 sources | LAQR-E | QLFR+R | +5.2 ± 2.2 | 0.908 ± 0.064 | 0.861 ± 0.074 | 0.960 ± 0.095 | +0.55 ± 0.05 | 0.037 | **higher PDR**, less energy |
| 2 sources | LAQR-E | QLFR-SR | +8.4 ± 1.0 | 0.984 ± 0.024 | 0.899 ± 0.028 | 1.002 ± 0.051 | +0.09 ± 0.05 | 0.000 | **higher PDR**, same energy |
| 2 sources | LAQR-E | QLFR+R + suppression | +4.6 ± 2.2 | 0.944 ± 0.065 | 0.901 ± 0.077 | 0.903 ± 0.097 | +0.51 ± 0.08 | 0.071 | same PDR, same energy |
| 2 sources | LAQR-E | QLFR-SR + suppression | +8.0 ± 1.3 | 1.003 ± 0.036 | 0.921 ± 0.035 | 0.976 ± 0.057 | +0.04 ± 0.05 | 0.000 | **higher PDR**, same energy |
| 5 sources | LAQR-E + suppression | QLFR+R | +6.2 ± 1.1 | 0.839 ± 0.041 | 0.785 ± 0.040 | 1.110 ± 0.072 | +0.16 ± 0.18 | 0.000 | **higher PDR**, less energy |
| 5 sources | LAQR-E + suppression | QLFR-SR | +6.7 ± 1.4 | 1.044 ± 0.042 | 0.971 ± 0.040 | 0.951 ± 0.050 | +0.12 ± 0.08 | 0.000 | **higher PDR**, more energy |
| 5 sources | LAQR-E + suppression | QLFR+R + suppression | +6.1 ± 0.8 | 0.977 ± 0.074 | 0.916 ± 0.071 | 0.934 ± 0.083 | +0.44 ± 0.20 | 0.000 | **higher PDR**, same energy |
| 5 sources | LAQR-E + suppression | QLFR-SR + suppression | +6.4 ± 1.0 | 1.127 ± 0.034 | 1.051 ± 0.030 | 0.886 ± 0.035 | +0.20 ± 0.14 | 0.000 | **higher PDR**, more energy |
| 5 sources | LAQR-E | QLFR+R | +4.6 ± 0.8 | 0.919 ± 0.051 | 0.875 ± 0.048 | 1.019 ± 0.066 | +0.30 ± 0.17 | 0.000 | **higher PDR**, less energy |
| 5 sources | LAQR-E | QLFR-SR | +5.1 ± 1.1 | 1.144 ± 0.056 | 1.082 ± 0.049 | 0.872 ± 0.046 | +0.26 ± 0.07 | 0.000 | **higher PDR**, more energy |
| 5 sources | LAQR-E | QLFR+R + suppression | +4.5 ± 0.7 | 1.071 ± 0.081 | 1.020 ± 0.077 | 0.857 ± 0.075 | +0.58 ± 0.18 | 0.000 | **higher PDR**, same energy |
| 5 sources | LAQR-E | QLFR-SR + suppression | +4.8 ± 0.7 | 1.234 ± 0.032 | 1.171 ± 0.032 | 0.813 ± 0.035 | +0.34 ± 0.10 | 0.000 | **higher PDR**, more energy |
| 10 sources | LAQR-E + suppression | QLFR+R | +8.0 ± 2.1 | 0.856 ± 0.016 | 0.776 ± 0.029 | 1.034 ± 0.041 | -0.06 ± 0.13 | 0.001 | **higher PDR**, less energy |
| 10 sources | LAQR-E + suppression | QLFR-SR | +4.3 ± 1.5 | 0.967 ± 0.016 | 0.918 ± 0.015 | 1.032 ± 0.041 | -0.12 ± 0.13 | 0.009 | **higher PDR**, less energy |
| 10 sources | LAQR-E + suppression | QLFR+R + suppression | +3.5 ± 1.5 | 0.854 ± 0.014 | 0.819 ± 0.022 | 1.050 ± 0.036 | -0.08 ± 0.18 | 0.042 | **higher PDR**, less energy |
| 10 sources | LAQR-E + suppression | QLFR-SR + suppression | +0.3 ± 1.1 | 0.985 ± 0.016 | 0.982 ± 0.018 | 1.042 ± 0.027 | -0.04 ± 0.12 | 1.000 | same PDR, same energy |
| 10 sources | LAQR-E | QLFR+R | +3.2 ± 2.1 | 0.876 ± 0.017 | 0.842 ± 0.034 | 1.041 ± 0.036 | +0.03 ± 0.13 | 0.324 | same PDR, less energy |
| 10 sources | LAQR-E | QLFR-SR | -0.6 ± 1.5 | 0.990 ± 0.017 | 0.997 ± 0.022 | 1.039 ± 0.026 | -0.03 ± 0.12 | 1.000 | same PDR, same energy |
| 10 sources | LAQR-E | QLFR+R + suppression | -1.4 ± 1.5 | 0.874 ± 0.016 | 0.890 ± 0.028 | 1.058 ± 0.041 | +0.00 ± 0.21 | 1.000 | same PDR, less energy |
| 10 sources | LAQR-E | QLFR-SR + suppression | -4.5 ± 1.2 | 1.009 ± 0.014 | 1.066 ± 0.020 | 1.050 ± 0.036 | +0.05 ± 0.12 | 0.002 | **lower PDR**, same energy |
| 1 m/s | LAQR-E + suppression | QLFR+R | +8.0 ± 0.5 | 0.921 ± 0.077 | 0.846 ± 0.072 | 0.963 ± 0.103 | +0.00 ± 0.22 | 0.000 | **higher PDR**, less energy |
| 1 m/s | LAQR-E + suppression | QLFR-SR | +8.7 ± 0.7 | 1.210 ± 0.078 | 1.103 ± 0.069 | 0.821 ± 0.045 | +0.28 ± 0.13 | 0.000 | **higher PDR**, more energy |
| 1 m/s | LAQR-E + suppression | QLFR+R + suppression | +8.0 ± 0.8 | 1.071 ± 0.077 | 0.983 ± 0.066 | 0.808 ± 0.082 | +0.25 ± 0.18 | 0.000 | **higher PDR**, same energy |
| 1 m/s | LAQR-E + suppression | QLFR-SR + suppression | +8.0 ± 0.8 | 1.297 ± 0.051 | 1.191 ± 0.044 | 0.764 ± 0.031 | +0.31 ± 0.10 | 0.000 | **higher PDR**, more energy |
| 1 m/s | LAQR-E | QLFR+R | +7.0 ± 0.5 | 1.004 ± 0.079 | 0.932 ± 0.075 | 0.872 ± 0.097 | +0.12 ± 0.21 | 0.000 | **higher PDR**, same energy |
| 1 m/s | LAQR-E | QLFR-SR | +7.8 ± 0.8 | 1.319 ± 0.070 | 1.214 ± 0.063 | 0.744 ± 0.051 | +0.40 ± 0.10 | 0.000 | **higher PDR**, more energy |
| 1 m/s | LAQR-E | QLFR+R + suppression | +7.1 ± 0.5 | 1.169 ± 0.085 | 1.084 ± 0.077 | 0.731 ± 0.073 | +0.36 ± 0.16 | 0.000 | **higher PDR**, more energy |
| 1 m/s | LAQR-E | QLFR-SR + suppression | +7.0 ± 0.5 | 1.414 ± 0.050 | 1.312 ± 0.045 | 0.692 ± 0.034 | +0.43 ± 0.11 | 0.000 | **higher PDR**, more energy |
| 5 m/s | LAQR-E + suppression | QLFR+R | +3.3 ± 1.4 | 0.843 ± 0.045 | 0.813 ± 0.036 | 1.138 ± 0.089 | +0.55 ± 0.20 | 0.029 | **higher PDR**, less energy |
| 5 m/s | LAQR-E + suppression | QLFR-SR | +4.0 ± 1.8 | 0.953 ± 0.044 | 0.911 ± 0.036 | 1.076 ± 0.067 | -0.00 ± 0.12 | 0.054 | same PDR, less energy |
| 5 m/s | LAQR-E + suppression | QLFR+R + suppression | +3.4 ± 1.4 | 0.935 ± 0.058 | 0.900 ± 0.048 | 1.037 ± 0.090 | +0.75 ± 0.13 | 0.027 | **higher PDR**, less energy |
| 5 m/s | LAQR-E + suppression | QLFR-SR + suppression | +3.6 ± 1.7 | 1.031 ± 0.025 | 0.992 ± 0.027 | 1.017 ± 0.033 | +0.16 ± 0.12 | 0.069 | same PDR, more energy |
| 5 m/s | LAQR-E | QLFR+R | +2.1 ± 1.3 | 0.919 ± 0.043 | 0.899 ± 0.048 | 1.041 ± 0.071 | +0.69 ± 0.19 | 0.223 | same PDR, less energy |
| 5 m/s | LAQR-E | QLFR-SR | +2.8 ± 0.8 | 1.038 ± 0.036 | 1.006 ± 0.036 | 0.985 ± 0.053 | +0.13 ± 0.09 | 0.003 | **higher PDR**, more energy |
| 5 m/s | LAQR-E | QLFR+R + suppression | +2.2 ± 1.2 | 1.017 ± 0.051 | 0.994 ± 0.054 | 0.948 ± 0.073 | +0.88 ± 0.14 | 0.148 | same PDR, same energy |
| 5 m/s | LAQR-E | QLFR-SR + suppression | +2.4 ± 1.2 | 1.123 ± 0.029 | 1.095 ± 0.025 | 0.932 ± 0.042 | +0.29 ± 0.12 | 0.091 | same PDR, more energy |

### Rician K = 5, seeds 0–9

| Scenario | Ours | Against | ΔPDR (points) | Energy | J/pkt | Lifetime | Δdelay (s) | Holm p | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| Density, spread-out | LAQR-E + suppression | QLFR+R | +2.7 ± 0.9 | 0.700 ± 0.008 | 0.686 ± 0.009 | 1.304 ± 0.052 | +0.19 ± 0.06 | 0.011 | **higher PDR**, less energy |
| Density, spread-out | LAQR-E + suppression | QLFR-SR | +1.4 ± 0.6 | 0.910 ± 0.008 | 0.897 ± 0.011 | 1.120 ± 0.021 | +0.11 ± 0.06 | 0.032 | **higher PDR**, less energy |
| Density, spread-out | LAQR-E + suppression | QLFR+R + suppression | +2.1 ± 0.6 | 0.762 ± 0.011 | 0.749 ± 0.012 | 1.212 ± 0.044 | +0.26 ± 0.08 | 0.002 | **higher PDR**, less energy |
| Density, spread-out | LAQR-E + suppression | QLFR-SR + suppression | +1.0 ± 0.5 | 0.993 ± 0.011 | 0.978 ± 0.011 | 1.044 ± 0.017 | +0.15 ± 0.06 | 0.099 | same PDR, same energy |
| Density, spread-out | LAQR-E | QLFR+R | +2.3 ± 0.8 | 0.771 ± 0.010 | 0.759 ± 0.009 | 1.187 ± 0.043 | +0.19 ± 0.08 | 0.015 | **higher PDR**, less energy |
| Density, spread-out | LAQR-E | QLFR-SR | +1.0 ± 0.5 | 1.003 ± 0.013 | 0.992 ± 0.016 | 1.020 ± 0.029 | +0.12 ± 0.05 | 0.054 | same PDR, same energy |
| Density, spread-out | LAQR-E | QLFR+R + suppression | +1.7 ± 0.7 | 0.839 ± 0.013 | 0.828 ± 0.015 | 1.103 ± 0.042 | +0.27 ± 0.08 | 0.029 | **higher PDR**, less energy |
| Density, spread-out | LAQR-E | QLFR-SR + suppression | +0.7 ± 0.6 | 1.093 ± 0.008 | 1.082 ± 0.010 | 0.950 ± 0.017 | +0.15 ± 0.07 | 1.000 | same PDR, more energy |
| Density, simultaneous | LAQR-E + suppression | QLFR+R | +2.6 ± 1.2 | 0.682 ± 0.012 | 0.671 ± 0.014 | 1.334 ± 0.055 | +0.14 ± 0.06 | 0.054 | same PDR, less energy |
| Density, simultaneous | LAQR-E + suppression | QLFR-SR | +1.0 ± 0.5 | 0.887 ± 0.014 | 0.876 ± 0.016 | 1.148 ± 0.038 | +0.14 ± 0.04 | 0.120 | same PDR, less energy |
| Density, simultaneous | LAQR-E + suppression | QLFR+R + suppression | +1.9 ± 1.5 | 0.737 ± 0.014 | 0.729 ± 0.013 | 1.252 ± 0.042 | +0.16 ± 0.06 | 0.621 | same PDR, less energy |
| Density, simultaneous | LAQR-E + suppression | QLFR-SR + suppression | +0.5 ± 0.8 | 0.975 ± 0.011 | 0.967 ± 0.012 | 1.070 ± 0.020 | +0.11 ± 0.04 | 1.000 | same PDR, less energy |
| Density, simultaneous | LAQR-E | QLFR+R | +1.5 ± 1.1 | 0.742 ± 0.013 | 0.743 ± 0.013 | 1.228 ± 0.047 | +0.08 ± 0.08 | 0.505 | same PDR, less energy |
| Density, simultaneous | LAQR-E | QLFR-SR | -0.2 ± 0.8 | 0.966 ± 0.015 | 0.970 ± 0.018 | 1.057 ± 0.034 | +0.08 ± 0.05 | 1.000 | same PDR, less energy |
| Density, simultaneous | LAQR-E | QLFR+R + suppression | +0.7 ± 1.5 | 0.802 ± 0.014 | 0.807 ± 0.016 | 1.152 ± 0.035 | +0.10 ± 0.08 | 1.000 | same PDR, less energy |
| Density, simultaneous | LAQR-E | QLFR-SR + suppression | -0.7 ± 0.7 | 1.062 ± 0.010 | 1.070 ± 0.012 | 0.985 ± 0.018 | +0.05 ± 0.04 | 1.000 | same PDR, more energy |
| 1 source | LAQR-E + suppression | QLFR+R | +3.6 ± 2.9 | 0.608 ± 0.021 | 0.585 ± 0.024 | 1.601 ± 0.103 | +0.71 ± 0.17 | 0.637 | same PDR, less energy |
| 1 source | LAQR-E + suppression | QLFR-SR | +4.4 ± 3.1 | 0.877 ± 0.031 | 0.837 ± 0.039 | 1.176 ± 0.054 | +0.51 ± 0.22 | 0.390 | same PDR, less energy |
| 1 source | LAQR-E + suppression | QLFR+R + suppression | +4.2 ± 2.8 | 0.634 ± 0.025 | 0.606 ± 0.025 | 1.495 ± 0.079 | +0.63 ± 0.19 | 0.337 | same PDR, less energy |
| 1 source | LAQR-E + suppression | QLFR-SR + suppression | +4.2 ± 3.5 | 0.909 ± 0.023 | 0.870 ± 0.032 | 1.119 ± 0.034 | +0.50 ± 0.24 | 0.664 | same PDR, less energy |
| 1 source | LAQR-E | QLFR+R | +3.6 ± 1.8 | 0.657 ± 0.021 | 0.632 ± 0.024 | 1.431 ± 0.093 | +0.53 ± 0.15 | 0.071 | same PDR, less energy |
| 1 source | LAQR-E | QLFR-SR | +4.4 ± 1.8 | 0.949 ± 0.029 | 0.904 ± 0.030 | 1.050 ± 0.046 | +0.33 ± 0.11 | 0.024 | **higher PDR**, less energy |
| 1 source | LAQR-E | QLFR+R + suppression | +4.2 ± 1.4 | 0.685 ± 0.024 | 0.655 ± 0.028 | 1.335 ± 0.060 | +0.44 ± 0.16 | 0.008 | **higher PDR**, less energy |
| 1 source | LAQR-E | QLFR-SR + suppression | +4.2 ± 2.2 | 0.983 ± 0.018 | 0.940 ± 0.029 | 0.999 ± 0.021 | +0.32 ± 0.21 | 0.097 | same PDR, same energy |
| 2 sources | LAQR-E + suppression | QLFR+R | +5.8 ± 1.2 | 0.658 ± 0.021 | 0.618 ± 0.024 | 1.469 ± 0.056 | +0.49 ± 0.11 | 0.000 | **higher PDR**, less energy |
| 2 sources | LAQR-E + suppression | QLFR-SR | +5.1 ± 1.4 | 0.898 ± 0.024 | 0.850 ± 0.020 | 1.170 ± 0.031 | +0.25 ± 0.07 | 0.002 | **higher PDR**, less energy |
| 2 sources | LAQR-E + suppression | QLFR+R + suppression | +5.0 ± 1.5 | 0.684 ± 0.022 | 0.648 ± 0.022 | 1.416 ± 0.050 | +0.46 ± 0.10 | 0.004 | **higher PDR**, less energy |
| 2 sources | LAQR-E + suppression | QLFR-SR + suppression | +5.0 ± 1.3 | 0.990 ± 0.036 | 0.938 ± 0.035 | 1.033 ± 0.057 | +0.30 ± 0.10 | 0.001 | **higher PDR**, same energy |
| 2 sources | LAQR-E | QLFR+R | +7.4 ± 1.6 | 0.727 ± 0.026 | 0.671 ± 0.024 | 1.296 ± 0.079 | +0.50 ± 0.17 | 0.000 | **higher PDR**, less energy |
| 2 sources | LAQR-E | QLFR-SR | +6.7 ± 1.4 | 0.991 ± 0.024 | 0.922 ± 0.012 | 1.032 ± 0.055 | +0.26 ± 0.13 | 0.000 | **higher PDR**, same energy |
| 2 sources | LAQR-E | QLFR+R + suppression | +6.6 ± 1.8 | 0.755 ± 0.032 | 0.703 ± 0.025 | 1.249 ± 0.076 | +0.47 ± 0.15 | 0.002 | **higher PDR**, less energy |
| 2 sources | LAQR-E | QLFR-SR + suppression | +6.6 ± 1.5 | 1.093 ± 0.034 | 1.018 ± 0.027 | 0.909 ± 0.048 | +0.31 ± 0.13 | 0.001 | **higher PDR**, more energy |
| 5 sources | LAQR-E + suppression | QLFR+R | +2.3 ± 1.1 | 0.711 ± 0.022 | 0.693 ± 0.018 | 1.341 ± 0.084 | +0.18 ± 0.11 | 0.068 | same PDR, less energy |
| 5 sources | LAQR-E + suppression | QLFR-SR | +2.1 ± 0.8 | 0.925 ± 0.019 | 0.904 ± 0.019 | 1.140 ± 0.039 | +0.12 ± 0.10 | 0.015 | **higher PDR**, less energy |
| 5 sources | LAQR-E + suppression | QLFR+R + suppression | +2.2 ± 1.1 | 0.773 ± 0.029 | 0.755 ± 0.030 | 1.229 ± 0.059 | +0.25 ± 0.16 | 0.068 | same PDR, less energy |
| 5 sources | LAQR-E + suppression | QLFR-SR + suppression | +2.7 ± 0.9 | 1.020 ± 0.030 | 0.990 ± 0.025 | 1.022 ± 0.048 | +0.16 ± 0.07 | 0.007 | **higher PDR**, same energy |
| 5 sources | LAQR-E | QLFR+R | +2.3 ± 1.6 | 0.779 ± 0.025 | 0.760 ± 0.027 | 1.206 ± 0.075 | +0.21 ± 0.11 | 0.354 | same PDR, less energy |
| 5 sources | LAQR-E | QLFR-SR | +2.1 ± 1.3 | 1.015 ± 0.032 | 0.991 ± 0.031 | 1.026 ± 0.046 | +0.15 ± 0.07 | 0.224 | same PDR, same energy |
| 5 sources | LAQR-E | QLFR+R + suppression | +2.2 ± 1.7 | 0.848 ± 0.033 | 0.829 ± 0.046 | 1.106 ± 0.065 | +0.28 ± 0.16 | 0.592 | same PDR, less energy |
| 5 sources | LAQR-E | QLFR-SR + suppression | +2.7 ± 1.5 | 1.118 ± 0.016 | 1.085 ± 0.027 | 0.918 ± 0.027 | +0.19 ± 0.07 | 0.144 | same PDR, more energy |
| 10 sources | LAQR-E + suppression | QLFR+R | +1.6 ± 1.2 | 0.714 ± 0.011 | 0.700 ± 0.013 | 1.291 ± 0.053 | -0.45 ± 0.12 | 0.492 | same PDR, less energy |
| 10 sources | LAQR-E + suppression | QLFR-SR | +2.6 ± 1.8 | 0.931 ± 0.010 | 0.902 ± 0.016 | 1.100 ± 0.036 | +0.07 ± 0.11 | 0.430 | same PDR, less energy |
| 10 sources | LAQR-E + suppression | QLFR+R + suppression | -2.2 ± 1.8 | 0.726 ± 0.011 | 0.746 ± 0.016 | 1.280 ± 0.054 | -0.37 ± 0.14 | 0.664 | same PDR, less energy |
| 10 sources | LAQR-E + suppression | QLFR-SR + suppression | -1.1 ± 1.4 | 0.973 ± 0.013 | 0.986 ± 0.018 | 1.089 ± 0.036 | +0.03 ± 0.07 | 1.000 | same PDR, less energy |
| 10 sources | LAQR-E | QLFR+R | -0.5 ± 1.8 | 0.753 ± 0.011 | 0.758 ± 0.014 | 1.248 ± 0.065 | -0.46 ± 0.09 | 1.000 | same PDR, less energy |
| 10 sources | LAQR-E | QLFR-SR | +0.4 ± 1.2 | 0.981 ± 0.013 | 0.976 ± 0.012 | 1.062 ± 0.028 | +0.07 ± 0.09 | 1.000 | same PDR, less energy |
| 10 sources | LAQR-E | QLFR+R + suppression | -4.3 ± 1.3 | 0.766 ± 0.011 | 0.807 ± 0.009 | 1.237 ± 0.068 | -0.37 ± 0.11 | 0.003 | **lower PDR**, less energy |
| 10 sources | LAQR-E | QLFR-SR + suppression | -3.2 ± 1.9 | 1.025 ± 0.015 | 1.066 ± 0.016 | 1.051 ± 0.023 | +0.02 ± 0.12 | 0.197 | same PDR, more energy |
| 1 m/s | LAQR-E + suppression | QLFR+R | +4.8 ± 1.4 | 0.722 ± 0.029 | 0.685 ± 0.027 | 1.262 ± 0.081 | -0.12 ± 0.12 | 0.003 | **higher PDR**, less energy |
| 1 m/s | LAQR-E + suppression | QLFR-SR | +4.7 ± 1.5 | 1.005 ± 0.029 | 0.954 ± 0.025 | 1.046 ± 0.050 | +0.15 ± 0.09 | 0.006 | **higher PDR**, same energy |
| 1 m/s | LAQR-E + suppression | QLFR+R + suppression | +4.8 ± 1.5 | 0.746 ± 0.027 | 0.708 ± 0.020 | 1.229 ± 0.055 | -0.04 ± 0.09 | 0.004 | **higher PDR**, less energy |
| 1 m/s | LAQR-E + suppression | QLFR-SR + suppression | +5.0 ± 2.1 | 1.117 ± 0.045 | 1.058 ± 0.035 | 0.917 ± 0.042 | +0.13 ± 0.11 | 0.037 | **higher PDR**, more energy |
| 1 m/s | LAQR-E | QLFR+R | +4.8 ± 1.1 | 0.781 ± 0.033 | 0.741 ± 0.032 | 1.130 ± 0.071 | -0.07 ± 0.14 | 0.001 | **higher PDR**, less energy |
| 1 m/s | LAQR-E | QLFR-SR | +4.7 ± 1.1 | 1.086 ± 0.032 | 1.032 ± 0.027 | 0.937 ± 0.048 | +0.21 ± 0.07 | 0.001 | **higher PDR**, more energy |
| 1 m/s | LAQR-E | QLFR+R + suppression | +4.8 ± 1.4 | 0.807 ± 0.029 | 0.766 ± 0.023 | 1.101 ± 0.055 | +0.01 ± 0.11 | 0.003 | **higher PDR**, less energy |
| 1 m/s | LAQR-E | QLFR-SR + suppression | +5.0 ± 1.4 | 1.207 ± 0.041 | 1.144 ± 0.037 | 0.820 ± 0.028 | +0.18 ± 0.10 | 0.002 | **higher PDR**, more energy |
| 5 m/s | LAQR-E + suppression | QLFR+R | +0.7 ± 1.7 | 0.710 ± 0.029 | 0.704 ± 0.021 | 1.362 ± 0.078 | +0.55 ± 0.14 | 1.000 | same PDR, less energy |
| 5 m/s | LAQR-E + suppression | QLFR-SR | +1.3 ± 1.9 | 0.880 ± 0.021 | 0.868 ± 0.026 | 1.164 ± 0.036 | +0.09 ± 0.12 | 1.000 | same PDR, less energy |
| 5 m/s | LAQR-E + suppression | QLFR+R + suppression | +0.6 ± 1.5 | 0.779 ± 0.035 | 0.773 ± 0.027 | 1.247 ± 0.080 | +0.68 ± 0.16 | 1.000 | same PDR, less energy |
| 5 m/s | LAQR-E + suppression | QLFR-SR + suppression | +0.7 ± 1.6 | 0.975 ± 0.022 | 0.968 ± 0.022 | 1.061 ± 0.057 | +0.23 ± 0.07 | 1.000 | same PDR, less energy |
| 5 m/s | LAQR-E | QLFR+R | -1.2 ± 1.8 | 0.776 ± 0.031 | 0.787 ± 0.021 | 1.232 ± 0.059 | +0.52 ± 0.12 | 1.000 | same PDR, less energy |
| 5 m/s | LAQR-E | QLFR-SR | -0.7 ± 1.8 | 0.962 ± 0.024 | 0.970 ± 0.026 | 1.054 ± 0.037 | +0.06 ± 0.09 | 1.000 | same PDR, less energy |
| 5 m/s | LAQR-E | QLFR+R + suppression | -1.3 ± 1.6 | 0.851 ± 0.035 | 0.863 ± 0.030 | 1.128 ± 0.066 | +0.65 ± 0.13 | 1.000 | same PDR, less energy |
| 5 m/s | LAQR-E | QLFR-SR + suppression | -1.2 ± 1.6 | 1.066 ± 0.020 | 1.081 ± 0.020 | 0.959 ± 0.041 | +0.20 ± 0.07 | 1.000 | same PDR, more energy |

**Tally (all seed sets):**

| Ours | Against | Comparisons | Higher PDR | Lower PDR | Less energy | More energy |
|---|---|---|---|---|---|---|
| LAQR-E + suppression | QLFR+R | 24 | 15 | 0 | 23 | 0 |
| LAQR-E + suppression | QLFR-SR | 24 | 18 | 0 | 15 | 3 |
| LAQR-E + suppression | QLFR+R + suppression | 24 | 14 | 0 | 19 | 0 |
| LAQR-E + suppression | QLFR-SR + suppression | 24 | 16 | 0 | 8 | 11 |
| LAQR-E | QLFR+R | 24 | 13 | 0 | 22 | 0 |
| LAQR-E | QLFR-SR | 24 | 17 | 0 | 6 | 11 |
| LAQR-E | QLFR+R + suppression | 24 | 12 | 1 | 15 | 3 |
| LAQR-E | QLFR-SR + suppression | 24 | 15 | 2 | 2 | 17 |

