import streamlit as st
from vuaa_signal import load, indicators, signal, backtest

st.set_page_config(page_title="VUAA signal", page_icon="📈")
st.title("VUAA signal")

ticker = st.selectbox("Exchange", ["VUAA.DE", "VUAA.MI"])


@st.cache_data(ttl=3600)
def get(t):
    return indicators(load(t))


try:
    d = get(ticker)
    now = d.iloc[-1]
except (Exception, SystemExit):
    st.error("Couldn't get prices from Yahoo. Try again in a few minutes.")
    st.stop()

text = signal(now)
(st.success if text.startswith("BUY") else st.warning)(text)

a, b = st.columns(2)
a.metric("Price (EUR)", f"{now.close:.2f}", f"{now.close / d.close.iloc[-2] - 1:.2%}")
b.metric("From 1-year high", f"{now.drawdown:.1%}")
st.caption(f"Last price date: {d.index[-1]:%d %b %Y}. RSI: {now.rsi:.0f}")

st.line_chart(d[["close", "sma50", "sma200"]].tail(252))

paid, dca, timed = backtest(d)
st.subheader("100 € per month, past results")
st.write(f"Paid in: **{paid:,.0f} €**")
st.write(f"Buying every month: **{dca:,.0f} €**")
st.write(f"Waiting for a buy signal: **{timed:,.0f} €**")
st.caption("No fees or taxes. Past prices don't predict future ones.")
