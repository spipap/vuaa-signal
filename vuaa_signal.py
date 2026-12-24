"""VUAA trend and buy signal.

Install:  pip install yfinance pandas
Run:      python vuaa_signal.py            (VUAA.DE, Xetra, EUR)
          python vuaa_signal.py VUAA.MI    (Milan, EUR)
"""
import sys
import pandas as pd


def load(ticker):
    import yfinance as yf
    df = yf.download(ticker, period="max", auto_adjust=True, progress=False)
    if df.empty:
        sys.exit(f"No data for {ticker}. Check the symbol or your connection.")
    return df["Close"].squeeze().dropna()


def indicators(close):
    d = pd.DataFrame({"close": close})
    d["sma50"] = close.rolling(50).mean()
    d["sma200"] = close.rolling(200).mean()
    delta = close.diff()
    gain = delta.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    d["rsi"] = 100 - 100 / (1 + gain / loss)
    d["drawdown"] = close / close.rolling(252, min_periods=1).max() - 1
    return d.dropna()


def signal(row):
    uptrend = row.sma50 > row.sma200
    if row.drawdown <= -0.10 or row.rsi < 30:
        return "BUY EXTRA: significant dip"
    if uptrend and row.rsi < 70:
        return "BUY: uptrend, not overheated"
    if uptrend:
        return "WAIT: uptrend, but overheated (RSI >= 70)"
    return "WAIT: downtrend (SMA50 below SMA200)"


def backtest(d, monthly=100.0):
    """Invest on the first trading day of each month vs. only on a BUY signal."""
    months = d.index.to_period("M")
    first_days = ~months.duplicated()
    dca_units = units = cash = paid = 0.0
    for row, first in zip(d.itertuples(), first_days):
        if first:
            paid += monthly
            cash += monthly
            dca_units += monthly / row.close
        if cash and signal(row).startswith("BUY"):
            units += cash / row.close
            cash = 0.0
    last = d.close.iloc[-1]
    return paid, dca_units * last, units * last + cash


def main():
    ticker = sys.argv[1] if len(sys.argv) > 1 else "VUAA.DE"
    d = indicators(load(ticker))
    if d.empty:
        sys.exit("Need at least 200 days of history.")
    now = d.iloc[-1]
    print(f"{ticker}  {d.index[-1]:%Y-%m-%d}")
    print(f"Price {now.close:.2f} | SMA50 {now.sma50:.2f} | SMA200 {now.sma200:.2f}")
    print(f"RSI {now.rsi:.0f} | From 1-year high {now.drawdown:.1%}")
    print(f"\n>>> {signal(now)}\n")
    paid, dca, timed = backtest(d)
    print("Backtest, 100 per month (no fees or taxes):")
    print(f"  Paid in:            {paid:,.0f}")
    print(f"  Buy every month:    {dca:,.0f}")
    print(f"  Wait for BUY:       {timed:,.0f}")


if __name__ == "__main__":
    main()
