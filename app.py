import datetime
import pandas as pd
import streamlit as st
import yfinance as yf
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Nifty 50 Advance-Decline Dashboard",
    layout="wide",
    initial_sidebar_state="expanded",
)

NIFTY_50_TICKERS = [
    "ADANIENT.NS",
    "ADANIPORTS.NS",
    "ASIANPAINT.NS",
    "ASTRAL.NS",
    "AUBANK.NS",
    "AXISBANK.NS",
    "BAJAJ-AUTO.NS",
    "BAJAJFINSV.NS",
    "BAJFINANCE.NS",
    "BHARTIARTL.NS",
    "BPCL.NS",
    "BRITANNIA.NS",
    "CIPLA.NS",
    "COALINDIA.NS",
    "DIVISLAB.NS",
    "DRREDDY.NS",
    "EICHERMOT.NS",
    "GRASIM.NS",
    "HCLTECH.NS",
    "HDFC.NS",
    "HDFCBANK.NS",
    "HDFCLIFE.NS",
    "HEROMOTOCO.NS",
    "HINDALCO.NS",
    "HINDUNILVR.NS",
    "ICICIBANK.NS",
    "INDUSINDBK.NS",
    "INFY.NS",
    "ITC.NS",
    "JSWSTEEL.NS",
    "KOTAKBANK.NS",
    "LT.NS",
    "M&M.NS",
    "MARUTI.NS",
    "NESTLEIND.NS",
    "NTPC.NS",
    "ONGC.NS",
    "POWERGRID.NS",
    "RELIANCE.NS",
    "SBILIFE.NS",
    "SBIN.NS",
    "SHREECEM.NS",
    "SUNPHARMA.NS",
    "TATASTEEL.NS",
    "TCS.NS",
    "TITAN.NS",
    "ULTRACEMCO.NS",
    "UPL.NS",
    "WIPRO.NS",
    "TECHM.NS",
]

NIFTY_50_NAMES = {
    "ADANIENT.NS": "Adani Enterprises",
    "ADANIPORTS.NS": "Adani Ports",
    "ASIANPAINT.NS": "Asian Paints",
    "ASTRAL.NS": "Astral",
    "AUBANK.NS": "AU Small Finance Bank",
    "AXISBANK.NS": "Axis Bank",
    "BAJAJ-AUTO.NS": "Bajaj Auto",
    "BAJAJFINSV.NS": "Bajaj Finserv",
    "BAJFINANCE.NS": "Bajaj Finance",
    "BHARTIARTL.NS": "Bharti Airtel",
    "BPCL.NS": "BPCL",
    "BRITANNIA.NS": "Britannia",
    "CIPLA.NS": "Cipla",
    "COALINDIA.NS": "Coal India",
    "DIVISLAB.NS": "Dr. Reddy's Laboratories",
    "DRREDDY.NS": "Dr. Reddy's",
    "EICHERMOT.NS": "Eicher Motors",
    "GRASIM.NS": "Grasim Industries",
    "HCLTECH.NS": "HCL Technologies",
    "HDFC.NS": "HDFC",
    "HDFCBANK.NS": "HDFC Bank",
    "HDFCLIFE.NS": "HDFC Life",
    "HEROMOTOCO.NS": "Hero MotoCorp",
    "HINDALCO.NS": "Hindalco Industries",
    "HINDUNILVR.NS": "Hindustan Unilever",
    "ICICIBANK.NS": "ICICI Bank",
    "INDUSINDBK.NS": "IndusInd Bank",
    "INFY.NS": "Infosys",
    "ITC.NS": "ITC",
    "JSWSTEEL.NS": "JSW Steel",
    "KOTAKBANK.NS": "Kotak Mahindra Bank",
    "LT.NS": "Larsen & Toubro",
    "M&M.NS": "Mahindra & Mahindra",
    "MARUTI.NS": "Maruti Suzuki",
    "NESTLEIND.NS": "Nestlé India",
    "NTPC.NS": "NTPC",
    "ONGC.NS": "ONGC",
    "POWERGRID.NS": "Power Grid Corporation",
    "RELIANCE.NS": "Reliance Industries",
    "SBILIFE.NS": "SBI Life Insurance",
    "SBIN.NS": "State Bank of India",
    "SHREECEM.NS": "Shree Cement",
    "SUNPHARMA.NS": "Sun Pharma",
    "TATASTEEL.NS": "Tata Steel",
    "TCS.NS": "TCS",
    "TITAN.NS": "Titan Company",
    "ULTRACEMCO.NS": "UltraTech Cement",
    "UPL.NS": "UPL",
    "WIPRO.NS": "Wipro",
    "TECHM.NS": "Tech Mahindra",
}

GREEN_COLOR = "#2ecc71"
RED_COLOR = "#e74c3c"
GRAY_COLOR = "#95a5a6"


@st.cache_data(ttl=300)
def fetch_nifty_data(tickers_tuple):
    tickers = list(tickers_tuple)
    errors = []
    rows = []

    try:
        raw_data = yf.download(
            tickers=tickers,
            period="2d",
            interval="1d",
            group_by="ticker",
            threads=True,
            auto_adjust=False,
            progress=False,
        )
    except Exception as exc:
        return pd.DataFrame(), [("download_error", str(exc))]

    for ticker in tickers:
        try:
            if ticker not in raw_data.columns.get_level_values(0):
                raise ValueError("Missing ticker data")

            ticker_frame = raw_data[ticker].dropna(how="all")
            if ticker_frame.shape[0] < 2:
                raise ValueError("Not enough price points")

            latest = ticker_frame.iloc[-1]
            prior = ticker_frame.iloc[-2]
            current_price = float(latest["Close"])
            previous_close = float(prior["Close"])
            pct_change = 0.0
            if previous_close != 0:
                pct_change = (current_price - previous_close) / previous_close * 100

            if current_price > previous_close:
                status = "Advance"
            elif current_price < previous_close:
                status = "Decline"
            else:
                status = "Unchanged"

            rows.append(
                {
                    "Company": NIFTY_50_NAMES.get(ticker, ticker),
                    "Ticker": ticker,
                    "Current Price": current_price,
                    "Previous Close": previous_close,
                    "Change (%)": pct_change,
                    "Status": status,
                }
            )
        except Exception as exc:
            errors.append((ticker, str(exc)))

    return pd.DataFrame(rows), errors


def format_ratio(value):
    if value == float("inf"):
        return "∞"
    return f"{value:.2f}"


def color_change_cell(value):
    if isinstance(value, (int, float)):
        if value > 0:
            return f"color: {GREEN_COLOR};"
        if value < 0:
            return f"color: {RED_COLOR};"
    return ""


def build_breadth_metrics(data_frame):
    advances = int((data_frame["Status"] == "Advance").sum())
    declines = int((data_frame["Status"] == "Decline").sum())
    unchanged = int((data_frame["Status"] == "Unchanged").sum())
    ratio = advances / declines if declines else float("inf")
    return advances, declines, unchanged, ratio


def build_donut_chart(advances, declines, unchanged):
    values = [advances, declines, unchanged]
    labels = ["Advances", "Declines", "Unchanged"]
    colors = [GREEN_COLOR, RED_COLOR, GRAY_COLOR]

    fig = go.Figure(
        data=[
            go.Pie(
                labels=labels,
                values=values,
                hole=0.58,
                marker=dict(colors=colors, line=dict(color="#ffffff", width=2)),
                hoverinfo="label+percent+value",
                textinfo="percent",
            )
        ]
    )
    fig.update_layout(
        margin=dict(t=20, b=20, l=20, r=20),
        showlegend=True,
        legend=dict(orientation="h", y=-0.1, x=0.5, xanchor="center"),
    )
    return fig


def build_outlier_chart(data_frame):
    gainers = data_frame.nlargest(5, "Change (%)")
    losers = data_frame.nsmallest(5, "Change (%)")
    chart_df = pd.concat([gainers, losers])
    chart_df = chart_df.assign(
        Category=["Top Gainer"] * len(gainers) + ["Top Loser"] * len(losers)
    )

    fig = px.bar(
        chart_df,
        x="Ticker",
        y="Change (%)",
        color="Category",
        text="Change (%)",
        color_discrete_map={"Top Gainer": GREEN_COLOR, "Top Loser": RED_COLOR},
        title="Top 5 Gainers and Losers",
    )
    fig.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
    fig.update_layout(
        uniformtext_minsize=10,
        uniformtext_mode="hide",
        xaxis_title="Ticker",
        yaxis_title="Percentage Change",
        margin=dict(t=50, b=40, l=40, r=20),
        showlegend=True,
    )
    return fig


def main():
    st.title("Nifty 50 Advance-Decline Ratio Dashboard")
    st.markdown(
        "Track Nifty 50 market breadth with a live Advance/Decline ratio, clean charts, and a searchable equity table."
    )

    with st.spinner("Fetching latest Nifty 50 data from Yahoo Finance..."):
        symbol_df, fetch_errors = fetch_nifty_data(tuple(NIFTY_50_TICKERS))

    if symbol_df.empty:
        st.error("Unable to load Nifty 50 price data at this time. Please try again later.")
        if fetch_errors:
            st.write("Debug details:")
            st.json(fetch_errors)
        return

    advances, declines, unchanged, ad_ratio = build_breadth_metrics(symbol_df)
    first_row, second_row, third_row = st.columns(3)
    first_row.metric("Advances", f"{advances}", delta=f"+{advances - declines}"
                      if advances >= declines else f"{advances - declines}")
    second_row.metric("Declines", f"{declines}", delta=f"{declines - advances}"
                       if declines >= advances else f"{declines - advances}")
    third_row.metric(
        "Advance / Decline Ratio",
        format_ratio(ad_ratio),
        delta="∞" if ad_ratio == float("inf") else None,
    )

    col1, col2 = st.columns([1, 1])
    col1.plotly_chart(build_donut_chart(advances, declines, unchanged), width="stretch")
    col2.plotly_chart(build_outlier_chart(symbol_df), width="stretch")

    st.markdown("---")
    st.subheader("Nifty 50 Equity Breadth Table")

    search_query = st.text_input("Search tickers or company names", value="", placeholder="e.g. RELIANCE, INFY, HDFC")
    filtered_df = symbol_df.copy()
    if search_query:
        mask = (
            filtered_df["Ticker"].str.contains(search_query, case=False, na=False)
            | filtered_df["Company"].str.contains(search_query, case=False, na=False)
        )
        filtered_df = filtered_df[mask]

    filtered_df = filtered_df.sort_values("Change (%)", ascending=False)
    display_df = filtered_df[
        ["Company", "Ticker", "Current Price", "Previous Close", "Change (%)", "Status"]
    ]
    styled = (
        display_df.style
        .format({"Current Price": "{:.2f}", "Previous Close": "{:.2f}", "Change (%)": "{:+.2f}%"})
        .map(color_change_cell, subset=["Change (%)"])
    )

    st.dataframe(styled, width="stretch", height=620)

    if fetch_errors:
        st.info(
            f"Data for {len(fetch_errors)} ticker(s) could not be loaded due to individual request issues. "
            "See the details below."
        )
        error_table = pd.DataFrame(fetch_errors, columns=["Ticker", "Error"])
        st.dataframe(error_table, width="stretch")

    st.markdown(
        "*Data refresh is cached for 300 seconds to limit Yahoo Finance rate usage and keep the dashboard responsive.*"
    )


if __name__ == "__main__":
    main()
