# -*- coding: utf-8 -*-
"""
Strategy logic:
  Bullish: buy_level = prev_high + sqrt(prev_high) * 0.2611
           Retest: price dropped back within 0.3% of buy_level from above
  Bearish: sell_level = prev_low - sqrt(prev_low) * 0.2611
           Retest: price bounced back within 0.3% of sell_level from below
"""
import math
from datetime import datetime
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")

RETEST_BAND = 0.003   # 0.3% tolerance for "retest"

# ─── Level calculation ────────────────────────────────────────────────────────
def calc_buy_level(high: float) -> float:
    return round(high + math.sqrt(high) * 0.2611, 2)

def calc_sell_level(low: float) -> float:
    return round(low - math.sqrt(low) * 0.2611, 2)


# ─── Stock watcher (state machine) ───────────────────────────────────────────
class StockWatcher:
    """
    States:
        WAITING     → waiting for prev candle data / level calculation
        WATCHING    → level set, monitoring for breakout (ChartInk already confirmed break)
        RETESTING   → retest detected → alert fired
        ALERTED     → alert has been fired, keep updating LTP
    """
    STATUS_WAITING   = "WAITING"
    STATUS_WATCHING  = "WATCHING"
    STATUS_RETESTING = "RETESTING"
    STATUS_ALERTED   = "ALERTED"

    def __init__(self, symbol: str, direction: str, close: float, sector_name: str = "", sector_rank: int = 0):
        self.symbol     = symbol
        self.direction  = direction   # "bull" or "bear"
        self.close      = close       # ChartInk close at time of detection
        self.sector_name = sector_name
        self.sector_rank = sector_rank
        self.level      = 0.0         # buy or sell level (set after candle fetch)
        self.opening_high = 0.0       # 9:15-9:20 candle high
        self.opening_low  = 0.0       # 9:15-9:20 candle low
        self.opening_candle_time = "09:15"
        self.ltp        = close
        self.prev_ltp   = close
        self.pct_from_level = 0.0

        self.status           = self.STATUS_WAITING
        self.option           = None        # CE/PE suggestion (set only at retest)
        self.option_buy_price = None        # LTP locked at retest
        self.option_target    = None        # buy * 1.26
        self.option_sl        = None        # buy * 0.74
        self._peak            = close
        
        self.added_at = datetime.now(IST).strftime("%H:%M:%S")
        self.alerted_at = None

    def set_levels(self, opening_high: float, opening_low: float):
        """Set buy/sell level from day's first 5-min candle (9:15-9:20)."""
        self.opening_high = opening_high
        self.opening_low  = opening_low
        if self.direction == "bull":
            self.level = calc_buy_level(opening_high)   # use opening HIGH
        else:
            self.level = calc_sell_level(opening_low)   # use opening LOW
        self.status = self.STATUS_WATCHING

    def update_ltp(self, ltp: float) -> bool:
        """
        Update latest LTP, track peak/trough, and detect retest.
        Returns True if a new retest triggered on this tick.
        """
        self.prev_ltp = self.ltp
        self.ltp      = ltp

        if self.level == 0 or self.status in (self.STATUS_RETESTING, self.STATUS_ALERTED):
            return False

        dist = (ltp - self.level) / self.level if self.level else 0
        self.pct_from_level = round(dist * 100, 2)

        if self.direction == "bull":
            # Track peak above level
            if ltp > self.level:
                self._peak = max(self._peak, ltp)

            # Retest: has been above level, now touching level from above
            if self._peak > self.level * 1.001:
                if abs(ltp - self.level) / self.level <= RETEST_BAND and ltp >= self.level * 0.997:
                    self.status     = self.STATUS_RETESTING
                    self.alerted_at = datetime.now(IST).strftime("%H:%M:%S")
                    return True

        else:  # bear
            # Track trough below level
            if ltp < self.level:
                self._peak = min(self._peak, ltp)

            # Retest: has been below level, now touching level from below
            if self._peak < self.level * 0.999:
                if abs(ltp - self.level) / self.level <= RETEST_BAND and ltp <= self.level * 1.003:
                    self.status     = self.STATUS_RETESTING
                    self.alerted_at = datetime.now(IST).strftime("%H:%M:%S")
                    return True
        return False

    def to_dict(self) -> dict:
        return {
            "symbol":            self.symbol,
            "direction":         self.direction,
            "level":             self.level,
            "opening_high":      self.opening_high,
            "opening_low":       self.opening_low,
            "opening_time":      self.opening_candle_time,
            "ltp":               self.ltp,
            "pct_from_level":    self.pct_from_level,
            "status":            self.status,
            "option":            self.option,
            "option_buy_price":  self.option_buy_price,
            "option_target":     self.option_target,
            "option_sl":         self.option_sl,
            "added_at":          self.added_at,
            "alerted_at":        self.alerted_at
        }