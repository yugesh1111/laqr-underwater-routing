# Realistic modem energy and payload: does the ranking hold?

K = 9, seeds 0–9, 8 scenarios, macOS. Power: EvoLogics S2CM-HS product information (Dec 2016). Ratios are LAQR-E / baseline.

## QLFR's model (2 W / 0.5 W / idle 0), 63-byte total

| LAQR variant | Against | Δ delivery (points) | higher / lower | J per delivered packet | lower / higher | First-node lifetime | Half-node lifetime |
|---|---|---|---|---|---|---|---|
| LAQR-E | QLFR | +11.3 | 8 / 0 | 0.83× | 8 / 0 | 0.95× | 1.07× |
| LAQR-E | QLFR+R | +3.3 | 6 / 0 | 0.75× | 8 / 0 | 1.20× | 1.31× |
| LAQR-E | QLFR-SR | +2.9 | 5 / 0 | 0.98× | 2 / 1 | 1.01× | 0.99× |
| LAQR-E + suppression | QLFR | +12.2 | 7 / 0 | 0.76× | 8 / 0 | 1.05× | 1.16× |
| LAQR-E + suppression | QLFR+R | +4.1 | 6 / 0 | 0.68× | 8 / 0 | 1.33× | 1.43× |
| LAQR-E + suppression | QLFR-SR | +3.8 | 6 / 0 | 0.89× | 7 / 0 | 1.11× | 1.08× |

## QLFR's model, 64-byte payload + header

| LAQR variant | Against | Δ delivery (points) | higher / lower | J per delivered packet | lower / higher | First-node lifetime | Half-node lifetime |
|---|---|---|---|---|---|---|---|
| LAQR-E | QLFR | +15.9 | 8 / 0 | 0.87× | 8 / 0 | 0.81× | 0.91× |
| LAQR-E | QLFR+R | +1.5 | 2 / 0 | 0.78× | 8 / 0 | 1.19× | 1.27× |
| LAQR-E | QLFR-SR | +0.9 | 2 / 0 | 0.95× | 6 / 0 | 1.06× | 1.04× |
| LAQR-E + suppression | QLFR | +18.2 | 8 / 0 | 0.79× | 8 / 0 | 0.88× | 0.98× |
| LAQR-E + suppression | QLFR+R | +3.8 | 4 / 0 | 0.70× | 8 / 0 | 1.27× | 1.36× |
| LAQR-E + suppression | QLFR-SR | +3.2 | 5 / 0 | 0.86× | 8 / 0 | 1.13× | 1.11× |

## S2CM-HS awake (3.5 W / 0.8 W / idle 0.8 W), 64-byte payload

| LAQR variant | Against | Δ delivery (points) | higher / lower | J per delivered packet | lower / higher | First-node lifetime | Half-node lifetime |
|---|---|---|---|---|---|---|---|
| LAQR-E | QLFR | +15.6 | 7 / 0 | 0.79× | 8 / 0 | 1.00× | 1.00× |
| LAQR-E | QLFR+R | +0.8 | 2 / 1 | 0.99× | 4 / 2 | 1.00× | 1.00× |
| LAQR-E | QLFR-SR | +0.2 | 1 / 0 | 1.00× | 2 / 1 | 1.00× | 1.00× |
| LAQR-E + suppression | QLFR | +19.0 | 8 / 0 | 0.76× | 8 / 0 | 1.00× | 1.00× |
| LAQR-E + suppression | QLFR+R | +4.2 | 6 / 0 | 0.95× | 7 / 1 | 1.00× | 1.00× |
| LAQR-E + suppression | QLFR-SR | +3.6 | 4 / 0 | 0.96× | 7 / 0 | 1.00× | 1.00× |

## S2CM-HS stand-by between packets (3.5 W / 0.8 W / idle 0.5 mW), 64-byte payload

| LAQR variant | Against | Δ delivery (points) | higher / lower | J per delivered packet | lower / higher | First-node lifetime | Half-node lifetime |
|---|---|---|---|---|---|---|---|
| LAQR-E | QLFR | +15.4 | 8 / 0 | 0.88× | 7 / 0 | 0.81× | 0.91× |
| LAQR-E | QLFR+R | +1.1 | 2 / 1 | 0.78× | 8 / 0 | 1.18× | 1.27× |
| LAQR-E | QLFR-SR | +0.6 | 2 / 0 | 0.95× | 6 / 0 | 1.05× | 1.04× |
| LAQR-E + suppression | QLFR | +18.6 | 8 / 0 | 0.79× | 8 / 0 | 0.86× | 0.97× |
| LAQR-E + suppression | QLFR+R | +4.2 | 6 / 0 | 0.70× | 8 / 0 | 1.25× | 1.36× |
| LAQR-E + suppression | QLFR-SR | +3.8 | 5 / 0 | 0.85× | 8 / 0 | 1.12× | 1.11× |

