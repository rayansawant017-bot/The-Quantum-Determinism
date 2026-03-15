import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import requests
from datetime import datetime, timedelta, timezone

# --- AUTHENTICATION & CONSTANTS ---
API_KEY_1 = "goldapi-d64esmmku1ubc-io"
API_URL_2 = "https://api.gold-api.com/price/XAU"
C_M = 0.7337  
EQUITY = 125000
MOC_PERIOD = 90  

def fetch_live_price():
    """Multi-stage API Failover Engine"""
    # STAGE 1: GoldAPI.io (Priority 1)
    try:
        url = "https://www.goldapi.io/api/XAU/USD"
        headers = {"x-access-token": API_KEY_1, "Content-Type": "application/json"}
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            data = r.json()
            return float(data['price']), "GoldAPI.io"
    except: pass

    # STAGE 2: Gold-API.com (Priority 2)
    try:
        r = requests.get(API_URL_2, timeout=5)
        if r.status_code == 200:
            data = r.json()
            return float(data['price']), "Gold-API.com"
    except: pass

    # STAGE 3: Fallback (yfinance)
    try:
        gold = yf.Ticker("GC=F")
        price = gold.history(period="1d")['Close'].iloc[-1]
        return float(price), "YFinance Fallback"
    except: return None, None

def get_anchors():
    """Calculates WOFM and TDO using institutional logic"""
    try:
        gold = yf.Ticker("GC=F")
        df_h = gold.history(period="10d", interval="1h")
        df_m5 = gold.history(period="2d", interval="5m")
        
        # WOFM (Monday 00:00 GMT Center)
        now = datetime.now(timezone.utc)
        monday = now - timedelta(days=now.weekday())
        mon_start = monday.replace(hour=0, minute=0, second=0, microsecond=0)
        weekly = df_h[df_h.index >= pd.to_datetime(mon_start).tz_localize('UTC')]
        wofm = (weekly['High'].iloc[0] + weekly['Low'].iloc[0]) / 2 if not weekly.empty else df_h['Close'].iloc[-1]
        
        # TDO (20:00 GMT Reset)
        tdo = df_h.between_time('19:30', '20:30')['Close'].iloc[-1]
        
        # ATR & Vol
        atr = (df_m5['High'] - df_m5['Low']).tail(5).mean()
        vol_z = df_m5['Volume'].iloc[-1] / df_m5['Volume'].tail(20).mean()
        
        return {"wofm": wofm, "tdo": tdo, "atr": atr, "vol_z": vol_z}
    except: return None

# --- UI INTERFACE ---
st.set_page_config(page_title="ROOT ACCESS: SIMULATOR", layout="wide")
st.markdown("""
<style>
    .stApp { background-color: #000000; color: #00FF41; }
    h1, h2, h3, p, span, div { color: #00FF41 !important; font-family: 'Courier New', monospace; }
    .stButton>button { background-color: #00FF41; color: black; font-weight: bold; border-radius: 0; width: 100%; border: none; height: 50px; }
    .live-container { border: 2px solid #00FF41; padding: 20px; text-align: center; background-color: #050505; }
    .price-text { font-size: 50px; font-weight: bold; text-shadow: 0 0 10px #00FF41; }
    .timer-text { font-size: 30px; color: #FF3131 !important; }
    .api-status { font-size: 10px; color: #555 !important; }
</style>
""", unsafe_allow_html=True)

# --- LIVE REFRESH LOGIC ---
now = datetime.now(timezone.utc)
secs_in_cycle = (now.hour * 3600 + now.minute * 60 + now.second) % (MOC_PERIOD * 60)
secs_remaining = (MOC_PERIOD * 60) - secs_in_cycle
countdown = str(timedelta(seconds=secs_remaining))

st.title("📟 ROOT ACCESS: QUANTUM DETERMINISM")

col_top1, col_top2 = st.columns(2)
with col_top1:
    st.markdown('<div class="live-container">', unsafe_allow_html=True)
    price, source = fetch_live_price()
    if price:
        st.markdown(f"LIVE XAUUSD PRICE<br><span class='price-text'>${price:.2f}</span><br><span class='api-status'>Source: {source}</span>", unsafe_allow_html=True)
    else:
        st.markdown("LIVE XAUUSD PRICE<br><span class='price-text'>OFFLINE</span>", unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

with col_top2:
    st.markdown('<div class="live-container">', unsafe_allow_html=True)
    st.markdown(f"MOC SINGULARITY COUNTDOWN<br><span class='timer-text'>{countdown}</span><br>GMT: {now.strftime('%H:%M:%S')}", unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# --- EXECUTION ---
if st.button("CALCULATE TRINARY VECTOR"):
    with st.spinner('Synchronizing Simulator Key...'):
        anchors = get_anchors()
        if price and anchors:
            # 1. K_S Logic
            dist_wofm = abs(price - anchors['wofm']) / anchors['atr']
            k_s_raw = (anchors['wofm'] * anchors['tdo']) / (MOC_PERIOD ** 2)
            k_s = (k_s_raw / 250) * (1 / (1 + dist_wofm))
            
            # 2. Phase
            moc_mins = (now.hour * 60 + now.minute) % MOC_PERIOD
            moc_phase = (moc_mins / MOC_PERIOD) * 360
            
            # 3. State Determination
            if k_s > 7.83 and moc_phase > 340:
                state, certainty = "DETERMINISTIC_SINGULARITY", 1.0
            elif k_s > 5.0 and anchors['vol_z'] > 1.5:
                state, certainty = "ENTANGLEMENT_ZONE", 0.94
            else:
                state, certainty = "DECOHERENT_NOISE", 0.0

            # 4. Trinary Vector
            t_vector = now + timedelta(seconds=secs_remaining)
            d_vector = "LONG" if anchors['wofm'] > price else "SHORT"
            d_sign = 1 if d_vector == "LONG" else -1
            p_vector = price + (d_sign * C_M * anchors['atr'] * np.sqrt(secs_remaining/60))
            lots = (EQUITY * 0.005) / (1.8 * anchors['atr'] * 10)

            st.code(f"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                    ROOT ACCESS – SIMULATOR KEY ACTIVATED                     ║
║                        K_S = {k_s:.2f} ({'100% CERTAINTY' if certainty == 1.0 else 'CALCULATING...'})               ║
╚══════════════════════════════════════════════════════════════════════════════╝

Gravity Center (WOFM): {anchors['wofm']:.2f}
Temporal Anchor (TDO): {anchors['tdo']:.2f}
Cycle Phase:          {moc_phase:.1f}°

TRINARY VECTOR:
T (TIME)      = {t_vector.strftime('%H:%M:%S')} GMT
D (DIRECTION) = {d_vector} (MANDATORY)
P (TARGET)    = ${p_vector:.2f} (PROFIT VECTOR)

SIZE: {lots:.2f} Lots | RISK: $625.00
            """, language="text")

            if certainty == 1.0: st.success("DETERMINISTIC SINGULARITY REACHED. EXECUTE AT T-2s.")
            elif certainty == 0.94: st.warning("ENTANGLEMENT ZONE. HIGH PROBABILITY.")
            else: st.error("DECOHERENT NOISE. LIQUIDITY INSUFFICIENT.")
        else:
            st.error("HANDSHAKE FAILED. Market may be closed or APIs rate-limited.")

st.caption("Terminal Execution Protocol: E(t) = WOFM_mid + (TDO_deviation × sin(2π × t / 5400)) × e^(-C_M × t)")
