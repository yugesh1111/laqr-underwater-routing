# Realistic modem energy and payload: does the ranking hold?

K = 9, seeds 0–9, 8 scenarios, Linux. Power: EvoLogics S2CM-HS product information (Dec 2016). Ratios are LAQR-E / baseline.

## QLFR's model (2 W / 0.5 W / idle 0), 63-byte total

| LAQR variant | Against | Δ delivery (points) | higher / lower | J per delivered packet | lower / higher | First-node lifetime | Half-node lifetime |
|---|---|---|---|---|---|---|---|
| LAQR-E | QLFR | +10.9 | 8 / 0 | 0.84× | 8 / 0 | 0.95× | 1.06× |
| LAQR-E | QLFR+R | +3.4 | 6 / 0 | 0.76× | 8 / 0 | 1.19× | 1.29× |
| LAQR-E | QLFR-SR | +2.9 | 6 / 0 | 0.98× | 3 / 1 | 1.02× | 0.99× |
| LAQR-E + suppression | QLFR | +11.4 | 7 / 0 | 0.76× | 8 / 0 | 1.04× | 1.16× |
| LAQR-E + suppression | QLFR+R | +4.0 | 6 / 0 | 0.69× | 8 / 0 | 1.30× | 1.41× |
| LAQR-E + suppression | QLFR-SR | +3.5 | 6 / 0 | 0.89× | 8 / 0 | 1.11× | 1.08× |

## QLFR's model, 64-byte payload + header

| LAQR variant | Against | Δ delivery (points) | higher / lower | J per delivered packet | lower / higher | First-node lifetime | Half-node lifetime |
|---|---|---|---|---|---|---|---|
| LAQR-E | QLFR | +15.5 | 8 / 0 | 0.89× | 6 / 0 | 0.80× | 0.90× |
| LAQR-E | QLFR+R | +1.3 | 2 / 1 | 0.79× | 8 / 0 | 1.16× | 1.27× |
| LAQR-E | QLFR-SR | +0.8 | 2 / 0 | 0.95× | 7 / 0 | 1.05× | 1.04× |
| LAQR-E + suppression | QLFR | +18.2 | 8 / 0 | 0.80× | 8 / 0 | 0.87× | 0.97× |
| LAQR-E + suppression | QLFR+R | +4.1 | 6 / 0 | 0.71× | 8 / 0 | 1.26× | 1.36× |
| LAQR-E + suppression | QLFR-SR | +3.6 | 6 / 0 | 0.86× | 8 / 0 | 1.14× | 1.11× |

## S2CM-HS awake (3.5 W / 0.8 W / idle 0.8 W), 64-byte payload

| LAQR variant | Against | Δ delivery (points) | higher / lower | J per delivered packet | lower / higher | First-node lifetime | Half-node lifetime |
|---|---|---|---|---|---|---|---|
| LAQR-E | QLFR | +15.8 | 8 / 0 | 0.79× | 8 / 0 | 1.00× | 1.00× |
| LAQR-E | QLFR+R | +1.3 | 1 / 1 | 0.99× | 4 / 2 | 1.00× | 1.00× |
| LAQR-E | QLFR-SR | +0.7 | 1 / 1 | 1.00× | 2 / 2 | 1.00× | 1.00× |
| LAQR-E + suppression | QLFR | +18.5 | 8 / 0 | 0.77× | 8 / 0 | 1.00× | 1.00× |
| LAQR-E + suppression | QLFR+R | +4.0 | 6 / 0 | 0.95× | 7 / 0 | 1.00× | 1.00× |
| LAQR-E + suppression | QLFR-SR | +3.4 | 5 / 0 | 0.96× | 6 / 0 | 1.00× | 1.00× |

## S2CM-HS stand-by between packets (3.5 W / 0.8 W / idle 0.5 mW), 64-byte payload

| LAQR variant | Against | Δ delivery (points) | higher / lower | J per delivered packet | lower / higher | First-node lifetime | Half-node lifetime |
|---|---|---|---|---|---|---|---|
| LAQR-E | QLFR | +15.9 | 8 / 0 | 0.87× | 8 / 0 | 0.81× | 0.92× |
| LAQR-E | QLFR+R | +1.1 | 2 / 0 | 0.79× | 8 / 0 | 1.17× | 1.27× |
| LAQR-E | QLFR-SR | +0.7 | 2 / 0 | 0.95× | 6 / 0 | 1.06× | 1.04× |
| LAQR-E + suppression | QLFR | +18.7 | 8 / 0 | 0.79× | 8 / 0 | 0.87× | 0.98× |
| LAQR-E + suppression | QLFR+R | +3.9 | 6 / 0 | 0.71× | 8 / 0 | 1.24× | 1.35× |
| LAQR-E + suppression | QLFR-SR | +3.5 | 5 / 0 | 0.86× | 8 / 0 | 1.13× | 1.11× |

