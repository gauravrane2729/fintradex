"""Patch upstox.py — replace old calculated-strike option section with real API call."""
from pathlib import Path

f = Path("modules/upstox.py")
src = f.read_text(encoding="utf-8")

# Everything BEFORE the option section (up to and including the blank line before "# Option")
cut_at = src.find("\n# Option strike suggestion")
if cut_at == -1:
    # try alternate header
    cut_at = src.find("\n# Option contract")
if cut_at == -1:
    raise SystemExit("Could not locate option section in upstox.py")

before = src[:cut_at]

NEW_SECTION = '''

# ---------------------------------------------------------------------------
# Option contract lookup  (real strikes from Upstox /v2/option/contract)
# ---------------------------------------------------------------------------
def get_option_suggestion(token: str, instrument_key: str,
                          level: float, direction: str) -> dict | None:
    """
    Fetch real option contracts from Upstox /v2/option/contract,
    find the nearest CE (bull) or PE (bear) strike to the level,
    then fetch its live premium via market-quote/ltp.
    """
    if level <= 0:
        return None
    try:
        # Step 1: fetch all active contracts for the underlying
        r = requests.get(f"{BASE_URL}/option/contract",
                         params={"instrument_key": instrument_key},
                         headers=_h(token), timeout=15)
        if r.status_code != 200:
            print(f"[Options] /option/contract error {r.status_code}")
            return None

        contracts = r.json().get("data", [])
        if not contracts:
            return None

        # Step 2: use nearest available expiry + correct option type
        otype    = "CE" if direction == "bull" else "PE"
        expiries = sorted(set(c["expiry"] for c in contracts))
        expiry   = expiries[0]   # nearest expiry

        candidates = [c for c in contracts
                      if c["expiry"] == expiry and c["instrument_type"] == otype]
        if not candidates:
            return None

        # Step 3: find nearest real strike to the computed level
        if direction == "bull":
            # ATM/OTM CE: prefer strike at or just above level
            above = [c for c in candidates if c["strike_price"] >= level]
            best  = (min(above, key=lambda c: c["strike_price"]) if above
                     else min(candidates, key=lambda c: abs(c["strike_price"] - level)))
        else:
            # ATM/OTM PE: prefer strike at or just below level
            below = [c for c in candidates if c["strike_price"] <= level]
            best  = (max(below, key=lambda c: c["strike_price"]) if below
                     else min(candidates, key=lambda c: abs(c["strike_price"] - level)))

        opt_ikey   = best["instrument_key"]
        opt_strike = best["strike_price"]

        # Step 4: fetch live LTP for the selected option contract
        ltp = None
        try:
            r2 = requests.get(f"{BASE_URL}/market-quote/ltp",
                              params={"symbol": opt_ikey},
                              headers=_h(token), timeout=10)
            if r2.status_code == 200:
                for v in r2.json().get("data", {}).values():
                    val = float(v.get("last_price", 0))
                    if val > 0:
                        ltp = val
                    break
        except Exception:
            pass

        return {
            "strike":         int(opt_strike),
            "option_type":    otype,
            "expiry":         expiry,
            "ltp":            ltp,
            "instrument_key": opt_ikey,
        }

    except Exception as e:
        print(f"[Options] Error: {e}")
        return None
'''

patched = before + NEW_SECTION + "\n"
f.write_text(patched, encoding="utf-8")
print("Patched OK — new line count:", patched.count("\n"))
