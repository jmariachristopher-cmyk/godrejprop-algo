"""
=============================================================
  9:40 CANDLE BREAKOUT + RETEST — STREAMLIT WEB APP
  Broker     : Upstox
  Instrument : GODREJPROP Futures (NSE F&O)
  Lots       : 4  |  Target: ₹32,000 per trade
  Host free  : https://streamlit.io
=============================================================
"""

import streamlit as st
import requests
import json
import time
import random
from datetime import datetime
from collections import deque

# ── Page config ───────────────────────────────────────────
st.set_page_config(
    page_title="GODREJPROP Algo | 9:40 Strategy",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Constants ─────────────────────────────────────────────
LOT_SIZE      = 475
LOTS          = 4
QUANTITY      = LOT_SIZE * LOTS       # 1900
TARGET_PER_LOT = 8000
TOTAL_TARGET  = TARGET_PER_LOT * LOTS # 32000
TARGET_POINTS = TARGET_PER_LOT / LOT_SIZE

# ── Custom CSS ────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&display=swap');

  html, body, [class*="css"] {
    font-family: 'Share Tech Mono', monospace;
    background-color: #060b14;
    color: #ddeeff;
  }
  .stApp { background-color: #060b14; }

  /* Metric cards */
  [data-testid="metric-container"] {
    background: #0b1422;
    border: 1px solid #1c2d45;
    border-radius: 8px;
    padding: 12px 16px;
  }
  [data-testid="metric-container"] label {
    color: #7a9ab5 !important;
    font-size: 11px !important;
    letter-spacing: 2px;
  }
  [data-testid="metric-container"] [data-testid="stMetricValue"] {
    font-size: 22px !important;
    font-weight: bold !important;
  }

  /* Sidebar */
  [data-testid="stSidebar"] {
    background-color: #07101e !important;
    border-right: 1px solid #1c2d45;
  }
  [data-testid="stSidebar"] * { color: #ddeeff !important; }

  /* Buttons */
  .stButton > button {
    background: #0d2a1a !important;
    color: #00e676 !important;
    border: 1px solid #00e676 !important;
    border-radius: 6px !important;
    font-family: 'Share Tech Mono', monospace !important;
    font-weight: bold !important;
    letter-spacing: 1px;
  }
  .stButton > button:hover {
    background: #1a3a2a !important;
  }

  /* Alert boxes */
  .alert-box {
    background: #0b1422;
    border-left: 3px solid #00e5ff;
    padding: 8px 14px;
    margin: 4px 0;
    border-radius: 0 6px 6px 0;
    font-size: 12px;
  }
  .alert-signal { border-color: #ffd700; }
  .alert-trade  { border-color: #00e676; }
  .alert-sl     { border-color: #ff5252; }
  .alert-target { border-color: #ffd700; color: #ffd700; }
  .alert-error  { border-color: #ff5252; color: #ff5252; }

  /* Status badge */
  .badge {
    display: inline-block;
    padding: 3px 12px;
    border-radius: 4px;
    font-size: 11px;
    font-weight: bold;
    letter-spacing: 2px;
  }
  .badge-green  { background:#0d2a1a; color:#00e676; border:1px solid #00e676; }
  .badge-yellow { background:#2a2000; color:#ffd700; border:1px solid #ffd700; }
  .badge-red    { background:#2a0d0d; color:#ff5252; border:1px solid #ff5252; }
  .badge-cyan   { background:#0a1e2a; color:#00e5ff; border:1px solid #00e5ff; }
  .badge-orange { background:#2a1400; color:#ff9800; border:1px solid #ff9800; }

  /* Header */
  .main-header {
    background: linear-gradient(90deg, #07101e, #0b1a2e);
    border: 1px solid #1c2d45;
    border-radius: 10px;
    padding: 20px 28px;
    margin-bottom: 16px;
  }

  /* Table rows */
  .trade-row {
    display: flex;
    justify-content: space-between;
    padding: 7px 14px;
    border-bottom: 1px solid #1c2d45;
    font-size: 13px;
  }
  .trade-row:nth-child(even) { background: #0e1a2e; }

  /* Progress bar */
  .prog-outer {
    background: #1c2d45;
    border-radius: 4px;
    height: 20px;
    width: 100%;
    margin: 6px 0;
  }
  .prog-inner {
    height: 20px;
    border-radius: 4px;
    background: linear-gradient(90deg, #00e676, #00e5ff);
    transition: width 0.5s;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 11px;
    font-weight: bold;
    color: #060b14;
  }

  input[type="text"], input[type="password"] {
    background: #0a1628 !important;
    color: #ddeeff !important;
    border: 1px solid #1c2d45 !important;
  }
  .stTextInput input, .stNumberInput input {
    background: #0a1628 !important;
    color: #ddeeff !important;
  }
  div[data-baseweb="select"] {
    background: #0a1628 !important;
  }
  .stTabs [data-baseweb="tab"] {
    background: #07101e;
    color: #7a9ab5;
    font-family: 'Share Tech Mono', monospace;
    letter-spacing: 1px;
  }
  .stTabs [aria-selected="true"] {
    background: #0b1422 !important;
    color: #00e5ff !important;
    border-bottom: 2px solid #00e5ff !important;
  }
</style>
""", unsafe_allow_html=True)

# ── Session state init ────────────────────────────────────
def init_state():
    defaults = {
        "access_token":  "",
        "api_key":       "",
        "api_secret":    "",
        "symbol_key":    "NSE_FO|GODREJPROP26MARFUT",
        "mode":          "PAPER",
        "algo_running":  False,
        "engine_state":  "WAITING_940",
        "candle_high":   None,
        "candle_low":    None,
        "direction":     None,
        "entry":         None,
        "sl":            None,
        "target":        None,
        "sw_high":       None,
        "sw_low":        None,
        "ltp":           None,
        "alerts":        [],
        "trade_log":     [],
        "price_history": [],
        "lots":          4,
        "lot_size":      LOT_SIZE,
        "target_rs":     TARGET_PER_LOT,
        "last_poll":     0,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()

# ── Load secrets if available (Streamlit Cloud) ───────────
try:
    if "upstox" in st.secrets:
        if not st.session_state.api_key:
            st.session_state.api_key    = st.secrets["upstox"].get("api_key", "")
        if not st.session_state.api_secret:
            st.session_state.api_secret = st.secrets["upstox"].get("api_secret", "")
        if not st.session_state.access_token:
            st.session_state.access_token = st.secrets["upstox"].get("access_token", "")
        if not st.session_state.symbol_key:
            st.session_state.symbol_key = st.secrets["upstox"].get("symbol_key",
                                          "NSE_FO|GODREJPROP26MARFUT")
except Exception:
    pass

# ── Upstox API helpers ────────────────────────────────────
BASE = "https://api.upstox.com/v2"

def api_headers():
    return {
        "Authorization": f"Bearer {st.session_state.access_token}",
        "Content-Type":  "application/json",
        "Accept":        "application/json",
    }

def get_ltp():
    try:
        r = requests.get(f"{BASE}/market-quote/ltp",
                         headers=api_headers(),
                         params={"instrument_key": st.session_state.symbol_key},
                         timeout=8)
        data = r.json()
        if data.get("status") == "success" and data.get("data"):
            val = list(data["data"].values())[0]
            return float(val.get("last_price", 0))
    except Exception as e:
        add_alert(f"LTP error: {e}", "error")
    return None

def get_candles():
    try:
        today = datetime.now().strftime("%Y-%m-%d")
        url   = f"{BASE}/historical-candle/{st.session_state.symbol_key}/5minute/{today}/{today}"
        r     = requests.get(url, headers=api_headers(), timeout=10)
        data  = r.json()
        candles = []
        for c in reversed(data.get("data", {}).get("candles", [])):
            ts = c[0][:16].replace("T", " ")[-5:]  # HH:MM
            candles.append({
                "time":  ts,
                "open":  float(c[1]), "high": float(c[2]),
                "low":   float(c[3]), "close": float(c[4]),
                "vol":   int(c[5]),   "closed": True,
            })
        return candles
    except Exception as e:
        add_alert(f"Candle error: {e}", "error")
        return []

def place_order(qty, side, order_type="MARKET", price=0, trigger=0):
    try:
        payload = {
            "quantity": qty, "product": "D", "validity": "DAY",
            "price": price, "tag": "ALGO940",
            "instrument_token": st.session_state.symbol_key,
            "order_type": order_type, "transaction_type": side,
            "disclosed_quantity": 0, "trigger_price": trigger, "is_amo": False,
        }
        r = requests.post(f"{BASE}/order/place",
                          headers=api_headers(), json=payload, timeout=10)
        return r.json()
    except Exception as e:
        add_alert(f"Order error: {e}", "error")
        return {}

def get_positions():
    try:
        r = requests.get(f"{BASE}/portfolio/short-term-positions",
                         headers=api_headers(), timeout=10)
        return r.json().get("data", [])
    except Exception:
        return []

def get_orders():
    try:
        r = requests.get(f"{BASE}/order/retrieve-all",
                         headers=api_headers(), timeout=10)
        return r.json().get("data", [])
    except Exception:
        return []

def get_auth_url():
    return (f"https://api.upstox.com/v2/login/authorization/dialog"
            f"?response_type=code"
            f"&client_id={st.session_state.api_key}"
            f"&redirect_uri=http://localhost:8080/")

def exchange_token(code):
    r = requests.post(
        "https://api.upstox.com/v2/login/authorization/token",
        data={"code": code,
              "client_id":     st.session_state.api_key,
              "client_secret": st.session_state.api_secret,
              "redirect_uri":  "http://localhost:8080/",
              "grant_type":    "authorization_code"},
        timeout=10)
    return r.json()

# ── Alert helpers ─────────────────────────────────────────
def add_alert(msg, level="info"):
    ts = datetime.now().strftime("%H:%M:%S")
    st.session_state.alerts.insert(0, {"ts": ts, "msg": msg, "level": level})
    if len(st.session_state.alerts) > 50:
        st.session_state.alerts = st.session_state.alerts[:50]

def add_trade(event, price, detail, pnl=None):
    ts = datetime.now().strftime("%H:%M:%S")
    st.session_state.trade_log.insert(0, {
        "ts": ts, "event": event, "price": price,
        "detail": detail, "pnl": pnl
    })

# ── Strategy engine ───────────────────────────────────────
def run_strategy(candles, ltp):
    """Run one cycle of strategy logic. Updates session state."""
    state = st.session_state.engine_state
    qty   = st.session_state.lots * st.session_state.lot_size
    tgt_p = st.session_state.target_rs / st.session_state.lot_size
    total_tgt = st.session_state.target_rs * st.session_state.lots

    # ── Mark 9:40 candle ─────────────────────────────────
    if state == "WAITING_940":
        for c in candles:
            if c["time"] == "09:40":
                st.session_state.candle_high = c["high"]
                st.session_state.candle_low  = c["low"]
                st.session_state.engine_state = "MARKED"
                add_alert(f"9:40 candle marked → H: ₹{c['high']}  L: ₹{c['low']}", "info")
                add_trade("CANDLE MARKED",
                          f"H:{c['high']} L:{c['low']}",
                          "9:40 levels set")
                break

    # ── Wait for breakout ─────────────────────────────────
    elif state == "MARKED" and candles:
        last = candles[-1]
        prev = candles[-5:-1] if len(candles) >= 5 else candles[:-1]
        if prev:
            st.session_state.sw_high = max(c["high"] for c in prev)
            st.session_state.sw_low  = min(c["low"]  for c in prev)

        ch = st.session_state.candle_high
        cl = st.session_state.candle_low

        if last["close"] > ch:
            st.session_state.direction    = "LONG"
            st.session_state.engine_state = "BREAKOUT"
            add_alert(f"🚀 BREAKOUT LONG above ₹{ch} | Close: ₹{last['close']}", "signal")
            add_trade("BREAKOUT LONG", last["close"], f"Above ₹{ch}")

        elif last["close"] < cl:
            st.session_state.direction    = "SHORT"
            st.session_state.engine_state = "BREAKOUT"
            add_alert(f"🚀 BREAKOUT SHORT below ₹{cl} | Close: ₹{last['close']}", "signal")
            add_trade("BREAKOUT SHORT", last["close"], f"Below ₹{cl}")

    # ── Wait for retest ───────────────────────────────────
    elif state == "BREAKOUT" and candles:
        last  = candles[-1]
        d     = st.session_state.direction
        level = st.session_state.candle_high if d == "LONG" else st.session_state.candle_low
        band  = (st.session_state.candle_high - st.session_state.candle_low) * 0.25

        if d == "LONG" and last["low"] <= level + band:
            st.session_state.sl           = st.session_state.sw_low
            st.session_state.engine_state = "RETEST"
            add_alert(f"🎯 RETEST of ₹{level} | SL set: ₹{st.session_state.sl}", "signal")
            add_trade("RETEST", level, f"SL: ₹{st.session_state.sl}")

        elif d == "SHORT" and last["high"] >= level - band:
            st.session_state.sl           = st.session_state.sw_high
            st.session_state.engine_state = "RETEST"
            add_alert(f"🎯 RETEST of ₹{level} | SL set: ₹{st.session_state.sl}", "signal")
            add_trade("RETEST", level, f"SL: ₹{st.session_state.sl}")

    # ── Entry confirmation ────────────────────────────────
    elif state == "RETEST" and candles:
        last  = candles[-1]
        d     = st.session_state.direction
        level = st.session_state.candle_high if d == "LONG" else st.session_state.candle_low

        if d == "LONG" and last["close"] > level:
            entry  = round(last["close"] + 0.05, 2)
            target = round(entry + tgt_p, 2)
            st.session_state.entry        = entry
            st.session_state.target       = target
            st.session_state.engine_state = "IN_TRADE"

            add_alert(
                f"✅ BUY ENTRY @ ₹{entry} | SL: ₹{st.session_state.sl} | "
                f"Target: ₹{target} | Qty: {qty} | Total TGT: ₹{total_tgt:,}", "trade")
            add_trade("BUY ENTRY", entry,
                      f"SL:₹{st.session_state.sl} T:₹{target}",
                      pnl=None)

            if st.session_state.mode == "LIVE":
                res = place_order(qty, "BUY")
                add_alert(f"Order: {res.get('data',{}).get('order_id','')}", "trade")
                sl_res = place_order(qty, "SELL", "SL-M",
                                     trigger=st.session_state.sl)
                add_alert(f"SL Order: {sl_res.get('data',{}).get('order_id','')}", "trade")
            else:
                add_alert("PAPER: BUY + SL orders simulated", "info")

        elif d == "SHORT" and last["close"] < level:
            entry  = round(last["close"] - 0.05, 2)
            target = round(entry - tgt_p, 2)
            st.session_state.entry        = entry
            st.session_state.target       = target
            st.session_state.engine_state = "IN_TRADE"

            add_alert(
                f"✅ SELL ENTRY @ ₹{entry} | SL: ₹{st.session_state.sl} | "
                f"Target: ₹{target} | Qty: {qty} | Total TGT: ₹{total_tgt:,}", "trade")
            add_trade("SELL ENTRY", entry,
                      f"SL:₹{st.session_state.sl} T:₹{target}", pnl=None)

            if st.session_state.mode == "LIVE":
                res = place_order(qty, "SELL")
                add_alert(f"Order: {res.get('data',{}).get('order_id','')}", "trade")
                sl_res = place_order(qty, "BUY", "SL-M",
                                     trigger=st.session_state.sl)
                add_alert(f"SL Order: {sl_res.get('data',{}).get('order_id','')}", "trade")
            else:
                add_alert("PAPER: SELL + SL orders simulated", "info")

    # ── Check exit ────────────────────────────────────────
    if state == "IN_TRADE" and ltp and st.session_state.entry:
        d   = st.session_state.direction
        qty = st.session_state.lots * st.session_state.lot_size

        if d == "LONG":
            if ltp <= st.session_state.sl:
                loss = round((st.session_state.sl - st.session_state.entry) * qty, 0)
                st.session_state.engine_state = "DONE"
                add_alert(f"❌ SL HIT @ ₹{ltp} | Loss: ₹{abs(loss):,.0f}", "sl")
                add_trade("SL HIT", ltp, "Exit Long", pnl=-abs(loss))
                st.session_state.algo_running = False
                if st.session_state.mode == "LIVE":
                    place_order(qty, "SELL")

            elif ltp >= st.session_state.target:
                st.session_state.engine_state = "DONE"
                add_alert(f"🏆 TARGET HIT @ ₹{ltp} | Profit: +₹{total_tgt:,}", "target")
                add_trade("TARGET HIT", ltp, "Exit Long", pnl=total_tgt)
                st.session_state.algo_running = False
                if st.session_state.mode == "LIVE":
                    place_order(qty, "SELL")

        elif d == "SHORT":
            if ltp >= st.session_state.sl:
                loss = round((ltp - st.session_state.entry) * qty, 0)
                st.session_state.engine_state = "DONE"
                add_alert(f"❌ SL HIT @ ₹{ltp} | Loss: ₹{abs(loss):,.0f}", "sl")
                add_trade("SL HIT", ltp, "Exit Short", pnl=-abs(loss))
                st.session_state.algo_running = False
                if st.session_state.mode == "LIVE":
                    place_order(qty, "BUY")

            elif ltp <= st.session_state.target:
                st.session_state.engine_state = "DONE"
                add_alert(f"🏆 TARGET HIT @ ₹{ltp} | Profit: +₹{total_tgt:,}", "target")
                add_trade("TARGET HIT", ltp, "Exit Short", pnl=total_tgt)
                st.session_state.algo_running = False
                if st.session_state.mode == "LIVE":
                    place_order(qty, "BUY")

# ── P&L calculator ────────────────────────────────────────
def calc_pnl(ltp):
    if not st.session_state.entry or not ltp:
        return 0, 0, 0
    qty = st.session_state.lots * st.session_state.lot_size
    if st.session_state.direction == "LONG":
        pts = round(ltp - st.session_state.entry, 2)
    else:
        pts = round(st.session_state.entry - ltp, 2)
    p1  = round(pts * st.session_state.lot_size, 0)
    p4  = round(pts * qty, 0)
    return pts, p1, p4

# ══════════════════════════════════════════════════════════
#  UI LAYOUT
# ══════════════════════════════════════════════════════════

# ── Header ────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
  <div style="font-size:10px;color:#00e5ff;letter-spacing:4px;margin-bottom:4px">
    UPSTOX  •  NSE F&O  •  GODREJPROP FUTURES  •  4 LOTS
  </div>
  <div style="font-size:24px;font-weight:bold;color:#ddeeff">
    9:40 CANDLE BREAKOUT + RETEST ALGO
  </div>
  <div style="font-size:12px;color:#ffd700;margin-top:4px">
    Target: ₹8,000/lot × 4 lots = ₹32,000 per trade  |  Qty: 1,900 units
  </div>
</div>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ SETTINGS")
    st.divider()

    # Mode toggle
    mode = st.radio("Trading Mode", ["PAPER", "LIVE"],
                    index=0 if st.session_state.mode == "PAPER" else 1,
                    horizontal=True)
    if mode != st.session_state.mode:
        if mode == "LIVE":
            st.warning("⚠️ LIVE mode uses real money!")
        st.session_state.mode = mode

    st.divider()
    st.markdown("**UPSTOX CREDENTIALS**")

    st.session_state.api_key = st.text_input(
        "API Key", value=st.session_state.api_key, type="password")
    st.session_state.api_secret = st.text_input(
        "API Secret", value=st.session_state.api_secret, type="password")

    st.markdown("**Authentication**")
    if st.session_state.api_key:
        auth_link = get_auth_url()
        st.markdown(f"[🔗 STEP 1: Open Login Page]({auth_link})", unsafe_allow_html=False)
        st.caption("After login, copy `code` from redirect URL")

    auth_code = st.text_input("Auth Code (from URL)", key="auth_code_input")
    if st.button("STEP 2: GET TOKEN"):
        if auth_code and st.session_state.api_key and st.session_state.api_secret:
            with st.spinner("Getting token..."):
                res = exchange_token(auth_code)
                token = res.get("access_token", "")
                if token:
                    st.session_state.access_token = token
                    st.success("✅ Token saved!")
                    add_alert("Access token obtained successfully", "trade")
                else:
                    st.error(f"Failed: {res}")
        else:
            st.error("Fill API Key, Secret and Auth Code first")

    st.session_state.access_token = st.text_input(
        "Access Token", value=st.session_state.access_token, type="password")

    if st.button("✓ TEST CONNECTION"):
        if st.session_state.access_token:
            with st.spinner("Connecting..."):
                try:
                    r = requests.get(f"{BASE}/user/profile",
                                     headers=api_headers(), timeout=8)
                    d = r.json()
                    if d.get("status") == "success":
                        name = d["data"].get("user_name", "User")
                        st.success(f"✅ Connected: {name}")
                        add_alert(f"Connected to Upstox as: {name}", "trade")
                    else:
                        st.error(str(d))
                except Exception as e:
                    st.error(str(e))
        else:
            st.error("Enter access token first")

    st.divider()
    st.markdown("**INSTRUMENT**")

    st.session_state.symbol_key = st.text_input(
        "Symbol Key (update monthly!)",
        value=st.session_state.symbol_key,
        help="e.g. NSE_FO|GODREJPROP26MARFUT")
    st.caption("⚠️ Update every month to current expiry")

    st.session_state.lots = st.number_input(
        "Number of Lots", min_value=1, max_value=50,
        value=st.session_state.lots)
    st.session_state.lot_size = st.number_input(
        "Lot Size (units)", min_value=1, max_value=10000,
        value=st.session_state.lot_size)
    st.session_state.target_rs = st.number_input(
        "Target ₹ per Lot", min_value=1000, max_value=100000,
        value=st.session_state.target_rs, step=500)

    qty_total  = st.session_state.lots * st.session_state.lot_size
    tgt_total  = st.session_state.lots * st.session_state.target_rs
    st.info(f"Qty: {qty_total} units | Target: ₹{tgt_total:,}")

    st.divider()
    st.caption("💡 Secrets tip: Add credentials to Streamlit Secrets for auto-load")

# ── Main tabs ─────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "📊  LIVE TRADING",
    "📈  CHART",
    "📋  POSITIONS",
    "📜  TRADE LOG",
])

# ════════════════════════════════════════════════════════
#  TAB 1 — LIVE TRADING
# ════════════════════════════════════════════════════════
with tab1:

    # ── Top control bar ──────────────────────────────────
    col_a, col_b, col_c, col_d, col_e = st.columns([2, 2, 2, 2, 2])

    with col_a:
        mode_badge = "PAPER" if st.session_state.mode == "PAPER" else "🔴 LIVE"
        badge_cls  = "badge-orange" if st.session_state.mode == "PAPER" else "badge-red"
        st.markdown(f'<span class="badge {badge_cls}">{mode_badge}</span>',
                    unsafe_allow_html=True)
        st.markdown(f'<span class="badge badge-cyan">{st.session_state.engine_state}</span>',
                    unsafe_allow_html=True)

    with col_b:
        if not st.session_state.algo_running:
            if st.button("▶  START ALGO", use_container_width=True):
                st.session_state.algo_running  = True
                st.session_state.engine_state  = "WAITING_940"
                st.session_state.candle_high   = None
                st.session_state.candle_low    = None
                st.session_state.direction     = None
                st.session_state.entry         = None
                st.session_state.sl            = None
                st.session_state.target        = None
                add_alert(f"Algo STARTED | Mode: {st.session_state.mode} | "
                          f"Symbol: {st.session_state.symbol_key}", "trade")
                st.rerun()

    with col_c:
        if st.session_state.algo_running:
            if st.button("■  STOP ALGO", use_container_width=True):
                st.session_state.algo_running = False
                add_alert("Algo stopped by user", "info")
                st.rerun()

    with col_d:
        if st.button("⟳  REFRESH", use_container_width=True):
            st.rerun()

    with col_e:
        if st.button("SQ OFF", use_container_width=True):
            st.session_state.algo_running = False
            if st.session_state.mode == "LIVE" and st.session_state.access_token:
                qty = st.session_state.lots * st.session_state.lot_size
                opp = "SELL" if st.session_state.direction == "LONG" else "BUY"
                place_order(qty, opp)
                add_alert("Square off order placed", "trade")
            else:
                add_alert("PAPER: Square off simulated", "info")
            st.rerun()

    st.divider()

    # ── Fetch live data if running ────────────────────────
    ltp_val = None
    candles = []

    if st.session_state.algo_running:
        now_ts = time.time()
        if now_ts - st.session_state.last_poll >= 5:
            st.session_state.last_poll = now_ts

            if st.session_state.mode == "LIVE" and st.session_state.access_token:
                ltp_val = get_ltp()
                candles = get_candles()
            else:
                # Paper simulation
                base    = st.session_state.ltp or 1850.0
                ltp_val = round(base + random.uniform(-4, 4), 2)

                # Paper candles
                times = ["09:15","09:20","09:25","09:30","09:35","09:40",
                         "09:45","09:50","09:55","10:00","10:05","10:10"]
                b2 = ltp_val - 20
                for t in times:
                    o  = b2 + random.uniform(-3, 3)
                    c2 = o  + random.uniform(-5, 5)
                    candles.append({
                        "time": t, "open": round(o,2),
                        "high": round(max(o,c2)+random.uniform(0,3),2),
                        "low":  round(min(o,c2)-random.uniform(0,3),2),
                        "close": round(c2,2), "closed": True,
                    })
                    b2 = c2
                candles[5] = {"time":"09:40","open":ltp_val-5,
                               "close":ltp_val-2,"high":ltp_val+3,
                               "low":ltp_val-8,"closed":True}

            if ltp_val:
                st.session_state.ltp = ltp_val
                st.session_state.price_history.append(ltp_val)
                if len(st.session_state.price_history) > 80:
                    st.session_state.price_history = st.session_state.price_history[-80:]

            if candles:
                run_strategy(candles, ltp_val)

    ltp_val = st.session_state.ltp

    # ── Key level cards ───────────────────────────────────
    c1,c2,c3,c4,c5,c6,c7,c8,c9 = st.columns(9)
    def kcard(col, label, val, color):
        col.markdown(
            f'<div style="background:#0b1422;border:1px solid #1c2d45;border-radius:8px;'
            f'padding:10px 12px;text-align:center">'
            f'<div style="font-size:9px;color:#7a9ab5;letter-spacing:2px">{label}</div>'
            f'<div style="font-size:15px;font-weight:bold;color:{color}">{val}</div>'
            f'</div>', unsafe_allow_html=True)

    kcard(c1, "9:40 HIGH",   f"₹{st.session_state.candle_high:.2f}" if st.session_state.candle_high else "—", "#00e5ff")
    kcard(c2, "9:40 LOW",    f"₹{st.session_state.candle_low:.2f}"  if st.session_state.candle_low  else "—", "#ff5252")
    kcard(c3, "DIRECTION",   st.session_state.direction or "—",
          "#00e676" if st.session_state.direction == "LONG" else
          "#ff5252" if st.session_state.direction == "SHORT" else "#7a9ab5")
    kcard(c4, "ENTRY",       f"₹{st.session_state.entry:.2f}"  if st.session_state.entry  else "—", "#00e676")
    kcard(c5, "STOPLOSS",    f"₹{st.session_state.sl:.2f}"     if st.session_state.sl     else "—", "#ff5252")
    kcard(c6, "TARGET",      f"₹{st.session_state.target:.2f}" if st.session_state.target else "—", "#ffd700")
    kcard(c7, "LTP",         f"₹{ltp_val:.2f}" if ltp_val else "—", "#00e5ff")
    kcard(c8, "LOTS",        f"{st.session_state.lots}", "#b388ff")
    kcard(c9, "TOTAL TGT",   f"₹{st.session_state.lots * st.session_state.target_rs:,}", "#ffd700")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Trade status + Alerts ─────────────────────────────
    left, right = st.columns([1, 1])

    with left:
        st.markdown("#### 📊 TRADE STATUS")

        pts, p1, p4 = calc_pnl(ltp_val)
        pnl_color   = "#00e676" if p4 >= 0 else "#ff5252"
        sign        = "+" if p4 >= 0 else ""

        rows = [
            ("Strategy State",  st.session_state.engine_state,                    "#00e5ff"),
            ("Entry Price",     f"₹{st.session_state.entry:.2f}"  if st.session_state.entry  else "—", "#00e676"),
            ("Stoploss",        f"₹{st.session_state.sl:.2f}"     if st.session_state.sl     else "—", "#ff5252"),
            ("Target Price",    f"₹{st.session_state.target:.2f}" if st.session_state.target else "—", "#ffd700"),
            ("Current LTP",     f"₹{ltp_val:.2f}" if ltp_val else "—",            "#00e5ff"),
            ("Points P&L",      f"{sign}{pts:.2f} pts",                            pnl_color),
            ("P&L (1 lot)",     f"{sign}₹{int(p1):,}",                            pnl_color),
            ("P&L (4 lots)",    f"{sign}₹{int(p4):,}",                            pnl_color),
            ("Quantity",        f"{st.session_state.lots * st.session_state.lot_size} units", "#ddeeff"),
        ]

        html = '<div style="background:#0b1422;border:1px solid #1c2d45;border-radius:8px;overflow:hidden">'
        for i, (k, v, col) in enumerate(rows):
            bg = "#0b1422" if i % 2 == 0 else "#0e1a2e"
            html += (f'<div class="trade-row" style="background:{bg}">'
                     f'<span style="color:#7a9ab5">{k}</span>'
                     f'<span style="color:{col};font-weight:bold">{v}</span>'
                     f'</div>')
        html += '</div>'
        st.markdown(html, unsafe_allow_html=True)

        # Progress bar
        st.markdown("<br>", unsafe_allow_html=True)
        total_tgt = st.session_state.lots * st.session_state.target_rs
        pct = max(0, min(100, (p4 / total_tgt * 100))) if total_tgt and p4 > 0 else 0
        st.markdown(
            f'<div style="font-size:10px;color:#7a9ab5;letter-spacing:2px;margin-bottom:4px">'
            f'PROGRESS TO ₹{total_tgt:,}</div>'
            f'<div class="prog-outer"><div class="prog-inner" style="width:{pct:.1f}%">'
            f'{pct:.1f}%</div></div>'
            f'<div style="font-size:10px;color:#7a9ab5;text-align:right">'
            f'{sign}₹{int(max(0,p4)):,} / ₹{total_tgt:,}</div>',
            unsafe_allow_html=True)

    with right:
        st.markdown("#### 🔔 SIGNAL & ALERT LOG")
        level_colors = {
            "info": "#7a9ab5", "signal": "#ffd700",
            "trade": "#00e676", "sl": "#ff5252",
            "target": "#ffd700", "error": "#ff5252",
        }
        alert_html = '<div style="background:#0b1422;border:1px solid #1c2d45;border-radius:8px;padding:8px;max-height:380px;overflow-y:auto">'
        for a in st.session_state.alerts[:30]:
            col = level_colors.get(a["level"], "#7a9ab5")
            cls = f"alert-{a['level']}" if a["level"] in ["signal","trade","sl","target","error"] else "alert-box"
            alert_html += (
                f'<div class="alert-box {cls}" style="color:{col}">'
                f'<span style="color:#3a5570;font-size:10px">[{a["ts"]}]</span>  {a["msg"]}'
                f'</div>')
        if not st.session_state.alerts:
            alert_html += '<div style="color:#3a5570;padding:20px;text-align:center">No alerts yet. Start the algo.</div>'
        alert_html += '</div>'
        st.markdown(alert_html, unsafe_allow_html=True)

    # Auto-refresh when running
    if st.session_state.algo_running:
        time.sleep(5)
        st.rerun()

# ════════════════════════════════════════════════════════
#  TAB 2 — CHART
# ════════════════════════════════════════════════════════
with tab2:
    st.markdown("#### 📈 LIVE PRICE CHART — GODREJPROP FUTURES")

    hist = st.session_state.price_history
    if len(hist) >= 2:
        import math

        W, H   = 900, 320
        ml, mr, mt, mb = 60, 110, 20, 30
        pw, ph = W - ml - mr, H - mt - mb

        levels = []
        if st.session_state.candle_high:
            levels += [(st.session_state.candle_high, "#00e5ff", f"H {st.session_state.candle_high:.2f}"),
                       (st.session_state.candle_low,  "#ff5252", f"L {st.session_state.candle_low:.2f}")]
        if st.session_state.entry:
            levels += [(st.session_state.entry,  "#00e676", f"E {st.session_state.entry:.2f}"),
                       (st.session_state.sl,     "#ff5252", f"SL {st.session_state.sl:.2f}"),
                       (st.session_state.target, "#ffd700", f"T {st.session_state.target:.2f}")]

        all_p = hist + [l[0] for l in levels]
        mn, mx = min(all_p) - 3, max(all_p) + 3

        def fy(p): return mt + (mx - p) / (mx - mn) * ph
        def fx(i): return ml + i / max(len(hist) - 1, 1) * pw

        # Build SVG
        svg = f'<svg width="100%" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" style="background:#07101c;border-radius:8px">'

        # Grid
        for i in range(6):
            yy = mt + i / 5 * ph
            pp = mx - i / 5 * (mx - mn)
            svg += f'<line x1="{ml}" y1="{yy:.1f}" x2="{W-mr}" y2="{yy:.1f}" stroke="#111d2e" stroke-width="1"/>'
            svg += f'<text x="{ml-4}" y="{yy+4:.1f}" fill="#305070" font-size="9" text-anchor="end" font-family="monospace">{pp:.1f}</text>'

        # Level lines
        for price, col, lbl in levels:
            yy = fy(price)
            svg += f'<line x1="{ml}" y1="{yy:.1f}" x2="{W-mr}" y2="{yy:.1f}" stroke="{col}" stroke-width="1" stroke-dasharray="5,3"/>'
            svg += f'<text x="{W-mr+4}" y="{yy+4:.1f}" fill="{col}" font-size="9" font-family="monospace">{lbl}</text>'

        # Price line
        for i in range(1, len(hist)):
            col = "#00e676" if hist[i] >= hist[i-1] else "#ff5252"
            x1, y1 = fx(i-1), fy(hist[i-1])
            x2, y2 = fx(i),   fy(hist[i])
            svg += f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="2"/>'

        # Last dot
        lx, ly = fx(len(hist)-1), fy(hist[-1])
        svg += f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="5" fill="#00e5ff"/>'
        svg += f'<text x="{lx+8:.1f}" y="{ly+4:.1f}" fill="#00e5ff" font-size="10" font-weight="bold" font-family="monospace">₹{hist[-1]:.2f}</text>'

        # State label
        svg += f'<text x="{ml+8}" y="{mt+16}" fill="#ffd700" font-size="10" font-weight="bold" font-family="monospace">State: {st.session_state.engine_state}</text>'

        svg += '</svg>'
        st.markdown(svg, unsafe_allow_html=True)

        # Legend
        cols = st.columns(6)
        for col_w, (sym, c, lbl) in zip(cols, [
            ("──", "#00e5ff", "9:40 High"),
            ("──", "#ff5252", "9:40 Low"),
            ("──", "#00e676", "Entry"),
            ("──", "#ff5252", "Stoploss"),
            ("──", "#ffd700", "Target"),
            ("●",  "#00e5ff", "Current Price"),
        ]):
            col_w.markdown(
                f'<span style="color:{c}">{sym}</span> '
                f'<span style="color:#7a9ab5;font-size:11px">{lbl}</span>',
                unsafe_allow_html=True)
    else:
        st.info("Start the algo to stream live price data and see the chart.")

# ════════════════════════════════════════════════════════
#  TAB 3 — POSITIONS
# ════════════════════════════════════════════════════════
with tab3:
    st.markdown("#### 📋 OPEN POSITIONS & ORDERS")
    col_r1, col_r2 = st.columns([1, 4])
    with col_r1:
        if st.button("⟳ REFRESH POSITIONS"):
            st.rerun()

    if st.session_state.access_token and st.session_state.mode == "LIVE":
        pos = get_positions()
        if pos:
            st.markdown("**Open Positions**")
            pos_data = []
            for p in pos:
                pnl = p.get("pnl", 0)
                pos_data.append({
                    "Symbol":    p.get("tradingsymbol",""),
                    "Qty":       p.get("quantity",""),
                    "Avg Price": f"₹{p.get('average_price',0):.2f}",
                    "LTP":       f"₹{p.get('last_price',0):.2f}",
                    "P&L":       f"{'+'if pnl>=0 else ''}₹{pnl:,.0f}",
                    "Product":   p.get("product",""),
                })
            st.dataframe(pos_data, use_container_width=True)
        else:
            st.info("No open positions found.")

        ords = get_orders()
        if ords:
            st.markdown("**Today's Orders**")
            ord_data = []
            for o in ords:
                ord_data.append({
                    "Order ID": str(o.get("order_id",""))[:14],
                    "Time":     str(o.get("order_timestamp",""))[-8:],
                    "Symbol":   o.get("tradingsymbol",""),
                    "Type":     o.get("order_type",""),
                    "Side":     o.get("transaction_type",""),
                    "Qty":      o.get("quantity",""),
                    "Price":    o.get("price",""),
                    "Status":   o.get("status",""),
                })
            st.dataframe(ord_data, use_container_width=True)
        else:
            st.info("No orders today.")
    else:
        st.info("Connect to Upstox in LIVE mode to see real positions & orders.\n\nIn PAPER mode, all trades are simulated.")

# ════════════════════════════════════════════════════════
#  TAB 4 — TRADE LOG
# ════════════════════════════════════════════════════════
with tab4:
    st.markdown("#### 📜 TRADE EXECUTION LOG")
    col_cl1, col_cl2 = st.columns([1, 4])
    with col_cl1:
        if st.button("🗑 CLEAR LOG"):
            st.session_state.trade_log = []
            st.session_state.alerts    = []
            st.rerun()

    if st.session_state.trade_log:
        log_html = '<div style="background:#0b1422;border:1px solid #1c2d45;border-radius:8px;overflow:hidden">'
        log_html += ('<div class="trade-row" style="background:#0e1a2e">'
                     '<b style="color:#00e5ff">TIME</b>'
                     '<b style="color:#00e5ff">EVENT</b>'
                     '<b style="color:#00e5ff">PRICE</b>'
                     '<b style="color:#00e5ff">DETAIL</b>'
                     '<b style="color:#00e5ff">P&L</b>'
                     '</div>')
        for i, t in enumerate(st.session_state.trade_log):
            bg  = "#0b1422" if i % 2 == 0 else "#0e1a2e"
            ev  = t["event"]
            col = ("#ffd700" if "TARGET" in ev else
                   "#ff5252" if "SL" in ev else
                   "#00e676" if "BUY" in ev or "ENTRY" in ev else
                   "#00e5ff" if "BREAK" in ev or "CANDLE" in ev else
                   "#ffd700" if "RETEST" in ev else "#7a9ab5")
            pnl_str = ""
            if t["pnl"] is not None:
                s = "+" if t["pnl"] >= 0 else ""
                pnl_col = "#00e676" if t["pnl"] >= 0 else "#ff5252"
                pnl_str = f'<span style="color:{pnl_col};font-weight:bold">{s}₹{abs(int(t["pnl"])):,}</span>'
            else:
                pnl_str = '<span style="color:#3a5570">—</span>'

            log_html += (
                f'<div class="trade-row" style="background:{bg}">'
                f'<span style="color:#3a5570">{t["ts"]}</span>'
                f'<span style="color:{col};font-weight:bold">{ev}</span>'
                f'<span style="color:#ddeeff">₹{t["price"]}</span>'
                f'<span style="color:#7a9ab5">{t["detail"]}</span>'
                f'{pnl_str}'
                f'</div>')
        log_html += '</div>'
        st.markdown(log_html, unsafe_allow_html=True)

        # Summary
        st.markdown("<br>", unsafe_allow_html=True)
        realised = sum(t["pnl"] for t in st.session_state.trade_log if t["pnl"] is not None)
        m1, m2, m3 = st.columns(3)
        m1.metric("Total Events", len(st.session_state.trade_log))
        m2.metric("Realised P&L", f"{'+'if realised>=0 else ''}₹{int(realised):,}")
        m3.metric("Trades Today",
                  len([t for t in st.session_state.trade_log
                       if "ENTRY" in t["event"]]))
    else:
        st.info("No trades yet. Start the algo to begin.")
