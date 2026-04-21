# Waterloo Trading Competition 2026

Helper scripts written during the [Waterloo Trading Competition 2026](https://uwtrading.com/competition), a real-time market-making and arbitrage competition. Built for two of the competition games — Octomarkets and Triplet.

Competition repo: [rithik279/WaterlooTradingComp2026](https://github.com/rithik279/WaterlooTradingComp2026)

## Games & Scripts

### Octomarkets (`Octomarket.py`)

Prediction markets resolved by d20 dice rolls. Each round, participants trade WIN, ODD, SPREAD, and DIV instruments on partially revealed dice. This script prices all instruments given observed rolls.

| Instrument | Resolution | Pricing |
|---|---|---|
| `WIN_A / WIN_B` | Higher sum wins | gap / uncertainty(k) |
| `ODD_A / ODD_B` | More odd rolls wins | odd_diff / sqrt(k) |
| `SPREAD_S` | \|gap\| > 5.5 | strength table |
| `SPREAD_L` | \|gap\| > 20.5 | strength table |
| `DIV_A / DIV_B` | Higher divisor count wins | Monte Carlo (30k sims) |

Uncertainty scales with remaining rolls (`k = 10 - revealed`) via a piecewise table derived from competition materials.

```python
from Octomarket import print_market_clean

# Pre-reveal: all uncertainty
print_market_clean([], [])

# With partial observation
print_market_clean([6, 12, 3], [7, 8, 15])
```

### Triplet (`triplet.py`)

Arbitrage engine for the Triplet market structure. Given your private roll info and live prices for AB, AC, and BC, it back-calculates fair values and generates directional trade signals.

```python
from triplet import triplet_engine

triplet_engine(
    role="B",
    my_rolls=[2, 8, 6, 6, 2, 6, 6, 1, 2],
    AB=73,
    AC=72,
    BC=84
)
# Output: fair AB/AC/BC estimates + CHEAP/RICH signals
```

## Key Ideas

- **Octomarkets**: Instrument pricing is driven by the remaining uncertainty (hidden rolls). As more rolls are revealed, uncertainty shrinks and prices converge to resolution.
- **Triplet**: Three correlated instruments (AB, AC, BC) trade at cross-correlated prices. When observed prices deviate from implied fair values, arbitrage opportunities arise.
