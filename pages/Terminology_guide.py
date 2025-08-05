import streamlit as st

st.title("📚 Stock Terminology Guide")

terms = {
    "EPS": "Earnings Per Share — profit divided by shares. Shows how much a company earns per share.",
    "P/E Ratio": "Price-to-Earnings — how much investors pay for $1 of profit. Lower can mean undervalued.",
    "Revenue": "Total income from business before costs.",
    "Net Income": "Profit after subtracting all expenses.",
    "Cash Flow": "Actual cash earned or spent (not just paper profit).",
    "Debt to Equity": "Financial risk ratio. High = more debt. Lower is safer.",
    "Current Ratio": "Short-term financial health. >1 means company can cover short-term debts.",
}

for term, definition in terms.items():
    st.markdown(f"**{term}**: {definition}")
