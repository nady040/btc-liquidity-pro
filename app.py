import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime

# --- SETTING UP THE PAGE ---
st.set_page_config(page_title="BTC Liquidity Pro", layout="wide")
st.title("🚀 BTC Liquidity & Macro Magnet Dashboard")
st.sidebar.header("Settings")
refresh_rate = st.sidebar.slider("Auto-refresh (minutes)", 1, 15, 5)

# --- THE LOGIC ENGINE ---
def get_data():
    tickers = {"BTC": "BTC-USD", "DXY": "DX-Y.NYB", "Nasdaq": "QQQ"}
    data = yf.download(list(tickers.values()), period="5d", interval="15m", progress=False, auto_adjust=True)
    return data

def get_single_ticker_data(full_data_df, ticker_name):
    if ticker_name in full_data_df.columns.get_level_values(1):
        df = full_data_df.loc[:, pd.IndexSlice[:, ticker_name]].copy()
        df.columns = df.columns.droplevel(1)
        return df.dropna()
    return pd.DataFrame()

# --- FETCH DATA ---
data = get_data()
btc_data = get_single_ticker_data(data, 'BTC-USD')
dxy_data = get_single_ticker_data(data, 'DX-Y.NYB')
nasdaq_data = get_single_ticker_data(data, 'QQQ')

if not btc_data.empty:
    btc_price = btc_data['Close'].iloc[-1]
    recent_high = btc_data['High'].max()
    recent_low = btc_data['Low'].min()
    
    # Calculate Changes
    dxy_change = ((dxy_data['Close'].iloc[-1] / dxy_data['Open'].iloc[-1]) - 1) * 100 if not dxy_data.empty else 0
    nasdaq_change = ((nasdaq_data['Close'].iloc[-1] / nasdaq_data['Open'].iloc[-1]) - 1) * 100 if not nasdaq_data.empty else 0

    # Liquidation Zones
    liq_zones = {
        "Shorts (10x)": recent_low * 1.10,
        "Shorts (25x)": recent_low * 1.04,
        "Longs (10x)": recent_high * 0.90,
        "Longs (25x)": recent_high * 0.96,
    }

    # --- UI LAYOUT ---
    col1, col2, col3 = st.columns(3)
    col1.metric("BTC Price", f"${btc_price:,.2f}")
    col2.metric("DXY Status", f"{dxy_change:.2f}%", delta_color="inverse" if dxy_change > 0 else "normal")
    col3.metric("Nasdaq Status", f"{nasdaq_change:.2f}%")

    st.divider()

    # --- VISUALIZATION ---
    fig = go.Figure()
    # BTC Price Line
    fig.add_trace(go.Scatter(x=btc_data.index, y=btc_data['Close'], name='BTC Price', line=dict(color='gold', width=2)))
    # Add Liquidation Lines
    for label, level in liq_zones.items():
        color = 'red' if 'Shorts' in label else 'green'
        fig.add_hline(y=level, line_dash="dash", line_color=color, annotation_text=label)

    fig.update_layout(title="BTC Price vs. Liquidation Magnet Zones", template="plotly_dark", height=500)
    st.plotly_chart(fig, use_container_width=True)

    # --- FINAL VERDICT BOX ---
    st.subheader("Final Trading Verdict")
    if dxy_change < 0 and nasdaq_change > 0:
        st.success("Verdict: BULLISH BIAS (Macro Alignment: Risk-On)")
    elif dxy_change > 0:
        st.error("Verdict: BEARISH BIAS (Macro Alignment: Risk-Off / Strong Dollar)")
    else:
        st.warning("Verdict: NEUTRAL / WAIT (No clear macro trend)")

else:
    st.error("Data connection failed. Please check your internet or YFinance status.")