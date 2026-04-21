# ---------- CORE FUNCTIONS ----------

def estimate_event(my_rolls, total_rolls=9):
    return sum(my_rolls) + 5.5 * (total_rolls - len(my_rolls))


def signal(name, market, fair, threshold=3):
    diff = fair - market

    if diff > threshold:
        return f"{name} CHEAP by {diff:.1f} → BUY"
    elif diff < -threshold:
        return f"{name} RICH by {-diff:.1f} → SELL"
    else:
        return f"{name} FAIR"


# ---------- MAIN ENGINE ----------

def triplet_engine(role, my_rolls, AB, AC, BC):

    X_est = estimate_event(my_rolls)

    # ---------- FAIR VALUES BASED ON ROLE ----------

    if role == "A":
        AB_fair = BC + 2*X_est - AC
        AC_fair = BC + 2*X_est - AB
        BC_fair = AB + AC - 2*X_est

        A_est = X_est
        B_est = AB - A_est
        C_est = AC - A_est

    elif role == "B":
        AB_fair = AC + 2*X_est - BC
        BC_fair = AC + 2*X_est - AB
        AC_fair = AB + BC - 2*X_est

        B_est = X_est
        A_est = AB - B_est
        C_est = BC - B_est

    elif role == "C":
        AC_fair = AB + 2*X_est - BC
        BC_fair = AB + 2*X_est - AC
        AB_fair = AC + BC - 2*X_est

        C_est = X_est
        A_est = AC - C_est
        B_est = BC - C_est

    else:
        raise ValueError("Role must be 'A', 'B', or 'C'")

    # ---------- SIGNALS ----------

    s_AB = signal("AB", AB, AB_fair)
    s_AC = signal("AC", AC, AC_fair)
    s_BC = signal("BC", BC, BC_fair)

    # ---------- OUTPUT ----------

    print("\n==============================")
    print("PRIVATE ESTIMATE")
    print("==============================")
    print(f"{role} ≈ {X_est:.1f}")

    print("\n==============================")
    print("IMPLIED VALUES")
    print("==============================")
    print(f"A ≈ {A_est:.1f}")
    print(f"B ≈ {B_est:.1f}")
    print(f"C ≈ {C_est:.1f}")

    print("\n==============================")
    print("FAIR VALUES")
    print("==============================")
    print(f"AB fair ≈ {AB_fair:.1f}")
    print(f"AC fair ≈ {AC_fair:.1f}")
    print(f"BC fair ≈ {BC_fair:.1f}")

    print("\n==============================")
    print("ACTIONS")
    print("==============================")
    print(s_AB)
    print(s_AC)
    print(s_BC)

    print("\n==============================")
    print("CALLS")
    print("==============================")

    for s in [s_AB, s_AC, s_BC]:
        if "BUY" in s or "SELL" in s:
            print(s)

    print("==============================\n")


# ---------- EXAMPLE RUN ----------

if __name__ == "__main__":

    role = "C"  # change to A / B / C depending on assignment

    my_rolls = [2,8,6,6,2,6,6,1,2]

    AB_price = 73
    AC_price = 72
    BC_price = 84

    triplet_engine(role, my_rolls, AB_price, AC_price, BC_price)