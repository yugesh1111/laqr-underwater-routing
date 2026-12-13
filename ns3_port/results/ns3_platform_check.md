# Cross-platform reproduction check (Linux/GCC vs macOS/Clang)

Linux rows: `ns3_eval_v2.csv` (the paper's final evaluation). macOS rows: the variants without suppression in `macos/ns3_eval_suppress.csv`. Same scenarios, seeds, settings and randomised ACK timeout; the standard libraries draw different random numbers, so runs differ individually.

## 1. Mean delivery (PDR) and energy, both platforms

| Seed set | Scenario | Protocol | PDR Linux | PDR macOS | Δ (points) | Energy Linux (J) | Energy macOS (J) | Ratio |
|---|---|---|---|---|---|---|---|---|
| eval | Density, spread-out | LAQR-E | 0.915 | 0.913 | -0.2 | 4819 | 4783 | 0.993 |
| eval | Density, spread-out | QLFR+R | 0.880 | 0.884 | +0.4 | 4976 | 5169 | 1.039 |
| eval | Density, spread-out | QLFR-SR | 0.880 | 0.876 | -0.4 | 4387 | 4422 | 1.008 |
| eval | Density, simultaneous | LAQR-E | 0.888 | 0.890 | +0.1 | 4780 | 4765 | 0.997 |
| eval | Density, simultaneous | QLFR+R | 0.862 | 0.865 | +0.2 | 5522 | 5560 | 1.007 |
| eval | Density, simultaneous | QLFR-SR | 0.864 | 0.861 | -0.3 | 4462 | 4468 | 1.001 |
| eval | 1 source | LAQR-E | 0.954 | 0.956 | +0.2 | 1651 | 1651 | 1.000 |
| eval | 1 source | QLFR+R | 0.948 | 0.952 | +0.4 | 2338 | 2341 | 1.002 |
| eval | 1 source | QLFR-SR | 0.896 | 0.896 | +0.0 | 1893 | 1941 | 1.026 |
| eval | 2 sources | LAQR-E | 0.961 | 0.975 | +1.4 | 2367 | 2392 | 1.010 |
| eval | 2 sources | QLFR+R | 0.931 | 0.928 | -0.3 | 2718 | 2663 | 0.980 |
| eval | 2 sources | QLFR-SR | 0.892 | 0.901 | +0.9 | 2386 | 2483 | 1.040 |
| eval | 5 sources | LAQR-E | 0.950 | 0.954 | +0.5 | 4753 | 4718 | 0.993 |
| eval | 5 sources | QLFR+R | 0.896 | 0.902 | +0.6 | 4738 | 5032 | 1.062 |
| eval | 5 sources | QLFR-SR | 0.902 | 0.897 | -0.5 | 4139 | 4174 | 1.008 |
| eval | 10 sources | LAQR-E | 0.812 | 0.810 | -0.2 | 6652 | 6636 | 0.998 |
| eval | 10 sources | QLFR+R | 0.791 | 0.788 | -0.3 | 7640 | 7738 | 1.013 |
| eval | 10 sources | QLFR-SR | 0.816 | 0.813 | -0.3 | 6687 | 6709 | 1.003 |
| eval | 1 m/s | LAQR-E | 0.972 | 0.982 | +1.0 | 4502 | 4517 | 1.003 |
| eval | 1 m/s | QLFR+R | 0.904 | 0.902 | -0.2 | 4262 | 4504 | 1.057 |
| eval | 1 m/s | QLFR-SR | 0.898 | 0.900 | +0.2 | 3480 | 3601 | 1.035 |
| eval | 5 m/s | LAQR-E | 0.930 | 0.935 | +0.4 | 4722 | 4793 | 1.015 |
| eval | 5 m/s | QLFR+R | 0.899 | 0.900 | +0.1 | 4800 | 5158 | 1.075 |
| eval | 5 m/s | QLFR-SR | 0.894 | 0.898 | +0.4 | 4566 | 4512 | 0.988 |
| fresh | Density, spread-out | LAQR-E | 0.915 | 0.913 | -0.1 | 4815 | 4831 | 1.003 |
| fresh | Density, spread-out | QLFR+R | 0.877 | 0.880 | +0.3 | 5077 | 5164 | 1.017 |
| fresh | Density, spread-out | QLFR-SR | 0.877 | 0.877 | +0.1 | 4348 | 4331 | 0.996 |
| fresh | Density, simultaneous | LAQR-E | 0.895 | 0.892 | -0.3 | 4797 | 4794 | 0.999 |
| fresh | Density, simultaneous | QLFR+R | 0.856 | 0.857 | +0.1 | 5660 | 5522 | 0.976 |
| fresh | Density, simultaneous | QLFR-SR | 0.863 | 0.864 | +0.1 | 4540 | 4530 | 0.998 |
| fresh | 1 source | LAQR-E | 0.962 | 0.970 | +0.8 | 1664 | 1659 | 0.997 |
| fresh | 1 source | QLFR+R | 0.938 | 0.938 | +0.0 | 2407 | 2381 | 0.989 |
| fresh | 1 source | QLFR-SR | 0.898 | 0.896 | -0.2 | 1867 | 1954 | 1.047 |
| fresh | 2 sources | LAQR-E | 0.970 | 0.976 | +0.6 | 2451 | 2428 | 0.991 |
| fresh | 2 sources | QLFR+R | 0.945 | 0.924 | -2.1 | 2518 | 2701 | 1.072 |
| fresh | 2 sources | QLFR-SR | 0.896 | 0.892 | -0.4 | 2525 | 2472 | 0.979 |
| fresh | 5 sources | LAQR-E | 0.951 | 0.946 | -0.5 | 4783 | 4785 | 1.000 |
| fresh | 5 sources | QLFR+R | 0.900 | 0.900 | +0.0 | 5124 | 5230 | 1.021 |
| fresh | 5 sources | QLFR-SR | 0.896 | 0.895 | -0.2 | 4152 | 4201 | 1.012 |
| fresh | 10 sources | LAQR-E | 0.808 | 0.808 | -0.0 | 6708 | 6649 | 0.991 |
| fresh | 10 sources | QLFR+R | 0.779 | 0.776 | -0.2 | 7584 | 7587 | 1.000 |
| fresh | 10 sources | QLFR-SR | 0.820 | 0.814 | -0.6 | 6792 | 6719 | 0.989 |
| fresh | 1 m/s | LAQR-E | 0.969 | 0.973 | +0.4 | 4577 | 4665 | 1.019 |
| fresh | 1 m/s | QLFR+R | 0.901 | 0.903 | +0.2 | 4398 | 4698 | 1.068 |
| fresh | 1 m/s | QLFR-SR | 0.895 | 0.896 | +0.0 | 3519 | 3553 | 1.010 |
| fresh | 5 m/s | LAQR-E | 0.927 | 0.921 | -0.6 | 4795 | 4781 | 0.997 |
| fresh | 5 m/s | QLFR+R | 0.897 | 0.900 | +0.4 | 5126 | 5226 | 1.019 |
| fresh | 5 m/s | QLFR-SR | 0.894 | 0.893 | -0.2 | 4684 | 4620 | 0.986 |
| k5_eval | Density, spread-out | LAQR-E | 0.892 | 0.889 | -0.3 | 4278 | 4268 | 0.998 |
| k5_eval | Density, spread-out | QLFR+R | 0.864 | 0.867 | +0.3 | 5472 | 5537 | 1.012 |
| k5_eval | Density, spread-out | QLFR-SR | 0.884 | 0.879 | -0.5 | 4321 | 4257 | 0.985 |
| k5_eval | Density, simultaneous | LAQR-E | 0.872 | 0.867 | -0.5 | 4177 | 4137 | 0.990 |
| k5_eval | Density, simultaneous | QLFR+R | 0.856 | 0.853 | -0.4 | 5553 | 5574 | 1.004 |
| k5_eval | Density, simultaneous | QLFR-SR | 0.872 | 0.869 | -0.3 | 4288 | 4285 | 0.999 |
| k5_eval | 1 source | LAQR-E | 0.938 | 0.936 | -0.2 | 1875 | 1894 | 1.010 |
| k5_eval | 1 source | QLFR+R | 0.894 | 0.900 | +0.6 | 2901 | 2885 | 0.994 |
| k5_eval | 1 source | QLFR-SR | 0.896 | 0.892 | -0.4 | 1986 | 2001 | 1.008 |
| k5_eval | 2 sources | LAQR-E | 0.953 | 0.964 | +1.1 | 2543 | 2572 | 1.011 |
| k5_eval | 2 sources | QLFR+R | 0.896 | 0.890 | -0.6 | 3548 | 3540 | 0.998 |
| k5_eval | 2 sources | QLFR-SR | 0.892 | 0.897 | +0.5 | 2570 | 2595 | 1.010 |
| k5_eval | 5 sources | LAQR-E | 0.917 | 0.920 | +0.3 | 4167 | 4209 | 1.010 |
| k5_eval | 5 sources | QLFR+R | 0.890 | 0.897 | +0.7 | 5376 | 5405 | 1.005 |
| k5_eval | 5 sources | QLFR-SR | 0.898 | 0.899 | +0.1 | 4092 | 4153 | 1.015 |
| k5_eval | 10 sources | LAQR-E | 0.799 | 0.801 | +0.2 | 5785 | 5769 | 0.997 |
| k5_eval | 10 sources | QLFR+R | 0.820 | 0.806 | -1.4 | 7595 | 7667 | 1.009 |
| k5_eval | 10 sources | QLFR-SR | 0.806 | 0.797 | -0.9 | 5863 | 5881 | 1.003 |
| k5_eval | 1 m/s | LAQR-E | 0.948 | 0.943 | -0.6 | 3899 | 3894 | 0.999 |
| k5_eval | 1 m/s | QLFR+R | 0.895 | 0.895 | +0.0 | 5071 | 4999 | 0.986 |
| k5_eval | 1 m/s | QLFR-SR | 0.896 | 0.896 | -0.1 | 3577 | 3588 | 1.003 |
| k5_eval | 5 m/s | LAQR-E | 0.887 | 0.883 | -0.4 | 4239 | 4269 | 1.007 |
| k5_eval | 5 m/s | QLFR+R | 0.891 | 0.895 | +0.4 | 5462 | 5509 | 1.009 |
| k5_eval | 5 m/s | QLFR-SR | 0.892 | 0.890 | -0.2 | 4419 | 4442 | 1.005 |

Over all 72 cells: |ΔPDR| mean 0.40 points, max 2.1; energy ratio 0.976–1.075.

## 2. Do the paper's verdicts reproduce? LAQR-E against QLFR+R and QLFR-SR

Delivery verdicts agree in **41 of 48**; energy verdicts agree in **40 of 48**. A verdict is higher / same / lower delivery (Holm-corrected) and less / same / more energy.

| Seed set | Scenario | Against | ΔPDR Linux | Verdict Linux | ΔPDR macOS | Verdict macOS | Same? |
|---|---|---|---|---|---|---|---|
| eval | Density, spread-out | QLFR+R | +3.4 ± 0.4 | higher / less | +2.8 ± 1.0 | higher / less | ✓ |
| eval | Density, spread-out | QLFR-SR | +3.4 ± 0.5 | higher / more | +3.7 ± 0.5 | higher / more | ✓ |
| eval | Density, simultaneous | QLFR+R | +2.6 ± 0.7 | higher / less | +2.5 ± 1.2 | higher / less | ✓ |
| eval | Density, simultaneous | QLFR-SR | +2.4 ± 0.6 | higher / more | +2.9 ± 0.6 | higher / more | ✓ |
| eval | 1 source | QLFR+R | +0.6 ± 3.2 | same / less | +0.4 ± 3.0 | same / less | ✓ |
| eval | 1 source | QLFR-SR | +5.8 ± 3.1 | higher / less | +6.0 ± 1.9 | higher / less | ✓ |
| eval | 2 sources | QLFR+R | +3.0 ± 2.6 | same / less | +4.7 ± 2.2 | higher / less | ✗ |
| eval | 2 sources | QLFR-SR | +6.9 ± 1.9 | higher / same | +7.4 ± 1.0 | higher / same | ✓ |
| eval | 5 sources | QLFR+R | +5.4 ± 1.2 | higher / same | +5.2 ± 1.3 | higher / less | ✗ |
| eval | 5 sources | QLFR-SR | +4.7 ± 1.1 | higher / more | +5.7 ± 1.3 | higher / more | ✓ |
| eval | 10 sources | QLFR+R | +2.1 ± 1.2 | higher / less | +2.2 ± 0.7 | higher / less | ✓ |
| eval | 10 sources | QLFR-SR | -0.4 ± 0.9 | same / same | -0.3 ± 2.1 | same / same | ✓ |
| eval | 1 m/s | QLFR+R | +6.8 ± 1.0 | higher / same | +7.9 ± 0.7 | higher / same | ✓ |
| eval | 1 m/s | QLFR-SR | +7.4 ± 1.2 | higher / more | +8.2 ± 1.1 | higher / more | ✓ |
| eval | 5 m/s | QLFR+R | +3.2 ± 0.8 | higher / same | +3.5 ± 1.1 | higher / less | ✗ |
| eval | 5 m/s | QLFR-SR | +3.6 ± 1.1 | higher / more | +3.7 ± 1.3 | higher / more | ✓ |
| fresh | Density, spread-out | QLFR+R | +3.8 ± 1.0 | higher / less | +3.3 ± 0.8 | higher / less | ✓ |
| fresh | Density, spread-out | QLFR-SR | +3.8 ± 0.6 | higher / more | +3.6 ± 0.6 | higher / more | ✓ |
| fresh | Density, simultaneous | QLFR+R | +3.8 ± 1.0 | higher / less | +3.5 ± 0.6 | higher / less | ✓ |
| fresh | Density, simultaneous | QLFR-SR | +3.1 ± 0.5 | higher / more | +2.7 ± 0.8 | higher / more | ✓ |
| fresh | 1 source | QLFR+R | +2.4 ± 2.0 | same / less | +3.2 ± 2.5 | same / less | ✓ |
| fresh | 1 source | QLFR-SR | +6.4 ± 1.5 | higher / less | +7.4 ± 1.9 | higher / less | ✓ |
| fresh | 2 sources | QLFR+R | +2.5 ± 2.8 | same / same | +5.2 ± 2.2 | higher / less | ✗ |
| fresh | 2 sources | QLFR-SR | +7.4 ± 1.2 | higher / same | +8.4 ± 1.0 | higher / same | ✓ |
| fresh | 5 sources | QLFR+R | +5.1 ± 1.0 | higher / less | +4.6 ± 0.8 | higher / less | ✓ |
| fresh | 5 sources | QLFR-SR | +5.4 ± 1.4 | higher / more | +5.1 ± 1.1 | higher / more | ✓ |
| fresh | 10 sources | QLFR+R | +2.9 ± 2.1 | same / less | +3.2 ± 2.1 | same / less | ✓ |
| fresh | 10 sources | QLFR-SR | -1.2 ± 1.1 | same / less | -0.6 ± 1.5 | same / same | ✗ |
| fresh | 1 m/s | QLFR+R | +6.8 ± 0.6 | higher / same | +7.0 ± 0.5 | higher / same | ✓ |
| fresh | 1 m/s | QLFR-SR | +7.4 ± 0.7 | higher / more | +7.8 ± 0.8 | higher / more | ✓ |
| fresh | 5 m/s | QLFR+R | +3.0 ± 1.5 | higher / same | +2.1 ± 1.3 | same / less | ✗ |
| fresh | 5 m/s | QLFR-SR | +3.3 ± 1.6 | higher / same | +2.8 ± 0.8 | higher / more | ✗ |
| k5_eval | Density, spread-out | QLFR+R | +2.8 ± 0.6 | higher / less | +2.3 ± 0.8 | higher / less | ✓ |
| k5_eval | Density, spread-out | QLFR-SR | +0.8 ± 0.9 | same / less | +1.0 ± 0.5 | higher / same | ✗ |
| k5_eval | Density, simultaneous | QLFR+R | +1.6 ± 1.0 | same / less | +1.5 ± 1.1 | same / less | ✓ |
| k5_eval | Density, simultaneous | QLFR-SR | -0.0 ± 0.7 | same / less | -0.2 ± 0.8 | same / less | ✓ |
| k5_eval | 1 source | QLFR+R | +4.4 ± 3.1 | same / less | +3.6 ± 1.8 | higher / less | ✗ |
| k5_eval | 1 source | QLFR-SR | +4.2 ± 3.3 | same / less | +4.4 ± 1.8 | higher / less | ✗ |
| k5_eval | 2 sources | QLFR+R | +5.7 ± 1.7 | higher / less | +7.4 ± 1.6 | higher / less | ✓ |
| k5_eval | 2 sources | QLFR-SR | +6.1 ± 1.6 | higher / same | +6.7 ± 1.4 | higher / same | ✓ |
| k5_eval | 5 sources | QLFR+R | +2.7 ± 1.4 | higher / less | +2.3 ± 1.6 | same / less | ✗ |
| k5_eval | 5 sources | QLFR-SR | +1.9 ± 1.4 | same / same | +2.1 ± 1.3 | same / same | ✓ |
| k5_eval | 10 sources | QLFR+R | -2.1 ± 2.0 | same / less | -0.5 ± 1.8 | same / less | ✓ |
| k5_eval | 10 sources | QLFR-SR | -0.7 ± 1.9 | same / same | +0.4 ± 1.2 | same / less | ✗ |
| k5_eval | 1 m/s | QLFR+R | +5.4 ± 0.9 | higher / less | +4.8 ± 1.1 | higher / less | ✓ |
| k5_eval | 1 m/s | QLFR-SR | +5.2 ± 1.1 | higher / more | +4.7 ± 1.1 | higher / more | ✓ |
| k5_eval | 5 m/s | QLFR+R | -0.4 ± 2.0 | same / less | -1.2 ± 1.8 | same / less | ✓ |
| k5_eval | 5 m/s | QLFR-SR | -0.5 ± 1.7 | same / less | -0.7 ± 1.8 | same / less | ✓ |

Comparisons where LAQR-E delivers significantly less on macOS but not on Linux: 0.

