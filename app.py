# -*- coding: utf-8 -*-
"""
Trading Dashboard — Flask + SocketIO server
Run:  python app.py
Open: http://localhost:5000
"""
import sys, io, os, json, time, threading
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_socketio import SocketIO

# ── Project modules ───────────────────────────────────────────────────────────
from modules import nse as nse_mod
from modules import chartink as ci_mod
from modules import upstox as upstox_mod
from modules import strategy as strat
from modules.sectors import stocks_in_sector

# ── Flask setup ───────────────────────────────────────────────────────────────
BASE_DIR    = Path(__file__).parent
CONFIG_FILE = BASE_DIR / "config.json"

app       = Flask(__name__)
app.secret_key = "td-secret-key-2026"
socketio  = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

IST          = ZoneInfo("Asia/Kolkata")
MARKET_START = (9, 20)
MARKET_END   = (15, 30)
INTERVAL     = 5   # minutes

# ── Shared state ──────────────────────────────────────────────────────────────
state = {
    "sectors":      [],          # [{name, pct, last, chg, ...}]
    "dg_name":      "—",         # darkest green sector
    "dg_pct":       0.0,
    "dr_name":      "—",         # darkest red sector
    "dr_pct":       0.0,
    "bull_raw":     [],          # [{symbol, name, close}] from ChartInk
    "bear_raw":     [],
    "bull_match":   [],          # symbols matching darkest green
    "bear_match":   [],          # symbols matching darkest red
    "watchers":     {},          # symbol → StockWatcher  (ALL watched stocks)
    "alerts":       [],          # [{time, symbol, direction, level, ltp, option}]
    "scan_num":     0,
    "last_scan":    "—",
    "next_scan":    "—",
    "upstox_ok":    False,
    "market_open":  False,
}
state_lock = threading.Lock()

# ── Config helpers ────────────────────────────────────────────────────────────
def load_config() -> dict:
    if CONFIG_FILE.exists():
        return json.loads(CONFIG_FILE.read_text())
    return {"upstox_token": ""}

def save_config(cfg: dict):
    CONFIG_FILE.write_text(json.dumps(cfg, indent=2))

cfg = load_config()

# ── Sessions (initialised once, refreshed periodically) ──────────────────────
nse_session  = None
ci_session   = None
ci_csrf      = ""

def init_nse_session():
    global nse_session
    print("[NSE] Initialising session...")
    nse_session = nse_mod.make_session()
    print("[NSE] Session ready.")

def init_ci_session():
    global ci_session, ci_csrf
    print("[ChartInk] Initialising session...")
    ci_session, ci_csrf = ci_mod.make_session()
    print("[ChartInk] Session ready.")


# ── Next clock-aligned 5-min mark ────────────────────────────────────────────
def next_scan_dt() -> datetime:
    now = datetime.now(IST)
    rem = now.minute % INTERVAL
    add = (INTERVAL - rem) if rem else INTERVAL
    return (now + timedelta(minutes=add)).replace(second=0, microsecond=0)


# ── Watcher management ───────────────────────────────────────────────────────
def add_watcher(symbol: str, direction: str, close: float):
    """Add a new stock to the watch list (if not already there)."""
    with state_lock:
        key = f"{symbol}_{direction}"
        if key not in state["watchers"]:
            w = strat.StockWatcher(symbol, direction, close)
            state["watchers"][key] = w
            print(f"[Watcher] Added {symbol} ({direction})")
            # Fetch candle + set level in a background thread
            threading.Thread(target=_fetch_level, args=(key, w), daemon=True).start()

def _fetch_level(key: str, watcher: strat.StockWatcher):
    """Fetch day's first 5-min candle (9:15-9:20) from Upstox and set buy/sell level."""
    token = cfg.get("upstox_token", "")
    if not token:
        print(f"[Watcher] No token — level cannot be set for {watcher.symbol}")
        return

    ikey = upstox_mod.get_instrument_key(watcher.symbol)
    if not ikey:
        print(f"[Watcher] No instrument key for {watcher.symbol}")
        return

    candle = upstox_mod.get_first_5min_candle(token, ikey)
    if candle:
        watcher.set_levels(candle["high"], candle["low"])
        watcher.opening_candle_time = str(candle["time"])[11:16]
        print(f"[Watcher] {watcher.symbol} ({watcher.direction}) "
              f"| Opening 9:15 candle H={candle['high']}  L={candle['low']}"
              f"| Level = {watcher.level:.2f}")
        # Option is fetched ONLY at retest — not here
    else:
        print(f"[Watcher] {watcher.symbol} — could not fetch opening candle")



# ── Price polling loop ────────────────────────────────────────────────────────
def price_poll_loop():
    """Runs continuously; polls Upstox for live prices every 15s."""
    while True:
        time.sleep(15)
        token = cfg.get("upstox_token", "")
        if not token:
            continue

        with state_lock:
            watchers_snap = dict(state["watchers"])

        if not watchers_snap:
            continue

        # Collect instrument keys
        ikey_map = {}   # ikey → [watcher_key, ...]
        for wkey, w in watchers_snap.items():
            ikey = upstox_mod.get_instrument_key(w.symbol)
            if ikey:
                ikey_map.setdefault(ikey, []).append(wkey)

        if not ikey_map:
            continue

        ltps = upstox_mod.get_ltp_bulk(token, list(ikey_map.keys()))

        new_alerts = []
        with state_lock:
            for ikey, wkeys in ikey_map.items():
                ltp = ltps.get(ikey)
                if ltp is None:
                    continue
                for wkey in wkeys:
                    w = state["watchers"].get(wkey)
                    if not w:
                        continue
                    fired = w.update_ltp(ltp)
                    if fired:
                        # Fetch option suggestion async
                        threading.Thread(
                            target=_fetch_option,
                            args=(wkey, w, ikey, token),
                            daemon=True
                        ).start()
                        alert = {
                            "time":       w.alerted_at,
                            "symbol":     w.symbol,
                            "direction":  w.direction,
                            "level":      w.level,
                            "ltp":        ltp,
                            "option":     None,
                        }
                        new_alerts.append(alert)
                        state["alerts"].insert(0, alert)
                        if len(state["alerts"]) > 50:
                            state["alerts"].pop()
        if new_alerts:
            socketio.emit("alert", new_alerts)

        # ── Poll live option LTP for RETESTING/ALERTED watchers ──────────
        opt_ikeys = {}   # opt_instrument_key -> wkey
        with state_lock:
            for wkey, w in state["watchers"].items():
                if (w.status in (w.STATUS_RETESTING, w.STATUS_ALERTED)
                        and w.option and w.option.get("instrument_key")):
                    opt_ikeys[w.option["instrument_key"]] = wkey

        if opt_ikeys:
            opt_ltps = upstox_mod.get_ltp_bulk(token, list(opt_ikeys.keys()))
            trade_alerts = []
            with state_lock:
                for opt_ikey, wkey in opt_ikeys.items():
                    w = state["watchers"].get(wkey)
                    if not w or not w.option:
                        continue
                    ltp_val = opt_ltps.get(opt_ikey)
                    if not ltp_val:
                        continue
                    w.option["ltp"] = ltp_val
                    if w.status == w.STATUS_ALERTED:
                        continue   # already closed
                    # Target hit (26% profit)
                    if w.option_target and ltp_val >= w.option_target:
                        w.status = w.STATUS_ALERTED
                        msg = (f"TARGET HIT {w.symbol} "
                               f"{w.option['strike']}{w.option['option_type']} "
                               f"@ {ltp_val:.2f} (buy {w.option_buy_price:.2f} "
                               f"tgt {w.option_target:.2f} +26%)")
                        print(f"[Trade] {msg}")
                        trade_alerts.append({"type": "target", "symbol": w.symbol,
                                             "msg": msg, "ltp": ltp_val})
                    # SL hit (26% loss)
                    elif w.option_sl and ltp_val <= w.option_sl:
                        w.status = w.STATUS_ALERTED
                        msg = (f"SL HIT {w.symbol} "
                               f"{w.option['strike']}{w.option['option_type']} "
                               f"@ {ltp_val:.2f} (buy {w.option_buy_price:.2f} "
                               f"sl {w.option_sl:.2f} -26%)")
                        print(f"[Trade] {msg}")
                        trade_alerts.append({"type": "sl", "symbol": w.symbol,
                                             "msg": msg, "ltp": ltp_val})
            if trade_alerts:
                socketio.emit("trade_alert", trade_alerts)
def _fetch_option(wkey: str, watcher: strat.StockWatcher, ikey: str, token: str):
    """Called at retest: fetch real CE/PE, lock buy price, set 26% target and 26% SL."""
    opt = upstox_mod.get_option_suggestion(token, ikey, watcher.level, watcher.direction)
    with state_lock:
        watcher.option = opt
        if opt and opt.get("ltp") and opt["ltp"] > 0:
            buy_price                = opt["ltp"]
            watcher.option_buy_price = round(buy_price, 2)
            watcher.option_target    = round(buy_price * 1.26, 2)
            watcher.option_sl        = round(buy_price * 0.74, 2)
            print(f"[Trade] {watcher.symbol} {opt['strike']}{opt['option_type']} "
                  f"BUY @ {buy_price:.2f} | TGT {watcher.option_target:.2f} | SL {watcher.option_sl:.2f}")
        # Update alert with option data
        for a in state["alerts"]:
            if a["symbol"] == watcher.symbol and a["option"] is None:
                a["option"] = opt
                break
    socketio.emit("prices", _get_watcher_data())
    socketio.emit("alerts_update", state["alerts"][:20])


def run_scan(scan_num: int):
    if scan_num % 24 == 0:
        init_ci_session()

    # ── NSE heatmap ───────────────────────────────────────────────────────
    try:
        sectors = nse_mod.fetch_sectors(nse_session)
        with state_lock:
            state["sectors"] = sectors
            if sectors:
                # Top 3 Gainers
                top3 = sectors[:3]
                state["top_sectors"] = [{"name": s["name"], "pct": s["pct"], "rank": i+1} for i, s in enumerate(top3)]
                # Top 3 Losers (bottom 3, sorted worst to best for rank 1, 2, 3)
                bot3 = sectors[-3:]
                bot3.reverse() # worst at index 0
                state["bot_sectors"] = [{"name": s["name"], "pct": s["pct"], "rank": i+1} for i, s in enumerate(bot3)]
        if sectors:
            print(f"[NSE] {len(sectors)} sectors | Top Green: {state['top_sectors'][0]['name']} | Top Red: {state['bot_sectors'][0]['name']}")
    except Exception as e:
        print(f"[NSE] Error: {e}")

    # ── ChartInk scans ────────────────────────────────────────────────────
    try:
        bull_raw = ci_mod.fetch_bullish(ci_session, ci_csrf)
        bear_raw = ci_mod.fetch_bearish(ci_session, ci_csrf)
        bull_syms = [s["symbol"] for s in bull_raw]
        bear_syms = [s["symbol"] for s in bear_raw]
        print(f"[ChartInk] Bull: {bull_syms}")
        print(f"[ChartInk] Bear: {bear_syms}")
        with state_lock:
            state["bull_raw"]   = bull_raw
            state["bear_raw"]   = bear_raw
            state["bull_match"] = stocks_in_sector(bull_syms, state["dg_name"])
            state["bear_match"] = stocks_in_sector(bear_syms, state["dr_name"])
    except Exception as e:
        print(f"[ChartInk] Error: {e}")
    # ── Add ONLY sector-matched stocks to watchlist ───────────────────────
    # Bull watchers: only stocks in Top Performing sector
    # Bear watchers: only stocks in Top Loser sector
    with state_lock:
        bull_raw_snap  = state["bull_raw"]
        bear_raw_snap  = state["bear_raw"]
        bull_match_set = set(state["bull_match"])   # stocks in top performing sector
        bear_match_set = set(state["bear_match"])   # stocks in top loser sector
        dg = state["dg_name"]
        dr = state["dr_name"]

    bull_added = [s for s in bull_raw_snap if s["symbol"] in bull_match_set]
    bear_added = [s for s in bear_raw_snap if s["symbol"] in bear_match_set]

    print(f"[Watcher] Bull sector ({dg}): {[s['symbol'] for s in bull_added]}")
    print(f"[Watcher] Bear sector ({dr}): {[s['symbol'] for s in bear_added]}")

    for s in bull_added:
        add_watcher(s["symbol"], "bull", s["close"])
    for s in bear_added:
        add_watcher(s["symbol"], "bear", s["close"])


    # ── Emit full update to all clients ──────────────────────────────────
    socketio.emit("full_update", {
        "state":    _safe_state(),
        "watchers": _get_watcher_data(),
        "alerts":   state["alerts"][:20],
    })


# ── Main scan loop ────────────────────────────────────────────────────────────
def scan_loop():
    global nse_session, ci_session, ci_csrf

    print("[Scanner] Starting...")
    init_nse_session()
    init_ci_session()

    # Load Upstox instruments cache
    try:
        upstox_mod.load_instruments()
        state["upstox_ok"] = True
    except Exception as e:
        print(f"[Upstox] Instrument load failed: {e}")

    scan_num = 0

    # ── IMMEDIATE first scan so dashboard populates right away ────────────
    state["market_open"] = True
    run_scan(scan_num := scan_num + 1)
    time.sleep(2)

    while True:
        now = datetime.now(IST)

        # Before market open — show countdown, don't scan
        if (now.hour, now.minute) < MARKET_START:
            nxt = datetime.now(IST).replace(hour=MARKET_START[0], minute=MARKET_START[1], second=0, microsecond=0)
            wait = (nxt - now).total_seconds()
            state["next_scan"]  = nxt.strftime("%H:%M")
            state["market_open"] = False
            socketio.emit("state_update", _safe_state())
            time.sleep(min(wait, 30))
            continue

        if (now.hour, now.minute) > MARKET_END:
            state["market_open"] = False
            state["next_scan"]   = "Market Closed"
            socketio.emit("state_update", _safe_state())
            time.sleep(60)
            continue

        state["market_open"] = True
        nxt = next_scan_dt()
        state["next_scan"] = nxt.strftime("%H:%M")

        # Wait until next 5-min mark, emitting countdown every second
        while True:
            secs_left = (nxt - datetime.now(IST)).total_seconds()
            if secs_left <= 0:
                break
            socketio.emit("countdown", {
                "next": nxt.strftime("%H:%M"),
                "secs": int(secs_left)
            })
            time.sleep(1)

        # ── Clock mark reached — run scan ─────────────────────────────────
        run_scan(scan_num := scan_num + 1)
        time.sleep(5)   # debounce before next loop iteration

def _get_watcher_data() -> dict:
    with state_lock:
        return {k: w.to_dict() for k, w in state["watchers"].items()}


def _safe_state() -> dict:
    """Thread-safe snapshot of top-level state (no watcher objects)."""
    with state_lock:
        return {
            "sectors":    state["sectors"],
            "top_sectors": state.get("top_sectors", []),
            "bot_sectors": state.get("bot_sectors", []),
            "bull_raw":   state["bull_raw"],
            "bear_raw":   state["bear_raw"],
            "bull_match": state["bull_match"],
            "bear_match": state["bear_match"],
            "scan_num":   state["scan_num"],
            "last_scan":  state["last_scan"],
            "next_scan":  state["next_scan"],
            "upstox_ok":  state["upstox_ok"],
            "market_open":state["market_open"],
            "has_token":  bool(cfg.get("upstox_token")),
        }


# ══════════════════════════════════════════════════════════════════════════════
# ROUTES
# ══════════════════════════════════════════════════════════════════════════════
@app.after_request
def add_header(r):
    r.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    r.headers["Pragma"] = "no-cache"
    r.headers["Expires"] = "0"
    r.headers["Access-Control-Allow-Origin"] = "*"
    r.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    r.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return r

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/settings", methods=["GET", "POST"])
def settings():
    global cfg
    if request.method == "POST":
        token = request.form.get("token", "").strip()
        cfg["upstox_token"] = token
        save_config(cfg)
        # Reload instruments if token provided
        if token:
            threading.Thread(target=upstox_mod.load_instruments, daemon=True).start()
        return redirect(url_for("index"))
    return render_template("settings.html", token=cfg.get("upstox_token", ""))

@app.route("/api/settings", methods=["POST", "OPTIONS"])
def api_settings():
    if request.method == "OPTIONS":
        return jsonify({"ok": True})
    global cfg
    token = request.form.get("token", "").strip()
    cfg["upstox_token"] = token
    save_config(cfg)
    if token:
        threading.Thread(target=upstox_mod.load_instruments, daemon=True).start()
    return jsonify({"ok": True})

@app.route("/api/state")
def api_state():
    return jsonify({
        "state":   _safe_state(),
        "watchers": _get_watcher_data(),
        "alerts":   state["alerts"][:20],
    })

@app.route("/api/clear_watchers", methods=["POST"])
def clear_watchers():
    with state_lock:
        state["watchers"] = {}
    socketio.emit("prices", [])
    return jsonify({"ok": True})

@app.route("/api/reload_instruments", methods=["POST"])
def reload_instruments():
    threading.Thread(target=lambda: upstox_mod.load_instruments(force=True), daemon=True).start()
    return jsonify({"ok": True})


# ── Socket.IO ─────────────────────────────────────────────────────────────────
@socketio.on("connect")
def on_connect():
    socketio.emit("full_update", {
        "state":    _safe_state(),
        "watchers": _get_watcher_data(),
        "alerts":   state["alerts"][:20],
    }, room=request.sid)

@socketio.on("request_state")
def on_request_state():
    socketio.emit("full_update", {
        "state":    _safe_state(),
        "watchers": _get_watcher_data(),
        "alerts":   state["alerts"][:20],
    }, room=request.sid)


# ══════════════════════════════════════════════════════════════════════════════
# STARTUP
# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    # Start scan loop in background
    scan_thread  = threading.Thread(target=scan_loop,       daemon=True)
    price_thread = threading.Thread(target=price_poll_loop, daemon=True)
    scan_thread.start()
    price_thread.start()

    print("\n" + "="*60)
    print("  TRADING DASHBOARD")
    print("  Open in browser: http://localhost:5000")
    print("  Settings:        http://localhost:5000/settings")
    print("="*60 + "\n")

    port = int(os.environ.get("PORT", 5000))
    socketio.run(app, host="0.0.0.0", port=port, debug=False, use_reloader=False, allow_unsafe_werkzeug=True)
