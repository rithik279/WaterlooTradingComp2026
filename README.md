# Waterloo Trading Competition 2026

Trading algorithms developed for the inaugural [Waterloo Trading Competition 2026](https://uwtrading.com/competition), a real-time market-making and arbitrage competition.

**Selected as a participant in the inaugural 2026 Waterloo Trading Competition from approximately 1,500 applicants.**

This repository contains tools built for two competition games: Octomarkets and Triplet.

## Market structure and problem

Both games required translating partial information and cross-instrument relationships into fair-value estimates quickly enough to support live trading decisions.

- **Octomarkets** used prediction contracts whose payoffs depended on partially revealed d20 rolls.
- **Triplet** used three linked instruments—AB, AC, and BC—whose prices could become inconsistent with one another.

The objective was not to forecast an external market. It was to identify the fair relationships implied by the game rules, detect mispricing, and act while controlling uncertainty and execution risk.

## Approach

### Octomarkets (`Octomarket.py`)

The script prices WIN, ODD, SPREAD, and DIV instruments from observed rolls and the uncertainty remaining in hidden rolls.

| Instrument | Resolution | Pricing approach |
|---|---|---|
| `WIN_A / WIN_B` | Higher total wins | Current gap relative to remaining uncertainty |
| `ODD_A / ODD_B` | More odd rolls wins | Odd-count difference scaled by remaining rolls |
| `SPREAD_S` | Absolute gap exceeds 5.5 | Competition-calibrated strength table |
| `SPREAD_L` | Absolute gap exceeds 20.5 | Competition-calibrated strength table |
| `DIV_A / DIV_B` | Higher divisor count wins | Monte Carlo simulation with 30,000 paths |

Uncertainty contracts as rolls are revealed, so estimated prices converge toward terminal payoff values.

```python
from Octomarket import print_market_clean

print_market_clean([], [])
print_market_clean([6, 12, 3], [7, 8, 15])
```

### Triplet (`triplet.py`)

The Triplet engine takes a participant's private roll information and live AB, AC, and BC prices, derives implied fair values, and flags instruments as cheap or rich when observed prices violate the cross-market relationships.

```python
from triplet import triplet_engine

triplet_engine(
    role="B",
    my_rolls=[2, 8, 6, 6, 2, 6, 6, 1, 2],
    AB=73,
    AC=72,
    BC=84,
)
```

## Optimization

The tools reduce a live decision problem to a small set of repeatable calculations:

1. update known information;
2. recompute fair values;
3. compare fair value with quoted prices;
4. rank the strongest discrepancies; and
5. avoid acting when the estimated edge is too small relative to remaining uncertainty.

For divisor-count contracts, Monte Carlo simulation handles the payoff distribution directly when a simple closed-form shortcut is less practical.

## Risk management

- Treat low-conviction discrepancies as noise rather than forced trades.
- Scale confidence with the number of hidden rolls remaining.
- Recalculate after each information update instead of anchoring to an earlier estimate.
- Cross-check linked Triplet instruments so a signal is supported by the full price system.
- Separate pricing logic from the final execution decision.

## What I learned

- Market structure can create an edge even when the underlying outcomes are random.
- Fair value is conditional on the information currently available.
- Correlated instruments should be priced as a system, not independently.
- A compact, reliable decision tool is more useful in a live competition than a complex model that cannot be checked quickly.
- Explicit uncertainty and risk thresholds prevent apparent mispricing from becoming automatic overtrading.

## Repository structure

```text
.
├── Octomarket.py   # Prediction-contract pricing and Monte Carlo logic
├── triplet.py      # Cross-instrument fair-value and arbitrage engine
└── README.md
```
