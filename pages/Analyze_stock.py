import streamlit as st
import requests
import pandas as pd
import matplotlib.pyplot as plt

st.title("🔍 Analyze a Stock")

ticker = st.text_input("Enter stock ticker:", value="AAPL")

if ticker:
    response = requests.get(f"http://127.0.0.1:8000/analyze/{ticker}")
    if response.status_code == 200:
        data = response.json()

        if "error" in data:
            st.error(data["error"])
        else:
            st.header(f"{ticker.upper()} Stock Overview")

            col1, col2, col3 = st.columns(3)
            col1.metric("📈 EPS", data["eps"])
            col2.metric("🏦 Debt/Equity", data["debt_to_equity"])
            col3.metric("💧 Current Ratio", data["current_ratio"])

            st.subheader("✅ Financial Highlights")
            st.write("**Revenue Growth:**", data["revenue_growth"])
            st.write("**Net Income Growth:**", data["net_income_growth"])

            st.subheader("🤖 Recommendation")
            verdict = data["recommendation"]["verdict"]
            if "Healthy" in verdict:
                st.success(verdict)
            else:
                st.warning(verdict)

            # Trend Chart
            rev = pd.DataFrame(data["revenue"].items(), columns=["Year", "Revenue"])
            ni = pd.DataFrame(data["net_income"].items(), columns=["Year", "Net Income"])
            rev["Revenue"] = rev["Revenue"].str.replace(r"[$,MBT]", "", regex=True).astype(float)
            ni["Net Income"] = ni["Net Income"].str.replace(r"[$,MBT]", "", regex=True).astype(float)
            rev["Year"] = pd.to_datetime(rev["Year"]).dt.year
            ni["Year"] = pd.to_datetime(ni["Year"]).dt.year
            df = rev.merge(ni, on="Year")

            st.subheader("📉 Yearly Revenue vs Net Income")
            fig, ax = plt.subplots(figsize=(5, 2.5))
            ax.plot(df["Year"], df["Revenue"], marker='o', label="Revenue", color="blue")
            ax.plot(df["Year"], df["Net Income"], marker='s', label="Net Income", color="orange")
            ax.set_ylabel("Amount ($B)")
            ax.set_xlabel("Year")
            ax.set_title("Yearly Financial Trend")
            ax.grid(True)
            ax.legend()
            st.pyplot(fig)

            # Quarterly Snapshot
            st.subheader("📆 Quarterly Snapshot")
            stock = requests.get(f"https://query1.finance.yahoo.com/v10/finance/quoteSummary/{ticker}?modules=incomeStatementHistoryQuarterly").json()
            try:
                q_df = pd.DataFrame(stock["quoteSummary"]["result"][0]["incomeStatementHistoryQuarterly"]["incomeStatementHistory"])
                q_df = q_df[["endDate", "totalRevenue", "netIncome"]]
                q_df.columns = ["Quarter", "Revenue", "Net Income"]
                q_df["Quarter"] = pd.to_datetime(q_df["Quarter"].apply(lambda x: x["fmt"]))
                q_df["Revenue"] = q_df["Revenue"].apply(lambda x: x["raw"])
                q_df["Net Income"] = q_df["Net Income"].apply(lambda x: x["raw"])
                q_df.set_index("Quarter", inplace=True)
                st.dataframe(q_df.style.format("${:,.0f}"))
            except:
                st.info("Quarterly data not available for this stock.")
