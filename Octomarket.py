import math
import random
from collections import Counter

# ============================================
# OCTOMARKET SOLVER
# Uses your screenshot equations:
#
# STEP 1: uncertainty table
# k remaining -> table value
# 9-10 -> 25
# 7-8  -> 22
# 5-6  -> 18
# 3-4  -> 14
# 2    -> 11
# 1    -> 8
#
# STEP 2: strength = gap / table value
# spreads: strength = (|gap| - threshold) / table value
#
# STEP 3: price table
# strength 0   -> 50
# strength 0.5 -> 65-70
# strength 1   -> 80-85
# strength 1.5 -> 90-95
# strength 2   -> 97-100
#
# For ODD:
# odd diff / sqrt(k)  -> strength -> price
#
# For DIV:
# Monte Carlo estimate (since screenshot formula not shown)
# ============================================


# ---------- SETTINGS ----------
DIV_MONTE_CARLO_SIMS = 30000
RANDOM_SEED = 42
random.seed(RANDOM_SEED)


# ---------- TABLES ----------
def uncertainty_table(k: int) -> float:
    """8*sqrt(k) approximation from your screenshot."""
    if k >= 9:
        return 25.0
    elif k >= 7:
        return 22.0
    elif k >= 5:
        return 18.0
    elif k >= 3:
        return 14.0
    elif k == 2:
        return 11.0
    elif k == 1:
        return 8.0
    else:
        return 0.0


def strength_to_price_range(strength: float):
    """
    Converts strength to price range using your screenshot table.
    Symmetric around 50 for negative strengths.
    Returns (low, high, midpoint).
    """

    s = abs(strength)

    # Piecewise interpolation from your table
    # 0   -> 50
    # 0.5 -> 65-70
    # 1.0 -> 80-85
    # 1.5 -> 90-95
    # 2.0 -> 97-100

    if s <= 0:
        low = high = 50.0

    elif s < 0.5:
        # interpolate from 50 to 65-70
        t = s / 0.5
        low = 50 + t * (65 - 50)
        high = 50 + t * (70 - 50)

    elif s < 1.0:
        # interpolate from 65-70 to 80-85
        t = (s - 0.5) / 0.5
        low = 65 + t * (80 - 65)
        high = 70 + t * (85 - 70)

    elif s < 1.5:
        # interpolate from 80-85 to 90-95
        t = (s - 1.0) / 0.5
        low = 80 + t * (90 - 80)
        high = 85 + t * (95 - 85)

    elif s < 2.0:
        # interpolate from 90-95 to 97-100
        t = (s - 1.5) / 0.5
        low = 90 + t * (97 - 90)
        high = 95 + t * (100 - 95)

    else:
        low, high = 97.0, 100.0

    if strength >= 0:
        midpoint = (low + high) / 2
        return round(low, 1), round(high, 1), round(midpoint, 1)
    else:
        # reflect around 50
        reflected_low = 100 - high
        reflected_high = 100 - low
        midpoint = (reflected_low + reflected_high) / 2
        return round(reflected_low, 1), round(reflected_high, 1), round(midpoint, 1)


# ---------- HELPERS ----------
def count_odds(arr):
    return sum(x % 2 == 1 for x in arr)


def factor_die_roll(x: int):
    """Prime factorization of a single d20 outcome."""
    factors = Counter()
    d = 2
    n = x
    while d * d <= n:
        while n % d == 0:
            factors[d] += 1
            n //= d
        d += 1
    if n > 1:
        factors[n] += 1
    return factors


def divisor_count_from_factor_counter(counter: Counter) -> int:
    ans = 1
    for exp in counter.values():
        ans *= (exp + 1)
    return ans


def product_factor_counter(arr):
    total = Counter()
    for x in arr:
        total += factor_die_roll(x)
    return total


# ---------- MAIN PRICING LOGIC ----------
def price_win(a_obs, b_obs):
    k = 10 - len(a_obs)
    gap = sum(a_obs) - sum(b_obs)

    if k == 0:
        if gap > 0:
            return {"WIN_A": (100, 100, 100), "WIN_B": (0, 0, 0)}
        elif gap < 0:
            return {"WIN_A": (0, 0, 0), "WIN_B": (100, 100, 100)}
        else:
            return {"WIN_A": (50, 50, 50), "WIN_B": (50, 50, 50)}

    strength = gap / uncertainty_table(k)
    a_price = strength_to_price_range(strength)
    b_price = (round(100 - a_price[1], 1), round(100 -
               a_price[0], 1), round(100 - a_price[2], 1))

    return {
        "WIN_A": a_price,
        "WIN_B": b_price,
        "debug": {"gap": gap, "k": k, "strength": round(strength, 3)}
    }


def price_odd(a_obs, b_obs):
    k = 10 - len(a_obs)
    odd_diff = count_odds(a_obs) - count_odds(b_obs)

    if k == 0:
        if odd_diff > 0:
            return {"ODD_A": (100, 100, 100), "ODD_B": (0, 0, 0)}
        elif odd_diff < 0:
            return {"ODD_A": (0, 0, 0), "ODD_B": (100, 100, 100)}
        else:
            return {"ODD_A": (50, 50, 50), "ODD_B": (50, 50, 50)}

    # per screenshot: odd diff / sqrt(k) -> strength -> price
    strength = odd_diff / math.sqrt(k)
    a_price = strength_to_price_range(strength)
    b_price = (round(100 - a_price[1], 1), round(100 -
               a_price[0], 1), round(100 - a_price[2], 1))

    return {
        "ODD_A": a_price,
        "ODD_B": b_price,
        "debug": {"odd_diff": odd_diff, "k": k, "strength": round(strength, 3)}
    }


def price_spread(a_obs, b_obs, threshold):
    k = 10 - len(a_obs)
    gap = sum(a_obs) - sum(b_obs)

    if k == 0:
        final_value = 100 if abs(gap) > threshold else 0
        return (final_value, final_value, final_value)

    raw = (abs(gap) - threshold) / uncertainty_table(k)
    return strength_to_price_range(raw)


def price_spreads(a_obs, b_obs):
    return {
        "SPREAD_S": price_spread(a_obs, b_obs, 5.5),
        "SPREAD_L": price_spread(a_obs, b_obs, 20.5),
        "debug": {
            "gap": sum(a_obs) - sum(b_obs),
            "k": 10 - len(a_obs)
        }
    }


def price_div_mc(a_obs, b_obs, sims=DIV_MONTE_CARLO_SIMS):
    """
    Monte Carlo for DIV_A / DIV_B.
    Since the shortcut formula wasn't shown in the screenshots,
    this estimates the exact fair settlement probability.
    """

    k = 10 - len(a_obs)

    a_fixed = product_factor_counter(a_obs)
    b_fixed = product_factor_counter(b_obs)

    a_wins = 0
    b_wins = 0
    ties = 0

    for _ in range(sims):
        a_counter = a_fixed.copy()
        b_counter = b_fixed.copy()

        for _ in range(k):
            a_counter += factor_die_roll(random.randint(1, 20))
            b_counter += factor_die_roll(random.randint(1, 20))

        da = divisor_count_from_factor_counter(a_counter)
        db = divisor_count_from_factor_counter(b_counter)

        if da > db:
            a_wins += 1
        elif db > da:
            b_wins += 1
        else:
            ties += 1

    p_a = (a_wins + 0.5 * ties) / sims
    p_b = (b_wins + 0.5 * ties) / sims

    return {
        "DIV_A": (
            round(100 * p_a, 1),
            round(100 * p_a, 1),
            round(100 * p_a, 1),
        ),
        "DIV_B": (
            round(100 * p_b, 1),
            round(100 * p_b, 1),
            round(100 * p_b, 1),
        ),
        "debug": {
            "a_win_pct": round(100 * a_wins / sims, 2),
            "b_win_pct": round(100 * b_wins / sims, 2),
            "tie_pct": round(100 * ties / sims, 2),
            "sims": sims
        }
    }


def solve_octomarket(a_obs, b_obs):
    if len(a_obs) != len(b_obs):
        raise ValueError("A and B must have same number of revealed rolls.")
    if len(a_obs) > 10:
        raise ValueError("At most 10 revealed rolls per side.")
    for x in a_obs + b_obs:
        if not (1 <= x <= 20):
            raise ValueError("All die rolls must be between 1 and 20.")

    out = {}

    out.update(price_win(a_obs, b_obs))
    out.update(price_odd(a_obs, b_obs))
    out.update(price_spreads(a_obs, b_obs))
    out.update(price_div_mc(a_obs, b_obs))

    return out


def print_market_clean(a_obs, b_obs):
    prices = solve_octomarket(a_obs, b_obs)

    def mid(p):
        return int(round(p[2]))  # midpoint → clean integer

    print("\n" + "="*50)
    print("OCTOMARKET PRICES")
    print("="*50)

    print(f"A rolls: {a_obs}")
    print(f"B rolls: {b_obs}")
    print(f"Remaining: {10 - len(a_obs)}")
    print(f"Gap (A-B): {sum(a_obs) - sum(b_obs)}")
    print("-"*50)

    print(f"WIN_A     : {mid(prices['WIN_A'])}")
    print(f"WIN_B     : {mid(prices['WIN_B'])}")
    print()

    print(f"ODD_A     : {mid(prices['ODD_A'])}")
    print(f"ODD_B     : {mid(prices['ODD_B'])}")
    print()

    print(f"SPREAD_S  : {mid(prices['SPREAD_S'])}")
    print(f"SPREAD_L  : {mid(prices['SPREAD_L'])}")
    print()

    print(f"DIV_A     : {mid(prices['DIV_A'])}")
    print(f"DIV_B     : {mid(prices['DIV_B'])}")

    print("="*50 + "\n")


# ---------- EXAMPLE ----------
if __name__ == "__main__":
    # Example: after 4 revealed rolls
    a_obs = []
    b_obs = []

    print_market_clean(a_obs, b_obs)
