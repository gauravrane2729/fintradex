# -*- coding: utf-8 -*-
"""ChartInk scanner — bullish + bearish breakout scans"""
import re, requests

CHARTINK_API          = "https://chartink.com/screener/process"
CHARTINK_BULL_PAGE    = "https://chartink.com/screener/stock-breakout-290"
CHARTINK_BEAR_PAGE    = "https://chartink.com/screener/stock-breakout-bearish-2"

SCAN_BULLISH = (
    "( {33489} ( [0] 5 minute close > [=1] 5 minute high + "
    "( square root( [=1] 5 minute high ) * 0.2611 ) "
    "and daily close > 400 and daily close < 3000 ) )"
)
SCAN_BEARISH = (
    "( {33489} ( [0] 5 minute close < [=1] 5 minute low - "
    "( square root( [=1] 5 minute low ) * 0.2611 ) "
    "and daily close > 400 and daily close < 3000 ) )"
)

def make_session():
    s = requests.Session()
    s.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,*/*;q=0.9",
    })
    r = s.get(CHARTINK_BULL_PAGE, timeout=20)
    m = re.search(r'<meta name="csrf-token" content="([^"]+)"', r.text)
    csrf = m.group(1) if m else ""
    return s, csrf

def _run_scan(session, csrf, clause, referer):
    session.headers.update({
        "Accept":           "application/json, text/javascript, */*; q=0.01",
        "Content-Type":     "application/x-www-form-urlencoded; charset=UTF-8",
        "X-Requested-With": "XMLHttpRequest",
        "X-CSRF-TOKEN":     csrf,
        "Referer":          referer,
    })
    try:
        r = session.post(CHARTINK_API, data={"scan_clause": clause}, timeout=25)
        if r.status_code != 200:
            return []
        items = r.json().get("data", [])
        return [
            {
                "symbol": s.get("nsecode", "").strip(),
                "name":   s.get("name", ""),
                "close":  float(s.get("close", 0) or 0),
            }
            for s in items if s.get("nsecode")
        ]
    except Exception as e:
        print(f"[ChartInk] scan error: {e}")
        return []

def fetch_bullish(session, csrf):
    return _run_scan(session, csrf, SCAN_BULLISH, CHARTINK_BULL_PAGE)

def fetch_bearish(session, csrf):
    return _run_scan(session, csrf, SCAN_BEARISH, CHARTINK_BEAR_PAGE)
