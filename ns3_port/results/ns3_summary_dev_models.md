# Development screening of list-rule upgrades (ns-3, seeds 101–103)

300 nodes, spread-out traffic, ALOHA. Each run is compared with QLFR's fixed-length curve (L = 1…8) of the same seed, interpolated at the run's energy: the equal-energy PDR gain in points (positive = above the best global list length). Development seeds only. None of the upgrades was promoted to the evaluation seeds.

## 2 sources

| Rule | Setting | PDR | Energy (J) | Equal-energy gain (points) |
|---|---|---|---|---|
| LAQR-CA, ρ | 0.99 | 0.893 | 2,841 | -3.1 (min -5.3, max +0.8) |
| LAQR-CA, ρ | 0.9999 | 0.977 | 3,462 | -0.2 (min -2.7, max +1.7) |
| LAQR-CA + coordination (τ = 0.2), ρ | 0.99 | 0.910 | 2,833 | -0.9 (min -3.9, max +2.7) |
| LAQR-CA + coordination (τ = 0.2), ρ | 0.9999 | 0.977 | 3,449 | -0.3 (min -2.8, max +1.9) |
| LAQR-MU (raw estimates), λ | 0.01 | 0.923 | 2,786 | +1.1 (min -2.5, max +4.5) |
| LAQR-MU (raw estimates), λ | 0.03 | 0.873 | 2,589 | +0.3 (min -3.1, max +5.0) |
| LAQR-MU (raw estimates), λ | 0.1 | 0.703 | 2,289 | +1.1 (min -2.5, max +4.7) |
| LAQR-MU (raw estimates), λ | 0.3 | 0.667 | 2,272 | -1.6 (min -4.8, max +3.9) |
| LAQR-MU (bias-corrected), λ | 0.01 | 0.900 | 2,791 | -1.3 (min -4.7, max +2.5) |
| LAQR-MU (bias-corrected), λ | 0.03 | 0.873 | 2,592 | +0.4 (min -2.7, max +3.0) |
| LAQR-MU (bias-corrected), λ | 0.1 | 0.703 | 2,289 | +1.1 (min -2.5, max +4.7) |
| LAQR-MU (bias-corrected), λ | 0.3 | 0.667 | 2,272 | -1.6 (min -4.8, max +3.9) |

## 5 sources

| Rule | Setting | PDR | Energy (J) | Equal-energy gain (points) |
|---|---|---|---|---|
| LAQR-CA, ρ | 0.99 | 0.797 | 4,183 | -2.6 (min -4.3, max +0.4) |
| LAQR-CA, ρ | 0.9999 | 0.836 | 4,563 | -1.7 (min -3.0, max -0.9) |
| LAQR-CA + coordination (τ = 0.2), ρ | 0.99 | 0.787 | 4,116 | -3.2 (min -5.3, max +0.5) |
| LAQR-CA + coordination (τ = 0.2), ρ | 0.9999 | 0.845 | 4,522 | -0.4 (min -1.0, max +0.1) |
| LAQR-MU (raw estimates), λ | 0.01 | 0.753 | 3,745 | -3.0 (min -3.5, max -2.3) |
| LAQR-MU (raw estimates), λ | 0.03 | 0.725 | 3,386 | -2.2 (min -5.5, max +2.1) |
| LAQR-MU (raw estimates), λ | 0.1 | 0.563 | 2,658 | -1.8 (min -5.0, max +1.0) |
| LAQR-MU (raw estimates), λ | 0.3 | 0.485 | 2,442 | -0.8 (min -2.2, max +0.5) |
| LAQR-MU (bias-corrected), λ | 0.01 | 0.720 | 3,654 | -5.3 (min -8.4, max -2.6) |
| LAQR-MU (bias-corrected), λ | 0.03 | 0.715 | 3,379 | -3.3 (min -4.0, max -2.5) |
| LAQR-MU (bias-corrected), λ | 0.1 | 0.568 | 2,648 | -0.9 (min -3.9, max +2.0) |
| LAQR-MU (bias-corrected), λ | 0.3 | 0.481 | 2,440 | -1.4 (min -2.2, max -0.6) |
