# ================================================
# STOCK MARKET DASHBOARD - SINGLE FILE VERSION
# ================================================
# Run these commands first in your terminal:
# pip install streamlit yfinance pandas plotly
#
# Then run: streamlit run app.py
# ================================================

import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import numpy as np

# Page configuration
st.set_page_config(
    page_title="Stock Market Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: 700;
        background: linear-gradient(90deg, #1f77b4, #ff7f0e);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
    }
    .stock-ticker {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
    }
    .stMetric {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<h1 class="main-header">📈 Stock Market Dashboard</h1>', unsafe_allow_html=True)
st.markdown("### Real-time stock analysis and visualization", unsafe_allow_html=True)
st.divider()

# ==================== SIDEBAR ====================
with st.sidebar:
    st.header("⚙️ Dashboard Controls")
    
    # Stock ticker input
    ticker_input = st.text_input(
        "Stock Ticker Symbol",
        value="AAPL",
        placeholder="e.g. AAPL, TSLA, RELIANCE.NS, GOOGL"
    )
    
    # Quick select buttons
    st.write("**Quick Select:**")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("AAPL"): ticker_input = "AAPL"
        if st.button("TSLA"): ticker_input = "TSLA"
        if st.button("MSFT"): ticker_input = "MSFT"
    with col2:
        if st.button("GOOGL"): ticker_input = "GOOGL"
        if st.button("AMZN"): ticker_input = "AMZN"
        if st.button("RELIANCE.NS"): ticker_input = "RELIANCE.NS"
    
    st.divider()
    
    # Time period
    period_options = {
        "1 Month": "1mo",
        "3 Months": "3mo",
        "6 Months": "6mo",
        "1 Year": "1y",
        "2 Years": "2y",
        "5 Years": "5y",
        "YTD": "ytd",
        "Max": "max"
    }
    selected_period = st.selectbox("Time Period", list(period_options.keys()), index=3)
    period = period_options[selected_period]
    
    # Chart type
    chart_type = st.radio("Chart Type", ["Line", "Candlestick"], horizontal=True)
    
    st.divider()
    
    # Technical Indicators
    st.subheader("Technical Indicators")
    show_sma = st.checkbox("Show SMA", value=True)
    show_ema = st.checkbox("Show EMA", value=False)
    
    sma_period = st.slider("SMA Period", 5, 200, 20, step=5, disabled=not show_sma)
    ema_period = st.slider("EMA Period", 5, 200, 20, step=5, disabled=not show_ema)
    
    st.divider()
    
    # Compare stocks
    st.subheader("Compare Stocks")
    compare_tickers = st.text_input(
        "Tickers to compare (comma separated)",
        value="",
        placeholder="AAPL,MSFT,GOOGL"
    )
    
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

# ==================== MAIN CONTENT ====================

@st.cache_data(ttl=300)
def load_stock_data(ticker, period):
    try:
        stock = yf.Ticker(ticker)
        hist = stock.history(period=period)
        info = stock.info
        return hist, info
    except:
        return None, None

if ticker_input:
    with st.spinner(f"Loading data for {ticker_input}..."):
        hist_data, stock_info = load_stock_data(ticker_input.upper(), period)
    
    if hist_data is None or hist_data.empty:
        st.error(f"❌ Could not fetch data for **{ticker_input}**. Please check the ticker.")
        st.stop()
    
    # Header Info
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        company_name = stock_info.get('longName', stock_info.get('shortName', ticker_input.upper()))
        st.markdown(f"### {company_name}")
        st.markdown(f"<span class='stock-ticker'>{ticker_input.upper()}</span>", unsafe_allow_html=True)
    
    with col2:
        current_price = hist_data['Close'].iloc[-1]
        prev_close = hist_data['Close'].iloc[-2] if len(hist_data) > 1 else current_price
        change = current_price - prev_close
        change_pct = (change / prev_close) * 100 if prev_close != 0 else 0
        
        st.metric("Current Price", f"${current_price:,.2f}", f"{change:+.2f} ({change_pct:+.2f}%)")
    
    with col3:
        volume = hist_data['Volume'].iloc[-1]
        st.metric("Volume", f"{volume:,.0f}")
    
    st.divider()
    
    # Key Metrics
    st.subheader("📊 Key Metrics")
    m1, m2, m3, m4 = st.columns(4)
    
    with m1:
        market_cap = stock_info.get('marketCap')
        if market_cap:
            if market_cap >= 1e12: market_cap_str = f"${market_cap/1e12:.2f}T"
            elif market_cap >= 1e9: market_cap_str = f"${market_cap/1e9:.2f}B"
            else: market_cap_str = f"${market_cap/1e6:.2f}M"
        else:
            market_cap_str = "N/A"
        st.metric("Market Cap", market_cap_str)
    
    with m2:
        pe = stock_info.get('trailingPE')
        st.metric("P/E Ratio", f"{pe:.2f}" if pe else "N/A")
    
    with m3:
        high_52 = stock_info.get('fiftyTwoWeekHigh')
        st.metric("52W High", f"${high_52:,.2f}" if high_52 else "N/A")
    
    with m4:
        low_52 = stock_info.get('fiftyTwoWeekLow')
        st.metric("52W Low", f"${low_52:,.2f}" if low_52 else "N/A")
    
    st.divider()
    
    # Chart Data Preparation
    chart_df = hist_data.copy()
    
    if show_sma:
        chart_df[f'SMA_{sma_period}'] = chart_df['Close'].rolling(window=sma_period).mean()
    if show_ema:
        chart_df[f'EMA_{ema_period}'] = chart_df['Close'].ewm(span=ema_period, adjust=False).mean()
    
    # Interactive Chart
    st.subheader(f"📉 Price Chart ({selected_period})")
    
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.03,
        row_heights=[0.7, 0.3],
        subplot_titles=(f"{ticker_input.upper()} Price", "Volume")
    )
    
    # Price trace
    if chart_type == "Line":
        fig.add_trace(go.Scatter(
            x=chart_df.index, y=chart_df['Close'],
            mode='lines', name='Close Price',
            line=dict(color='#1f77b4', width=2.5)
        ), row=1, col=1)
    else:
        fig.add_trace(go.Candlestick(
            x=chart_df.index,
            open=chart_df['Open'], high=chart_df['High'],
            low=chart_df['Low'], close=chart_df['Close'],
            name='OHLC',
            increasing_line_color='#00C853',
            decreasing_line_color='#FF1744'
        ), row=1, col=1)
    
    # Indicators
    if show_sma:
        fig.add_trace(go.Scatter(
            x=chart_df.index, y=chart_df[f'SMA_{sma_period}'],
            mode='lines', name=f'SMA ({sma_period})',
            line=dict(color='#FF9800', width=2, dash='dash')
        ), row=1, col=1)
    
    if show_ema:
        fig.add_trace(go.Scatter(
            x=chart_df.index, y=chart_df[f'EMA_{ema_period}'],
            mode='lines', name=f'EMA ({ema_period})',
            line=dict(color='#9C27B0', width=2, dash='dash')
        ), row=1, col=1)
    
    # Volume
    colors = ['#00C853' if c >= o else '#FF1744' for c, o in zip(chart_df['Close'], chart_df['Open'])]
    fig.add_trace(go.Bar(
        x=chart_df.index, y=chart_df['Volume'],
        name='Volume', marker_color=colors, opacity=0.7
    ), row=2, col=1)
    
    fig.update_layout(
        height=650,
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        hovermode='x unified',
        template="plotly_white"
    )
    fig.update_xaxes(rangeslider_visible=False)
    fig.update_yaxes(title_text="Price (USD)", row=1, col=1)
    fig.update_yaxes(title_text="Volume", row=2, col=1)
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Raw Data
    with st.expander("📋 View Raw Data"):
        st.dataframe(
            hist_data[['Open', 'High', 'Low', 'Close', 'Volume']].round(2),
            use_container_width=True, height=300
        )
    
    # Stock Comparison
    if compare_tickers.strip():
        st.divider()
        st.subheader("📊 Stock Comparison")
        
        compare_list = [t.strip().upper() for t in compare_tickers.split(",") if t.strip()]
        
        if compare_list:
            comparison_data = {}
            progress = st.progress(0)
            
            for i, comp_ticker in enumerate(compare_list):
                progress.progress((i + 1) / len(compare_list))
                try:
                    comp_hist, _ = load_stock_data(comp_ticker, period)
                    if comp_hist is not None and not comp_hist.empty:
                        comparison_data[comp_ticker] = comp_hist['Close']
                except:
                    pass
            
            progress.empty()
            
            if comparison_data:
                compare_df = pd.DataFrame(comparison_data)
                compare_df_norm = compare_df / compare_df.iloc[0] * 100
                
                fig_compare = go.Figure()
                for col in compare_df_norm.columns:
                    fig_compare.add_trace(go.Scatter(
                        x=compare_df_norm.index, y=compare_df_norm[col],
                        mode='lines', name=col, line=dict(width=2.5)
                    ))
                
                fig_compare.update_layout(
                    title="Normalized Price Performance (Base = 100)",
                    height=450,
                    template="plotly_white",
                    hovermode='x unified',
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
                )
                st.plotly_chart(fig_compare, use_container_width=True)
                
                # Performance summary
                st.write("**Performance Summary**")
                perf_data = []
                for ticker, prices in comparison_data.items():
                    perf = ((prices.iloc[-1] / prices.iloc[0]) - 1) * 100
                    perf_data.append({
                        "Ticker": ticker,
                        "Start Price": f"${prices.iloc[0]:.2f}",
                        "End Price": f"${prices.iloc[-1]:.2f}",
                        "Return %": f"{perf:+.2f}%"
                    })
                st.dataframe(pd.DataFrame(perf_data), use_container_width=True)

# Footer
st.divider()
st.caption("**Disclaimer**: For educational purposes only. Not financial advice.")

if not ticker_input:
    st.info("👆 Enter a stock ticker in the sidebar to begin!")