# -*- coding: utf-8 -*-
"""
Upstox API v2 client
- Instrument key lookup (tries CDN download, falls back to hardcoded map)
- Live quotes  (LTP)
- Historical 5-min candles
- Option chain (nearest expiry, nearest strike)
"""
import io, gzip, csv, json, math, requests
from datetime import datetime, timedelta, date
from pathlib import Path
from zoneinfo import ZoneInfo

IST        = ZoneInfo("Asia/Kolkata")
BASE_URL   = "https://api.upstox.com/v2"
CACHE_FILE = Path(__file__).parent.parent / "instruments_cache.json"

_instruments: dict[str, str] = {}   # SYMBOL → instrument_key  (e.g. NSE_EQ|INE009A01021)

# ─────────────────────────────────────────────────────────────────────────────
# HARDCODED FALLBACK  (covers all major NSE F&O stocks)
# Format:  SYMBOL: instrument_key   (NSE_EQ|ISIN)
# ─────────────────────────────────────────────────────────────────────────────
HARDCODED: dict[str, str] = {
    "RELIANCE":    "NSE_EQ|INE002A01018",
    "INFY":        "NSE_EQ|INE009A01021",
    "TCS":         "NSE_EQ|INE467B01029",
    "HDFCBANK":    "NSE_EQ|INE040A01034",
    "ICICIBANK":   "NSE_EQ|INE090A01021",
    "WIPRO":       "NSE_EQ|INE075A01022",
    "AXISBANK":    "NSE_EQ|INE238A01034",
    "KOTAKBANK":   "NSE_EQ|INE237A01028",
    "SBIN":        "NSE_EQ|INE062A01020",
    "BAJFINANCE":  "NSE_EQ|INE296A01024",
    "SUNPHARMA":   "NSE_EQ|INE044A01036",
    "TATASTEEL":   "NSE_EQ|INE081A01020",
    "M&M":         "NSE_EQ|INE101A01026",
    "MARUTI":      "NSE_EQ|INE585B01010",
    "NTPC":        "NSE_EQ|INE733E01010",
    "POWERGRID":   "NSE_EQ|INE752E01010",
    "DRREDDY":     "NSE_EQ|INE089A01023",
    "LARSENTOUBRO":"NSE_EQ|INE018A01030",
    "HINDUNILVR":  "NSE_EQ|INE030A01027",
    "ITC":         "NSE_EQ|INE154A01025",
    "ASIANPAINT":  "NSE_EQ|INE021A01026",
    "BAJAJ-AUTO":  "NSE_EQ|INE917I01010",
    "HEROMOTOCO":  "NSE_EQ|INE158A01026",
    "EICHERMOT":   "NSE_EQ|INE066A01021",
    "TATAMOTORS":  "NSE_EQ|INE155A01022",
    "TITAN":       "NSE_EQ|INE280A01028",
    "HCLTECH":     "NSE_EQ|INE860A01027",
    "TECHM":       "NSE_EQ|INE669C01036",
    "AIRTEL":      "NSE_EQ|INE397D01024",
    "COALINDIA":   "NSE_EQ|INE522F01014",
    "ONGC":        "NSE_EQ|INE213A01029",
    "BPCL":        "NSE_EQ|INE029A01011",
    "IOC":         "NSE_EQ|INE242A01010",
    "GAIL":        "NSE_EQ|INE129A01019",
    "HINDALCO":    "NSE_EQ|INE038A01020",
    "JSWSTEEL":    "NSE_EQ|INE019A01038",
    "VEDL":        "NSE_EQ|INE205A01025",
    "NMDC":        "NSE_EQ|INE584A01023",
    "SAIL":        "NSE_EQ|INE114A01011",
    "HINDZINC":    "NSE_EQ|INE267A01025",
    "ADANIENT":    "NSE_EQ|INE423A01024",
    "ADANIPORTS":  "NSE_EQ|INE742F01042",
    "BAJAJFINSV":  "NSE_EQ|INE918I01026",
    "HDFCLIFE":    "NSE_EQ|INE795G01014",
    "SBILIFE":     "NSE_EQ|INE123W01016",
    "ICICIPRULI":  "NSE_EQ|INE726G01019",
    "CHOLAFIN":    "NSE_EQ|INE121A01024",
    "MUTHOOTFIN":  "NSE_EQ|INE414G01012",
    "SHRIRAMFIN":  "NSE_EQ|INE721A01013",
    "MANAPPURAM":  "NSE_EQ|INE522D01027",
    "DIVISLAB":    "NSE_EQ|INE361B01024",
    "BIOCON":      "NSE_EQ|INE376G01013",
    "CIPLA":       "NSE_EQ|INE059A01026",
    "LUPIN":       "NSE_EQ|INE326A01037",
    "AUROPHARMA":  "NSE_EQ|INE406A01037",
    "TORNTPHARM":  "NSE_EQ|INE685A01028",
    "ALKEM":       "NSE_EQ|INE540L01014",
    "GLENMARK":    "NSE_EQ|INE935A01035",
    "IPCALAB":     "NSE_EQ|INE571A01020",
    "LALPATHLAB":  "NSE_EQ|INE600L01024",
    "METROPOLIS":  "NSE_EQ|INE112L01020",
    "APOLLOHOSP":  "NSE_EQ|INE437A01024",
    "MAXHEALTH":   "NSE_EQ|INE027H01010",
    "FORTIS":      "NSE_EQ|INE061F01013",
    "SYNGENE":     "NSE_EQ|INE398R01022",
    "DLF":         "NSE_EQ|INE271C01023",
    "GODREJPROP":  "NSE_EQ|INE484J01027",
    "OBEROIRLTY":  "NSE_EQ|INE093I01010",
    "PRESTIGE":    "NSE_EQ|INE811K01011",
    "BRIGADE":     "NSE_EQ|INE791I01019",
    "PHOENIXLTD":  "NSE_EQ|INE484A01027",
    "SOBHA":       "NSE_EQ|INE671H01015",
    "LODHA":       "NSE_EQ|INE670K01029",
    "NBCC":        "NSE_EQ|INE095N01031",
    "PNB":         "NSE_EQ|INE160A01022",
    "BANKBARODA":  "NSE_EQ|INE028A01039",
    "CANBK":       "NSE_EQ|INE476A01022",
    "UNIONBANK":   "NSE_EQ|INE692A01016",
    "FEDERALBNK":  "NSE_EQ|INE171A01029",
    "IDFCFIRSTB":  "NSE_EQ|INE092T01019",
    "INDUSINDBK":  "NSE_EQ|INE095A01012",
    "BANDHANBNK":  "NSE_EQ|INE545U01014",
    "AUBANK":      "NSE_EQ|INE949L01017",
    "RBLBANK":     "NSE_EQ|INE976G01028",
    "YESBANK":     "NSE_EQ|INE528G01035",
    "KARURVYSYA":  "NSE_EQ|INE036D01028",
    "EQUITASBNK":  "NSE_EQ|INE063P01022",
    "UJJIVANSFB":  "NSE_EQ|INE334L01012",
    "TVSMOTOR":    "NSE_EQ|INE494B01023",
    "ASHOKLEY":    "NSE_EQ|INE208A01029",
    "MOTHERSON":   "NSE_EQ|INE775A01035",
    "BALKRISIND":  "NSE_EQ|INE787D01026",
    "ESCORTS":     "NSE_EQ|INE206A01030",
    "BOSCHLTD":    "NSE_EQ|INE323A01026",
    "MRF":         "NSE_EQ|INE883A01011",
    "APOLLOTYRE":  "NSE_EQ|INE438A01022",
    "CEATLTD":     "NSE_EQ|INE482A01020",
    "EXIDEIND":    "NSE_EQ|INE302A01020",
    "TATAELXSI":   "NSE_EQ|INE670A01012",
    "LTIM":        "NSE_EQ|INE214T01019",
    "LTTS":        "NSE_EQ|INE010V01017",
    "MPHASIS":     "NSE_EQ|INE356A01018",
    "COFORGE":     "NSE_EQ|INE591G01017",
    "PERSISTENT":  "NSE_EQ|INE262H01021",
    "KPITTECH":    "NSE_EQ|INE135C01020",
    "OFSS":        "NSE_EQ|INE881D01027",
    "BIRLASOFT":   "NSE_EQ|INE836A01035",
    "HAVELLS":     "NSE_EQ|INE176B01034",
    "POLYCAB":     "NSE_EQ|INE455K01017",
    "VOLTAS":      "NSE_EQ|INE226A01021",
    "BLUESTAR":    "NSE_EQ|INE386A01015",
    "CROMPTON":    "NSE_EQ|INE299U01018",
    "AMBER":       "NSE_EQ|INE371P01015",
    "TITAN":       "NSE_EQ|INE280A01028",
    "BATAINDIA":   "NSE_EQ|INE176A01028",
    "PIDILITIND":  "NSE_EQ|INE318A01026",
    "NESTLEIND":   "NSE_EQ|INE239A01024",
    "BRITANNIA":   "NSE_EQ|INE216A01030",
    "DABUR":       "NSE_EQ|INE016A01026",
    "MARICO":      "NSE_EQ|INE196A01026",
    "COLPAL":      "NSE_EQ|INE259A01022",
    "GODREJCP":    "NSE_EQ|INE102D01028",
    "EMAMILTD":    "NSE_EQ|INE548C01032",
    "TATACONSUM":  "NSE_EQ|INE192A01025",
    "VARUNBEV":    "NSE_EQ|INE200M01013",
    "UBL":         "NSE_EQ|INE686F01025",
    "ZOMATO":      "NSE_EQ|INE758T01015",
    "NAUKRI":      "NSE_EQ|INE663F01024",
    "IRCTC":       "NSE_EQ|INE335Y01020",
    "IRFC":        "NSE_EQ|INE053F01010",
    "RVNL":        "NSE_EQ|INE415G01027",
    "HAL":         "NSE_EQ|INE066F01012",
    "BEL":         "NSE_EQ|INE263A01024",
    "BEML":        "NSE_EQ|INE258A01016",
    "COCHINSHIP":  "NSE_EQ|INE704P01017",
    "SIEMENS":     "NSE_EQ|INE003A01024",
    "ABB":         "NSE_EQ|INE117A01022",
    "THERMAX":     "NSE_EQ|INE152A01029",
    "CUMMINSIND":  "NSE_EQ|INE298A01020",
    "BHEL":        "NSE_EQ|INE257A01026",
    "SCHAEFFLER":  "NSE_EQ|INE513A01014",
    "ULTRACEMCO":  "NSE_EQ|INE481G01011",
    "SHREECEM":    "NSE_EQ|INE070A01015",
    "AMBUJACEM":   "NSE_EQ|INE079A01024",
    "ACC":         "NSE_EQ|INE012A01025",
    "DALMIACEM":   "NSE_EQ|INE495H01010",
    "DEEPAKNTR":   "NSE_EQ|INE288B01029",
    "TATACHEM":    "NSE_EQ|INE092A01019",
    "HDFCAMC":     "NSE_EQ|INE127D01025",
    "ANGELONE":    "NSE_EQ|INE732I01013",
    "MOTILALOFS":  "NSE_EQ|INE338A01022",
    "CONCOR":      "NSE_EQ|INE111A01025",
    "ADANIPOWER":  "NSE_EQ|INE814H01011",
    "TATAPOWER":   "NSE_EQ|INE245A01021",
    "TORNTPOWER":  "NSE_EQ|INE813H01021",
    "CESC":        "NSE_EQ|INE033A01011",
    "NHPC":        "NSE_EQ|INE848E01016",
    "SJVN":        "NSE_EQ|INE002L01015",
    "MGL":         "NSE_EQ|INE767H01010",
    "IGL":         "NSE_EQ|INE203G01027",
    "PETRONET":    "NSE_EQ|INE347G01014",
    "AFFLE":       "NSE_EQ|INE00WC01019",
    "INDIAMART":   "NSE_EQ|INE065I01013",
    "JUSTDIAL":    "NSE_EQ|INE599M01018",
    "NAZARA":      "NSE_EQ|INE418O01013",
    "POLICYBZR":   "NSE_EQ|INE417T01026",
    "GRASIM":      "NSE_EQ|INE047A01021",
    "ASTRAL":      "NSE_EQ|INE006I01046",
    "RAYMOND":     "NSE_EQ|INE301A01014",
}

def get_ltp_bulk(token: str, keys: list) -> dict:
    if not keys:
        return {}
    try:
        import requests
        r = requests.get("https://api.upstox.com/v2/market-quote/ltp",
                         params={"symbol": ",".join(keys)},
                         headers=_h(token), timeout=15)
        if r.status_code != 200:
            print(f"[Upstox] bulk LTP {r.status_code}: {r.text[:200]}")
            return {}
        result = {}
        for _resp_key, v in r.json().get("data", {}).items():
            itoken = v.get("instrument_token", "")
            ltp    = float(v.get("last_price", 0))
            if itoken in keys:
                result[itoken] = ltp
        return result
    except Exception as e:
        print(f"[Upstox] bulk LTP error: {e}")
        return {}

def load_instruments():
    print("[Upstox] Using hardcoded instrument map (168 stocks).")
    global _instruments
    if not _instruments:
        _instruments = HARDCODED.copy()

def get_instrument_key(symbol: str) -> str | None:
    sym = symbol.upper()
    key = _instruments.get(sym)
    if not key:
        key = HARDCODED.get(sym)
    return key

def _h(token: str) -> dict:
    return {"Authorization": f"Bearer {token}", "Accept": "application/json"}

def get_ltp(token: str, instrument_key: str) -> float | None:
    try:
        import requests
        r = requests.get("https://api.upstox.com/v2/market-quote/ltp",
                         params={"symbol": instrument_key},
                         headers=_h(token), timeout=10)
        if r.status_code != 200:
            return None
        for v in r.json().get("data", {}).values():
            return float(v.get("last_price", 0))
    except Exception as e:
        print(f"[Upstox] LTP error {instrument_key}: {e}")
    return None

def _agg_block(candles: list) -> dict:
    opens  = [float(c[1]) for c in candles]
    highs  = [float(c[2]) for c in candles]
    lows   = [float(c[3]) for c in candles]
    closes = [float(c[4]) for c in candles]
    vols   = [int(c[5])   for c in candles]
    return {
        "time":   candles[0][0],
        "open":   opens[0],
        "high":   max(highs),
        "low":    min(lows),
        "close":  closes[-1],
        "volume": sum(vols),
    }

def get_candles_today(token: str, instrument_key: str) -> list:
    import requests
    enc = requests.utils.quote(instrument_key, safe="")
    url = f"https://api.upstox.com/v2/historical-candle/intraday/{enc}/1minute"
    try:
        r = requests.get(url, headers=_h(token), timeout=15)
        if r.status_code != 200:
            return []
        raw = r.json().get("data", {}).get("candles", [])
        raw_asc = list(reversed(raw))
        five_min = []
        block = []
        prev_slot = None
        for c in raw_asc:
            ts_str = c[0]
            try:
                from datetime import datetime
                ts  = datetime.fromisoformat(ts_str)
                slot = ts.hour * 60 + (ts.minute // 5) * 5
                if prev_slot is None:
                    prev_slot = slot
                if slot != prev_slot:
                    if block:
                        five_min.append(_agg_block(block))
                    block = []
                    prev_slot = slot
                block.append(c)
            except Exception:
                pass
        if block:
            five_min.append(_agg_block(block))
        return five_min
    except Exception as e:
        print(f"[Upstox] get_candles_today error: {e}")
        return []

def get_first_5min_candle(token: str, instrument_key: str) -> dict | None:
    candles = get_candles_today(token, instrument_key)
    if candles:
        return candles[0]
    return None

def get_option_suggestion(token: str, instrument_key: str,
                          level: float, direction: str) -> dict | None:
    if level <= 0:
        return None
    try:
        import requests
        r = requests.get("https://api.upstox.com/v2/option/contract",
                         params={"instrument_key": instrument_key},
                         headers=_h(token), timeout=15)
        if r.status_code != 200:
            return None

        contracts = r.json().get("data", [])
        if not contracts:
            return None

        otype    = "CE" if direction == "bull" else "PE"
        expiries = sorted(set(c["expiry"] for c in contracts))
        if not expiries: return None
        expiry   = expiries[0]

        candidates = [c for c in contracts
                      if c["expiry"] == expiry and c["instrument_type"] == otype]
        if not candidates:
            return None

        if direction == "bull":
            above = [c for c in candidates if c["strike_price"] >= level]
            best  = min(above, key=lambda c: c["strike_price"]) if above else                     min(candidates, key=lambda c: abs(c["strike_price"] - level))
        else:
            below = [c for c in candidates if c["strike_price"] <= level]
            best  = max(below, key=lambda c: c["strike_price"]) if below else                     min(candidates, key=lambda c: abs(c["strike_price"] - level))

        opt_ikey   = best["instrument_key"]
        opt_strike = int(best["strike_price"])

        ltp = None
        try:
            r2 = requests.get("https://api.upstox.com/v2/market-quote/ltp",
                              params={"symbol": opt_ikey},
                              headers=_h(token), timeout=10)
            if r2.status_code == 200:
                for v in r2.json().get("data", {}).values():
                    ltp_val = float(v.get("last_price", 0))
                    if ltp_val > 0:
                        ltp = ltp_val
                    break
        except Exception:
            pass

        return {
            "strike":         int(opt_strike),
            "option_type":    otype,
            "expiry":         expiry,
            "ltp":            ltp,
            "instrument_key": opt_ikey,
            "lot_size":       int(best.get("lot_size") or best.get("minimum_lot") or 1),
        }

    except Exception as e:
        print(f"[Options] Error: {e}")
        return None
