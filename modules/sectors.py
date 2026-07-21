# -*- coding: utf-8 -*-
"""Sector → stock constituent mapping for cross-matching."""

SECTOR_STOCKS: dict[str, set] = {
    "NIFTY IT": {
        "TCS","INFY","HCLTECH","WIPRO","TECHM","LTIM","MPHASIS",
        "COFORGE","PERSISTENT","LTTS","OFSS","KPITTECH","TATAELXSI",
        "HEXAWARE","BSOFT","MASTEK","CYIENT","ZENSAR","RATEGAIN","BIRLASOFT","ECLERX",
    },
    "NIFTY BANK": {
        "HDFCBANK","ICICIBANK","KOTAKBANK","AXISBANK","SBIN","BANKBARODA",
        "FEDERALBNK","IDFCFIRSTB","INDUSINDBK","PNB","BANDHANBNK",
        "CANBK","AUBANK","RBLBANK","UNIONBANK","KARURVYSYA","DCBBANK",
        "CSBBANK","EQUITASBNK","UJJIVANSFB",
    },
    "NIFTY FINANCIAL SERVICES": {
        "HDFCBANK","ICICIBANK","KOTAKBANK","AXISBANK","SBIN",
        "BAJFINANCE","BAJAJFINSV","HDFCLIFE","SBILIFE","ICICIPRULI",
        "SBICARD","CHOLAFIN","MANAPPURAM","MUTHOOTFIN","M&MFIN",
        "SHRIRAMFIN","POONAWALLA","SUNDARMFIN","IDFCFIRSTB",
    },
    "NIFTY AUTO": {
        "MARUTI","TATAMOTORS","M&M","BAJAJ-AUTO","HEROMOTOCO",
        "EICHERMOT","TVSMOTOR","ASHOKLEY","MOTHERSON","BALKRISIND",
        "ENDURANCE","ESCORTS","BOSCHLTD","MRF","APOLLOTYRE",
        "CEATLTD","AMARAJABAT","EXIDEIND","SCHAEFFLER","SUNDRMFAST",
    },
    "NIFTY PHARMA": {
        "SUNPHARMA","DRREDDY","CIPLA","DIVISLAB","BIOCON",
        "LUPIN","AUROPHARMA","TORNTPHARM","ALKEM","GLENMARK",
        "ABBOTINDIA","PFIZER","IPCALAB","NATCOPHARM","GRANULES",
        "LALPATHLAB","METROPOLIS","THYROCARE","SYNGENE",
    },
    "NIFTY FMCG": {
        "HINDUNILVR","ITC","NESTLEIND","BRITANNIA","DABUR",
        "MARICO","COLPAL","GODREJCP","EMAMILTD","TATACONSUM",
        "UBL","RADICO","MCDOWELL-N","VARUNBEV","PGHH",
    },
    "NIFTY METAL": {
        "TATASTEEL","HINDALCO","JSWSTEEL","COALINDIA","VEDL",
        "NMDC","SAIL","HINDZINC","NATIONALUM","WELCORP",
        "APLAPOLLO","RATNAMANI","JINDALSAW","JSPL",
    },
    "NIFTY REALTY": {
        "DLF","GODREJPROP","OBEROIRLTY","PRESTIGE","BRIGADE",
        "PHOENIXLTD","SOBHA","MAHLIFE","KOLTEPATIL","LODHA","RAYMOND","NBCC","SUNTECK",
    },
    "NIFTY PSU BANK": {
        "SBIN","BANKBARODA","PNB","CANBK","UNIONBANK",
        "MAHABANK","BANKINDIA","UCOBANK","CENTRALBK","IOB","INDIANB",
    },
    "NIFTY PRIVATE BANK": {
        "HDFCBANK","ICICIBANK","KOTAKBANK","AXISBANK","INDUSINDBK",
        "FEDERALBNK","BANDHANBNK","IDFCFIRSTB","YESBANK","RBLBANK",
        "AUBANK","CSBBANK","KARURVYSYA","EQUITASBNK","UJJIVANSFB",
    },
    "NIFTY MEDIA": {
        "ZEEL","SUNTV","PVR","INOX","TVTODAY","NDTV","NETWORK18","TV18BRDCST","SAREGAMA","BALAJITELE",
    },
    "NIFTY OIL & GAS": {
        "RELIANCE","ONGC","BPCL","IOC","GAIL","HINDPETRO","OIL","MGL","IGL","PETRONET","GUJGASLTD",
    },
    "NIFTY HEALTHCARE INDEX": {
        "SUNPHARMA","DRREDDY","CIPLA","DIVISLAB","BIOCON","LUPIN",
        "AUROPHARMA","ALKEM","TORNTPHARM","GLENMARK","LALPATHLAB",
        "METROPOLIS","MAXHEALTH","FORTIS","APOLLOHOSP","SYNGENE",
    },
    "NIFTY CONSUMER DURABLES": {
        "TITAN","HAVELLS","VOLTAS","BLUESTAR","CROMPTON","WHIRLPOOL","BATAINDIA","AMBER","POLYCAB","VGUARD",
    },
    "NIFTY ENERGY": {
        "RELIANCE","ONGC","NTPC","POWERGRID","TATAPOWER","BPCL","IOC","GAIL","ADANIPOWER","TORNTPOWER","CESC","NHPC","SJVN",
    },
    "NIFTY INFRASTRUCTURE": {
        "LARSENTOUBRO","ADANIPORTS","ADANIENT","SIEMENS","ABB","THERMAX","CUMMINSIND","BHEL","NCC","KNRCON","PNCINFRA","IRB","IRCON","RVNL",
    },
    "NIFTY COMMODITIES": {
        "TATASTEEL","HINDALCO","JSWSTEEL","COALINDIA","VEDL","NMDC","SAIL","HINDZINC","NATIONALUM","RELIANCE","ONGC","BPCL","IOC","GAIL",
    },
    "NIFTY MNC": {
        "SIEMENS","ABB","HONAUT","3MINDIA","BOSCHLTD","GILLETTE","COLPAL","HINDUNILVR","NESTLEIND","PFIZER","ABBOTINDIA","GLAXO","SANOFI","ASIANPAINT","MARUTI","CUMMINSIND","SCHAEFFLER","SKFINDIA",
    },
    "NIFTY PSE": {
        "ONGC","COALINDIA","NTPC","POWERGRID","BPCL","IOC","GAIL","BHEL","OIL","HUDCO","IRFC","NHPC","SJVN","NBCC","IRCON","RVNL","BEL",
    },
    "NIFTY INDIA DIGITAL": {
        "INFY","TCS","HCLTECH","WIPRO","TECHM","LTIM","PERSISTENT","COFORGE","MPHASIS","NAUKRI","INDIAMART","JUSTDIAL","AFFLE","NAZARA",
    },
    "NIFTY INDIA MANUFACTURING": {
        "LARSENTOUBRO","TATAMOTORS","MARUTI","M&M","BAJAJ-AUTO","HEROMOTOCO","EICHERMOT","TATASTEEL","HINDALCO","JSWSTEEL","SIEMENS","ABB","HAVELLS","POLYCAB","DIXON","AMBER","BHEL",
    },
    "NIFTY CPSE": {
        "ONGC","COALINDIA","NTPC","POWERGRID","BPCL","IOC","GAIL","OIL","BHEL","HUDCO","IRFC","NHPC","SJVN","NBCC","BEL",
    },
    "NIFTY INDIA CONSUMPTION": {
        "HINDUNILVR","ITC","NESTLEIND","BRITANNIA","DABUR","MARICO","TITAN","ASIANPAINT","PIDILITIND","HAVELLS","VARUNBEV","TATACONSUM","RADICO","UBL","BATAINDIA",
    },
    "NIFTY CHEMICALS": {
        "PIDILITIND","DEEPAKNTR","AARTI","VINATI","NAVINFLUOR","FINEORG","ATUL","NOCIL","ALKYLAMINE","TATACHEM","GHCL",
    },
    "NIFTY CEMENT": {
        "ULTRACEMCO","SHREECEM","AMBUJACEM","ACC","DALMIACEM","RAMCOCEM","JKCEMENT","ORIENTCEM","JKLAKSHMI","HEIDELBERG",
    },
    "NIFTY INDIA DEFENCE": {
        "HAL","BEL","BEML","MIDHANI","MAZDOCK","COCHINSHIP","GRSE","DATAPATTNS","BHEL",
    },
    "NIFTY CAPITAL MARKETS": {
        "HDFCAMC","ICICIPRULI","SBIAMC","MOTILALOFS","ANGELONE","BAJFINANCE","SHRIRAMFIN","MUTHOOTFIN","CHOLAFIN",
    },
    "NIFTY SERVICES SECTOR": {
        "INFY","TCS","HCLTECH","WIPRO","TECHM","RELIANCE","HDFCBANK","ICICIBANK","AIRTEL","BAJFINANCE","KOTAKBANK",
    },
    "NIFTY EV & NEW AGE AUTOMOTIVE": {
        "TATAMOTORS","M&M","BAJAJ-AUTO","TVSMOTOR","HEROMOTOCO","OLECTRA","AMARARAJA","EXIDEIND","MOTHERSON","BOSCHLTD","BALKRISIND","CEATLTD","APOLLOTYRE",
    },
    "NIFTY MOBILITY": {
        "TATAMOTORS","M&M","BAJAJ-AUTO","MARUTI","EICHERMOT","TVSMOTOR","HEROMOTOCO","ASHOKLEY","ESCORTS","MOTHERSON","BALKRISIND","MRF","APOLLOTYRE","CEATLTD",
    },
    "NIFTY TRANSPORTATION & LOGISTICS": {
        "ADANIPORTS","CONCOR","ALLCARGO","BLUEDART","TCI","MAHLOG","VRL","TCIEXP",
    },
    "NIFTY HOUSING": {
        "HDFCBANK","LICHSGFIN","PNBHOUSING","CANFINHOME","AAVAS","APTUS","HOMEFIRST","GODREJPROP","DLF","OBEROIRLTY","PRESTIGE","BRIGADE",
    },
    "NIFTY CORE HOUSING": {
        "DLF","GODREJPROP","OBEROIRLTY","PRESTIGE","BRIGADE","PHOENIXLTD","SOBHA","LODHA","ULTRACEMCO","SHREECEM","AMBUJACEM","PIDILITIND","ASTRAL",
    },
    "NIFTY INDIA INTERNET": {
        "NAUKRI","INDIAMART","JUSTDIAL","AFFLE","NAZARA","CARTRADE","EASEMYTRIP","ZOMATO","POLICYBZR",
    },
    # ── New indices from heatmap ───────────────────────────────────────────
    "NIFTY FINANCIAL SERVICES 25/50": {
        "HDFCBANK","ICICIBANK","KOTAKBANK","AXISBANK","SBIN",
        "BAJFINANCE","BAJAJFINSV","HDFCLIFE","SBILIFE","ICICIPRULI",
        "SBICARD","CHOLAFIN","MANAPPURAM","MUTHOOTFIN","SHRIRAMFIN",
    },
    "NIFTY FINANCIAL SERVICES EX-BANK": {
        "BAJFINANCE","BAJAJFINSV","HDFCLIFE","SBILIFE","ICICIPRULI",
        "SBICARD","CHOLAFIN","MANAPPURAM","MUTHOOTFIN","SHRIRAMFIN",
        "POONAWALLA","SUNDARMFIN","ANGELONE","MOTILALOFS","HDFCAMC",
    },
    "NIFTY MIDSMALL HEALTHCARE": {
        "LALPATHLAB","METROPOLIS","MAXHEALTH","FORTIS","APOLLOHOSP",
        "THYROCARE","KRSNAA","VIJAYADIAG","IPCALAB","NATCOPHARM",
        "GRANULES","ALKEM","GLENMARK","TORNTPHARM","SYNGENE",
    },
    "NIFTY500 HEALTHCARE": {
        "SUNPHARMA","DRREDDY","CIPLA","DIVISLAB","BIOCON","LUPIN",
        "AUROPHARMA","ALKEM","TORNTPHARM","GLENMARK","LALPATHLAB",
        "METROPOLIS","MAXHEALTH","FORTIS","APOLLOHOSP","SYNGENE",
        "IPCALAB","NATCOPHARM","GRANULES","ABBOTINDIA","PFIZER",
    },
    "NIFTY MIDSMALL FINANCIAL SERVICES": {
        "CHOLAFIN","MANAPPURAM","MUTHOOTFIN","SHRIRAMFIN","POONAWALLA",
        "SUNDARMFIN","ANGELONE","MOTILALOFS","AUBANK","RBLBANK",
        "KARURVYSYA","EQUITASBNK","UJJIVANSFB","IDFCFIRSTB","FEDERALBNK",
    },
    "NIFTY MIDSMALL IT & TELECOM": {
        "COFORGE","PERSISTENT","LTTS","MPHASIS","KPITTECH","TATAELXSI",
        "BIRLASOFT","HEXAWARE","MASTEK","CYIENT","ZENSAR","RATEGAIN",
        "ECLERX","BSOFT","TANLA","INTELLECT","NEWGEN","ROUTE",
    },
}

def get_sector_for_stock(symbol: str) -> list[str]:
    """Return all sectors this stock belongs to."""
    result = []
    for sector, stocks in SECTOR_STOCKS.items():
        if symbol.upper() in stocks:
            result.append(sector)
    return result


# Cache for live NSE constituents so we don't re-fetch every call
_live_cache: dict[str, set] = {}
_live_cache_time: dict[str, float] = {}
_CACHE_TTL = 300   # seconds


def _fetch_nse_constituents(sector: str) -> set:
    """Fetch live index constituents from NSE API. Returns set of symbols."""
    import time, requests as _req
    now = time.time()
    if sector in _live_cache and now - _live_cache_time.get(sector, 0) < _CACHE_TTL:
        return _live_cache[sector]

    try:
        index_name = sector.replace(" ", "%20")
        url = f"https://www.nseindia.com/api/equity-stockIndices?index={index_name}"
        hdrs = {
            "User-Agent": "Mozilla/5.0",
            "Accept": "application/json",
            "Referer": "https://www.nseindia.com/market-data/live-market-indices",
        }
        r = _req.get(url, headers=hdrs, timeout=10)
        if r.status_code == 200:
            data = r.json().get("data", [])
            # First entry is usually the index itself; rest are constituents
            syms = {d["symbol"] for d in data if d.get("symbol")}
            _live_cache[sector] = syms
            _live_cache_time[sector] = now
            return syms
    except Exception as e:
        print(f"[Sectors] NSE fetch failed for {sector}: {e}")

    # Fall back to hardcoded map
    return SECTOR_STOCKS.get(sector, set())


def stocks_in_sector(stock_list: list[str], sector: str) -> list[str]:
    """Return stocks from stock_list that are constituents of sector.
    Uses live NSE data first, hardcoded map as fallback."""
    if not sector:
        return []
    # Try live constituents first
    live = _fetch_nse_constituents(sector)
    if live:
        return [s for s in stock_list if s in live]
    # Hardcoded fallback
    members = SECTOR_STOCKS.get(sector, set())
    return [s for s in stock_list if s in members] if members else []


def get_sector_for_stock(symbol: str) -> list[str]:
    """Return all sectors this stock belongs to."""
    result = []
    for sector, stocks in SECTOR_STOCKS.items():
        if symbol.upper() in stocks:
            result.append(sector)
    return result

def stocks_in_sector(stock_list: list[str], sector: str) -> list[str]:
    members = SECTOR_STOCKS.get(sector, set())
    return [s for s in stock_list if s in members] if members else []
