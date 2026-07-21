# -*- coding: utf-8 -*-
"""NSE Sectoral Heatmap fetcher"""
import time, requests

NSE_HOME    = "https://www.nseindia.com/"
NSE_HEAT    = "https://www.nseindia.com/market-data/live-market-indices"
NSE_API     = "https://www.nseindia.com/api/allIndices"

# Exact index names as returned by NSE API — matches the heatmap screenshot
SECTORAL_INDICES = {
    "NIFTY AUTO",
    "NIFTY BANK",
    "NIFTY FINANCIAL SERVICES",
    "NIFTY FINANCIAL SERVICES 25/50",
    "NIFTY FMCG",
    "NIFTY IT",
    "NIFTY MEDIA",
    "NIFTY METAL",
    "NIFTY PHARMA",
    "NIFTY PSU BANK",
    "NIFTY REALTY",
    "NIFTY PRIVATE BANK",
    "NIFTY HEALTHCARE INDEX",
    "NIFTY CONSUMER DURABLES",
    "NIFTY OIL & GAS",
    "NIFTY MIDSMALL HEALTHCARE",
    "NIFTY CHEMICALS",
    "NIFTY500 HEALTHCARE",
    "NIFTY FINANCIAL SERVICES EX-BANK",
    "NIFTY MIDSMALL FINANCIAL SERVICES",
    "NIFTY MIDSMALL IT & TELECOM",
    "NIFTY CEMENT",
    "NIFTY REITS & REALTY",
}



def make_session():
    s = requests.Session()
    s.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Connection": "keep-alive",
    })
    for url in [NSE_HOME, NSE_HEAT]:
        try:
            s.get(url, timeout=20)
            time.sleep(2)
        except Exception:
            pass
    s.headers.update({
        "Accept": "application/json, text/plain, */*",
        "Referer": NSE_HEAT,
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-origin",
    })
    return s

def fetch_sectors(session):
    """Returns list of dicts sorted best→worst."""
    try:
        r = session.get(NSE_API, timeout=20)
        if r.status_code != 200 or not r.text.strip():
            return []
        out = []
        for rec in r.json().get("data", []):
            name = rec.get("index", "")
            if name not in SECTORAL_INDICES:
                continue
            try:
                pct = float(rec.get("percentChange", 0))
            except (ValueError, TypeError):
                continue
            out.append({
                "name": name,
                "pct":  round(pct, 2),
                "last": float(rec.get("last", 0) or 0),
                "chg":  float(rec.get("variation", 0) or 0),
                "open": float(rec.get("open", 0) or 0),
                "high": float(rec.get("high", 0) or 0),
                "low":  float(rec.get("low", 0) or 0),
            })
        return sorted(out, key=lambda x: x["pct"], reverse=True)
    except Exception as e:
        print(f"[NSE] fetch error: {e}")
        return []
