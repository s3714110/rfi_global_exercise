from pathlib import Path

import pandas as pd
import pyreadstat
import streamlit as st

from report_logic import build_summary, check_monthly_data


ROOT = Path(__file__).resolve().parent

st.title("Corvale Bank Brand NPS Tracker")

df, metadata = pyreadstat.read_sav(str(ROOT / "data" / "Corvale Consumer Pulse Oct26.sav"))
data_dictionary = pd.read_csv(ROOT / "inputs" / "data_dictionary.csv")

if "wave_month" not in df.columns:
    st.error("The survey data is missing the wave_month column.")
    st.stop()

if df["wave_month"].isna().any():
    st.error("Some survey records are missing their wave month. Check the source data.")
    st.stop()

months = sorted(df["wave_month"].unique(), reverse=True)
if not months:
    st.error("No survey months were found in the source data.")
    st.stop()

if any(not float(month).is_integer() for month in months):
    st.error("Survey months must be whole numbers in YYYYMM format. Check the source data.")
    st.stop()

selected_month = st.selectbox("Month (YYYYMM)", months, format_func=lambda month: f"{month:.0f}")

st.subheader("Data checks")
month_to_check = int(selected_month)
try:
    check_monthly_data(df, data_dictionary, month_to_check)
    month_to_check = int((pd.Period(str(month_to_check), freq="M") - 1).strftime("%Y%m"))
    check_monthly_data(df, data_dictionary, month_to_check)
except ValueError as error:
    st.error(f"Checks failed for {month_to_check}:\n\n{error}")
    st.stop()

st.success(f"Data checks passed for {int(selected_month)} and {month_to_check}.")

st.subheader("Summary")
st.warning("The Summary calculations are still under review and should not be used for reporting.")
summary = build_summary(df, int(selected_month), data_dictionary)
st.dataframe(summary, hide_index=True)
