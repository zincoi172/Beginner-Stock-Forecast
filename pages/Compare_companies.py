import streamlit as st
import requests
import pandas as pd

st.title("📊 Compare Two Companies")

col1, col2 = st.columns(2)
ticker1 = col1.text_input("Company 1 Ticker:", value="AAPL")
ticker2 = col2.text_input("Company 2 Ticker:", value="MSFT")

def get_data(ticker):
    res = requests.get(f"http://127.0.0.1:8000/analyze/{ticker}")
    return res.json() if res.status_code == 200 else {}

if ticker1 and ticker2:
    data1 = get_data(ticker1)
    data2 = get_data(ticker2)

    if "error" in data1 or "error" in data2:
        st.error("Error loading one or both tickers.")
    else:
        st.subheader(f"Comparison: {ticker1.upper()} vs {ticker2.upper()}")

        metrics = ["eps", "debt_to_equity", "current_ratio", "revenue_growth", "net_income_growth"]
        table = pd.DataFrame({
            ticker1.upper(): [data1[m] for m in metrics],
            ticker2.upper(): [data2[m] for m in metrics]
        }, index=["EPS", "Debt/Equity", "Current Ratio", "Revenue Growth", "Net Income Growth"])

        st.dataframe(table.style.format(precision=2))
