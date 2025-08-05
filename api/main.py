from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import yfinance as yf

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def format_currency(value: float) -> str:
    if value is None:
        return "-"
    if value >= 1e12:
        return f"${value / 1e12:.1f}T"
    elif value >= 1e9:
        return f"${value / 1e9:.1f}B"
    elif value >= 1e6:
        return f"${value / 1e6:.1f}M"
    return f"${value:,.2f}"


def calc_growth(latest: float, previous: float) -> str:
    try:
        growth = ((latest - previous) / previous) * 100
        return f"{growth:.2f}%"
    except:
        return "N/A"


@app.get("/analyze/{ticker}")
def analyze_stock(ticker: str):
    try:
        stock = yf.Ticker(ticker)
        info = stock.get_info()
        financials = stock.financials
        cashflow = stock.cashflow

        # Revenue & Net Income
        revenue = financials.loc["Total Revenue"].dropna() if "Total Revenue" in financials.index else {}
        net_income = financials.loc["Net Income"].dropna() if "Net Income" in financials.index else {}
        cashflow_ops = (
            cashflow.loc["Total Cash From Operating Activities"].dropna()
            if "Total Cash From Operating Activities" in cashflow.index
            else {}
        )

        # Sort years descending
        rev_years = sorted(revenue.keys(), reverse=True)
        ni_years = sorted(net_income.keys(), reverse=True)

        # Calculate YoY growth
        revenue_growth = calc_growth(revenue[rev_years[0]], revenue[rev_years[1]]) if len(rev_years) >= 2 else "N/A"
        net_income_growth = calc_growth(net_income[ni_years[0]], net_income[ni_years[1]]) if len(ni_years) >= 2 else "N/A"

        # Health check
        health_score = 0
        if "N/A" not in revenue_growth and float(revenue_growth.strip('%')) > 0:
            health_score += 1
        if "N/A" not in net_income_growth and float(net_income_growth.strip('%')) > 0:
            health_score += 1
        if info.get("currentRatio", 0) >= 1:
            health_score += 1
        if info.get("debtToEquity", 1000) < 200:
            health_score += 1

        recommendation = {
            "revenue_growth_positive": revenue_growth != "N/A" and float(revenue_growth.strip('%')) > 0,
            "net_income_growth_positive": net_income_growth != "N/A" and float(net_income_growth.strip('%')) > 0,
            "healthy_current_ratio": info.get("currentRatio", 0) >= 1,
            "reasonable_debt": info.get("debtToEquity", 1000) < 200,
            "verdict": "Likely Healthy ✅" if health_score >= 3 else "Needs Review ⚠️"
        }

        return {
            "ticker": ticker.upper(),
            "eps": info.get("trailingEps"),
            "debt_to_equity": info.get("debtToEquity"),
            "current_ratio": info.get("currentRatio"),
            "revenue": {str(k.date()): format_currency(v) for k, v in revenue.items()},
            "net_income": {str(k.date()): format_currency(v) for k, v in net_income.items()},
            "operating_cash_flow": {str(k.date()): format_currency(v) for k, v in cashflow_ops.items()},
            "revenue_growth": revenue_growth,
            "net_income_growth": net_income_growth,
            "recommendation": recommendation
        }

    except Exception as e:
        return {"error": f"Unable to analyze {ticker.upper()}: {str(e)}"}
