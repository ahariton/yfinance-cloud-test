
import streamlit as st
import yfinance as yf
import pandas as pd
import time

st.title("Yahoo Finance Cloud Test")

st.write("yfinance version:", yf.__version__)

symbols_input = st.text_area(
    "Symbols",
    "AAPL, MSFT, NVDA, SMCI, TSLA, NFLX, AMD, AMKR, INTC, COIN"
)

if st.button("Run uncached test"):

    symbols = sorted(set(
        s.strip().upper()
        for s in symbols_input.replace("\n", ",").split(",")
        if s.strip()
    ))

    start = time.perf_counter()

    with st.spinner(f"Downloading {len(symbols)} symbols..."):

        prices = yf.download(
            symbols,
            period="1y",
            interval="1d",
            auto_adjust=False,
            group_by="ticker",
            threads=8,
            progress=False
        )

    elapsed = time.perf_counter() - start

    results = []

    for symbol in symbols:

        try:
            df = prices[symbol].dropna(
                subset=["Close", "High"]
            )

            if df.empty:
                raise ValueError("No price data")

            last = float(df["Close"].iloc[-1])
            high = float(df["High"].max())

            if last <= 0 or high <= 0:
                raise ValueError("Invalid price")

            results.append({
                "Symbol": symbol,
                "Price": round(last, 2),
                "52-week high": round(high, 2),
                "% Off High": round(
                    100 * (high - last) / high, 2
                ),
                "Observations": len(df),
                "Latest Date": str(df.index[-1].date()),
                "Status": "OK"
            })

        except Exception as e:

            results.append({
                "Symbol": symbol,
                "Status": str(e)
            })

    results_df = pd.DataFrame(results)

    success = results_df["Status"].eq("OK").sum()

    c1, c2, c3 = st.columns(3)

    c1.metric("Successful", f"{success}/{len(symbols)}")
    c2.metric("Coverage", f"{success/len(symbols):.2%}")
    c3.metric("Seconds", f"{elapsed:.2f}")

    st.dataframe(results_df)

    st.download_button(
        "Download results",
        results_df.to_csv(index=False),
        "yfinance_cloud_results.csv",
        "text/csv"
    )
