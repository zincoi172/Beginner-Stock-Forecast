import streamlit as st
import requests
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Single Company Explorer", page_icon="🏢")
st.title("🏢 Single Company Explorer")

ticker = st.text_input("Enter stock ticker (e.g., AAPL, MSFT):", value="AAPL")

if ticker:
    response = requests.get(f"http://127.0.0.1:8000/analyze/{ticker}")
    if response.status_code == 200:
        data = response.json()

        if "error" in data:
            st.error(data["error"])
        else:
            st.header(f"📉 {ticker.upper()} Overview")

            tab1, tab2, tab3 = st.tabs(["📊 Overview", "📈 Yearly Trends", "📅 Quarterly Snapshot"])

            with tab1:
                col1, col2, col3 = st.columns(3)
                col1.metric("EPS", data["eps"])
                col2.metric("Debt/Equity", round(float(data["debt_to_equity"]), 3))
                col3.metric("Current Ratio", round(float(data["current_ratio"]), 3))

                st.subheader("✅ Financial Highlights")
                st.markdown(f"**Revenue Growth:** {data['revenue_growth']}")
                st.markdown(f"**Net Income Growth:** {data['net_income_growth']}")

                st.subheader("🧠 Recommendation")
                verdict = data["recommendation"]["verdict"]
                if "Healthy" in verdict:
                    st.success(verdict)
                else:
                    st.warning(verdict)

            with tab2:
                st.subheader("📉 Yearly Financial Trend")
                rev = pd.DataFrame(data["revenue"].items(), columns=["Year", "Revenue"])
                ni = pd.DataFrame(data["net_income"].items(), columns=["Year", "Net Income"])
                rev["Revenue"] = rev["Revenue"].str.replace(r"[$,MBT]", "", regex=True).astype(float)
                ni["Net Income"] = ni["Net Income"].str.replace(r"[$,MBT]", "", regex=True).astype(float)
                rev["Year"] = pd.to_datetime(rev["Year"]).dt.year
                ni["Year"] = pd.to_datetime(ni["Year"]).dt.year
                df = rev.merge(ni, on="Year")

                fig, ax = plt.subplots(figsize=(6, 3))
                ax.plot(df["Year"], df["Revenue"], marker='o', label="Revenue", color="blue")
                ax.plot(df["Year"], df["Net Income"], marker='s', label="Net Income", color="orange")
                ax.set_ylabel("Amount ($B)")
                ax.set_xlabel("Year")
                ax.set_title("Yearly Financial Trend")
                ax.grid(True)
                ax.legend()
                st.pyplot(fig)

            with tab3:
                st.subheader("📅 Latest Quarterly Income Snapshot")
                try:
                    stock = requests.get(
                        f"https://query1.finance.yahoo.com/v10/finance/quoteSummary/{ticker}?modules=incomeStatementHistoryQuarterly")
                    q_json = stock.json()
                    q_df = pd.DataFrame(q_json["quoteSummary"]["result"][0]["incomeStatementHistoryQuarterly"]["incomeStatementHistory"])
                    q_df = q_df[["endDate", "totalRevenue", "netIncome"]]
                    q_df.columns = ["Quarter", "Revenue", "Net Income"]
                    q_df["Quarter"] = pd.to_datetime(q_df["Quarter"].apply(lambda x: x["fmt"]))
                    q_df["Year"] = q_df["Quarter"].dt.year
                    q_df["Quarter Num"] = q_df["Quarter"].dt.quarter
                    q_df["Revenue"] = q_df["Revenue"].apply(lambda x: x["raw"])
                    q_df["Net Income"] = q_df["Net Income"].apply(lambda x: x["raw"])

                    unique_years = sorted(q_df["Year"].unique(), reverse=True)
                    selected_years = st.multiselect("Select Year(s)", options=unique_years, default=unique_years[:1])
                    selected_quarters = st.multiselect("Select Quarter(s)", options=[1, 2, 3, 4], default=[1, 2, 3, 4])

                    filtered_df = q_df[(q_df["Year"].isin(selected_years)) & (q_df["Quarter Num"].isin(selected_quarters))]
                    filtered_df = filtered_df[["Quarter", "Revenue", "Net Income"]]

                    st.dataframe(filtered_df.style.format({
                        "Revenue": "${:,.0f}",
                        "Net Income": "${:,.0f}",
                    }))
                except:
                    st.warning("Failed to retrieve quarterly data from Yahoo Finance.")