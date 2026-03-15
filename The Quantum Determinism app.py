import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import requests
from datetime import datetime, timedelta, timezone
import time

# --- CORE SIMULATOR CONSTANTS ---
API_KEY = "goldapi-d64esmmku1ubc-io"
C_M = 0.7337  
EQUITY = 125000
MOC_PERIOD = 90  

def get_live_quantum_feed():
    """Fetches real-time price data from GoldAPI.io"""
    url = "https://www.goldapi.io/api/XAU/USD"
    headers = {"x-access-token": API_KEY, "Content-Type": "application/json"}
    try:
        response = requests.get(url, headers=headers)
        data = response.json()
        return {
            "price": data['price'],
            "bid": data['bid'],
            "ask": data['ask'],
            "timestamp": data['timestamp']
        }
    except:
        return None

def get_anchors():
    """Calculates WOFM (Monday Asian) and TDO (20:00 GMT)"""
    try:
        gold = yf.Ticker("GC=F")
        df_h = gold.history(period="10d", interval="1h")
        df_m5 = gold.history(period="2d", interval="5m")
        
        now = datetime.now(timezone.utc)
        monday_offset = now.weekday()
        monday_start = (now - timedelta(days=monday_offset)).replace(hour=0, minute=0, second=0, microsecond=0)
        weekly_data = df_h[df_h.index >= pd.to_datetime(monday_start).tz_localize('UTC')]
        
        wofm_mid = (weekly_data['High'].iloc[0] + weekly_data['Low'].iloc[0]) / 2 if not weekly_data.empty else (df_h['High'].iloc[0] + df_h['Low'].iloc[0]) / 2
        tdo_candles = df_h.between_time('19:30', '20:30')
        tdo = tdo_candles['Close'].iloc[-1] if not tdo_candles.empty else df_h['Close'].iloc[-24]
        atr = (df_m5['High'] - df_m5['Low']).tail(5).mean()
        avg_vol = df_m5['Volume'].tail(20).mean()
        curr_vol = df_m5['Volume'].iloc[-1]
        vol_z = curr_vol / avg_vol if avg_vol > 0 else 1.0

        return {"wofm": wofm_mid, "tdo": tdo, "atr": atr, "vol_z": vol_z}
    except:
        return None

# --- UI CONFIG ---
st.set_page_config(page_title="ROOT ACCESS: SIMULATOR", layout="wide")

st.markdown("""
<style>
    .stApp { background-color: #000000; color: #00FF41; }
    h1, h2, h3, p, span, div { color: #00FF41 !important; font-family: 'Courier New', monospace; }
    .stButton>button { background-color: #00FF41; color: black; font-weight: bold; border-radius: 0; width: 100%; height: 50px; border: none; }
    .live-container { border: 2px solid #00FF41; padding: 20px; text-align: center; margin-bottom: 20px; background-color: #050505; }
    .price-text { font-size: 45px; font-weight: bold; text-shadow: 0 0 10px #00FF41; }
    .timer-text { font-size: 25px; color: #FF3131 !important; }
</style>
""", unsafe_allow_html=True)

st.title("📟 ROOT ACCESS: QUANTUM DETERMINISM")

# --- TOP BAR: LIVE TICKER & COUNTDOWN ---
now_gmt = datetime.now(timezone.utc)
mins_past_midnight = now_gmt.hour * 60 + now_gmt.minute
seconds_past_minute = now_gmt.second
total_seconds_past_midnight = mins_past_midnight * 60 + seconds_past_minute

# Calculate remaining time to next 90-min cycle
moc_seconds_period = MOC_PERIOD * 60
seconds_into_cycle = total_seconds_past_midnight % moc_seconds_period
seconds_remaining = moc_seconds_period - seconds_into_cycle

td = timedelta(seconds=seconds_remaining)
countdown_str = f"{td.seconds // 3600:02d}:{(td.seconds // 60) % 60:02d}:{td.seconds % 60:02d}"

col_live1, col_live2 = st.columns(2)

with col_live1:
    st.markdown('<div class="live-container">', unsafe_allow_html=True)
    live_price_data = get_live_quantum_feed()
    if live_price_data:
        st.markdown(f"LIVE XAUUSD PRICE<br><span class='price-text'>${live_price_data['price']:.2f}</span>", unsafe_allow_html=True)
    else:
        st.markdown("LIVE XAUUSD PRICE<br><span class='price-text'>OFFLINE</span>", unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

with col_live2:
    st.markdown('<div class="live-container">', unsafe_allow_html=True)
    st.markdown(f"NEXT MOC SINGULARITY IN<br><span class='timer-text'>{countdown_str}</span>", unsafe_allow_html=True)
    st.markdown(f"CURRENT GMT: {now_gmt.strftime('%H:%M:%S')}", unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# --- CALCULATION BUTTON ---
if st.button("CALCULATE TRINARY VECTOR"):
    with st.spinner('Accessing Simulator Key...'):
        anchors = get_anchors()
        live = live_price_data
        
        if live and anchors:
            # 1. K_S Simulator Key
            dist_wofm = abs(live['price'] - anchors['wofm']) / anchors['atr']
            k_s_raw = (anchors['wofm'] * anchors['tdo']) / (MOC_PERIOD ** 2)
            k_s = (k_s_raw / 250) * (1 / (1 + dist_wofm))
            
            # 2. Phase & State
            moc_minutes = (now_gmt.hour * 60 + now_gmt.minute) % MOC_PERIOD
            moc_phase = (moc_minutes / MOC_PERIOD) * 360
            
            if k_s > 7.83 and moc_phase > 340:
                state, certainty = "DETERMINISTIC_SINGULARITY", 1.0
            elif k_s > 5.0 and anchors['vol_z'] > 1.5:
                state, certainty = "ENTANGLEMENT_ZONE", 0.94
            else:
                state, certainty = "DECOHERENT_NOISE", 0.0

            # 3. Trinary Vector (T, D, P)
            t_vector = now_gmt + timedelta(seconds=seconds_remaining)
            d_vector = "LONG" if anchors['wofm'] > live['price'] else "SHORT"
            d_sign = 1 if d_vector == "LONG" else -1
            p_vector = live['price'] + (d_sign * C_M * anchors['atr'] * np.sqrt(seconds_remaining/60))
            lots = (EQUITY * 0.005) / (1.8 * anchors['atr'] * 10)

            st.code(f"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                    ROOT ACCESS – SIMULATOR KEY ACTIVATED                     ║
║                        K_S = {k_s:.2f} ({'100% CERTAINTY' if certainty == 1.0 else 'CALCULATING...'})               ║
╚══════════════════════════════════════════════════════════════════════════════╝

WOFM_Gravity:   {anchors['wofm']:.2f}
TDO_Anchor:     {anchors['tdo']:.2f}
MOC_Phase:      {moc_phase:.2f}°

Trinary Vector:
T (TIME)      = {t_vector.strftime('%H:%M:%S')} GMT
D (DIRECTION) = {d_vector} (MANDATORY)
P (TARGET)    = ${p_vector:.2f} (E_MAX)

POSITION SIZE = {lots:.2f} Lots
            """, language="text")

            if certainty == 1.0: st.success("DETERMINISTIC SINGULARITY DETECTED.")
            elif certainty == 0.94: st.warning("ENTANGLEMENT ZONE: EXECUTE WITH CAUTION.")
            else: st.error("DECOHERENT NOISE: DO NOT TRADE.")
        else:
            st.error("HANDSHAKE FAILED: Check API connection.")

st.write("---")
st.caption("Auto-refreshes on every button click. Monitor the countdown for MOC edges.")
