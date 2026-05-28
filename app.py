import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import logging
import asyncio

from app.data.schwab_client import schwab_client
from app.indicators.ema import EMAIndicator
from app.indicators.pivot import PivotPoints
from app.strategies.ripster import RipsterEMACloudStrategy
from app.scanners.scanner import scanner

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

ema_engine = EMAIndicator()

def create_fancy_trading_chart(data, pivots, ticker_str):
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, 
                        vertical_spacing=0.03, subplot_titles=(f'{ticker_str} Price Action & EMAs', 'Volume'), 
                        row_heights=[0.8, 0.2])

    col_open = next((col for col in data.columns if col.startswith('Open')), 'Open')
    col_high = next((col for col in data.columns if col.startswith('High')), 'High')
    col_low = next((col for col in data.columns if col.startswith('Low')), 'Low')
    col_close = next((col for col in data.columns if col.startswith('Close')), 'Close')
    col_volume = next((col for col in data.columns if col.startswith('Volume')), 'Volume')

    fig.add_trace(go.Candlestick(x=data.index, open=data[col_open], high=data[col_high], low=data[col_low], close=data[col_close], name='Price'), row=1, col=1)

    fig.add_trace(go.Scatter(x=data.index, y=data['EMA34'], line=dict(color='rgba(0,0,0,0)'), hoverinfo='none'), row=1, col=1)
    fig.add_trace(go.Scatter(x=data.index, y=data['EMA50'], line=dict(color='rgba(0,0,0,0)'), name='34/50 Cloud', fill='tonexty', fillcolor='rgba(100, 100, 255, 0.1)'), row=1, col=1)
    fig.add_trace(go.Scatter(x=data.index, y=data['EMA5'], line=dict(color='rgba(0,0,0,0)'), hoverinfo='none'), row=1, col=1)
    fig.add_trace(go.Scatter(x=data.index, y=data['EMA12'], line=dict(color='rgba(0,0,0,0)'), name='5/12 Cloud', fill='tonexty', fillcolor='rgba(0, 255, 100, 0.2)'), row=1, col=1)

    pivot_colors = {"R2": "#FF5733", "R1": "#FF8C33", "PP": "white", "S1": "#33FF57", "S2": "#33FFB8"}
    for level, value in pivots.items():
        fig.add_hline(y=value, line_dash="dash", line_color=pivot_colors.get(level, "grey"),
                      annotation_text=f"{level} {value:.2f}", annotation_position="bottom right", row=1, col=1)

    fig.add_trace(go.Bar(x=data.index, y=data[col_volume], name='Volume', marker_color='lightblue'), row=2, col=1)

    fig.update_layout(
        template='plotly_dark',
        height=700,
        showlegend=True,
        xaxis_rangeslider_visible=False,
        yaxis_title='Price (USD)',
        yaxis2_title='Volume'
    )
    return fig

async def fetch_and_analyze(ticker):
    prev_day, intraday_data = await schwab_client.get_stock_data(ticker)

    if prev_day is None or intraday_data is None:
        return None

    pivots = PivotPoints.calculate(prev_day)
    intraday_data = ema_engine.calculate(intraday_data)
    signal_info = RipsterEMACloudStrategy.generate_signal(intraday_data, ticker=ticker)
    
    return {
        "ticker": ticker,
        "pivots": pivots,
        "intraday_data": intraday_data,
        "signal_info": signal_info
    }

async def run_analysis_for_tickers_async(tickers_to_analyze):
    tasks = [fetch_and_analyze(ticker) for ticker in tickers_to_analyze]
    results = await asyncio.gather(*tasks)
    return results

def render_analysis(results):
    for result in results:
        if result is None:
            continue

        ticker = result['ticker']
        st.divider()
        st.header(f"Analysis for: {ticker}")
        
        signal_info = result['signal_info']
        pivots = result['pivots']
        intraday_data = result['intraday_data']
        
        col1, col2 = st.columns([1, 2.5])
        with col1:
            st.metric(label="Current Price", value=f"${signal_info['current_price']:.2f}")
            st.metric(label="Signal", value=signal_info['signal'])
            with st.expander("Signal & Risk Details", expanded=True):
                st.write(f"**Reason:** {signal_info['reason']}")
                st.write(f"**Risk/Stop:** {signal_info['stop_loss']}")
            with st.expander("Daily Pivot Levels"):
                st.json(pivots)
        with col2:
            chart = create_fancy_trading_chart(intraday_data, pivots, ticker)
            st.plotly_chart(chart, use_container_width=True)

st.set_page_config(page_title="Trading Analysis Dashboard", layout="wide", initial_sidebar_state="expanded")
st.title("🚀 Advanced Trading Analysis Dashboard")
st.write("Modular platform powered by async data fetching and modular indicator engines.")

try:
    with open('watchlist.txt', 'r') as f:
        watchlist = [""] + [line.strip().upper() for line in f if line.strip()]
except FileNotFoundError:
    st.error("`watchlist.txt` not found. Please create it.")
    st.stop()

st.sidebar.header("Analysis Options")
selected_ticker = st.sidebar.selectbox("Analyze a Single Stock", watchlist)

if st.sidebar.button("Analyze Selected Stock"):
    if selected_ticker:
        with st.spinner(f"Fetching data for {selected_ticker}..."):
            results = asyncio.run(run_analysis_for_tickers_async([selected_ticker]))
            render_analysis(results)
            st.success("✅ Analysis Complete!")
    else:
        st.sidebar.warning("Please select a stock from the dropdown.")

if st.sidebar.button("Analyze All Stocks", type="primary"):
    with st.spinner(f"Fetching data for {len(watchlist)-1} stocks..."):
        results = asyncio.run(run_analysis_for_tickers_async(watchlist[1:]))
        render_analysis(results)
        st.success("✅ Analysis Complete!")
