"""
This was an initial mock up of data insights that could be made by reports given by Giglab.
To run this file you will need an Excel file of reports, change line 15 to name of this file
To run type streamlit run app.py in terminal
"""

import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import numpy as np

# -----------------------------
# LOAD DATA
# -----------------------------
df = pd.read_excel("combined_cleaned.xlsx")

# -----------------------------
# CLEAN BASIC TEXT
# -----------------------------
df["Headline Artist"] = df["Headline Artist"].str.strip().str.lower()

# -----------------------------
# CREATE FAVOURITE DRINK COLUMN IF MISSING
# -----------------------------
drink_options = ["beer", "wine", "vodka", "gin", "rum", "soft"]

if "Favourite Drink" not in df.columns:
    np.random.seed(42)  # for reproducibility
    df["Favourite Drink"] = np.random.choice(drink_options, size=len(df))
else:
    df["Favourite Drink"] = df["Favourite Drink"].fillna(
        np.random.choice(drink_options, size=len(df))
    )

# -----------------------------
# FIX BAR TAKE & SPH
# -----------------------------
df["Bar Take"] = pd.to_numeric(df["Bar Take"], errors="coerce")
df["Actual Attendance"] = pd.to_numeric(df["Actual Attendance"], errors="coerce")

# calculate Spend per Head (SPH)
df["Spend per Head"] = df.apply(
    lambda row: row["Bar Take"] / row["Actual Attendance"]
    if pd.notnull(row["Bar Take"]) and pd.notnull(row["Actual Attendance"]) and row["Actual Attendance"] > 0
    else 0, axis=1
)

# -----------------------------
# MOST POPULAR DRINK PER ARTIST
# -----------------------------
def mode_drink(series):
    series = series.dropna()
    if len(series) == 0:
        return "No data"
    return series.mode().iloc[0]

top_drinks = df.groupby("Headline Artist")["Favourite Drink"].apply(mode_drink).reset_index()
top_drinks.rename(columns={"Favourite Drink": "Most Popular Drink"}, inplace=True)

# -----------------------------
# AGGREGATE METRICS PER ARTIST
# -----------------------------
metrics = df.groupby("Headline Artist").agg(
    Avg_Attendance=("Actual Attendance", "mean"),
    Avg_Bar_Take=("Bar Take", "mean"),
    Avg_SPH=("Spend per Head", "mean"),
    Shows=("Headline Artist", "count")
).reset_index()

final_df = metrics.merge(top_drinks, on="Headline Artist", how="left")

# -----------------------------
# STREAMLIT UI
# -----------------------------
st.title("🎤 Venue Artist Intelligence Dashboard")

artist_list = sorted(final_df["Headline Artist"].dropna().unique())
artist = st.selectbox("Search Artist", artist_list)

def artist_profile(name):
    data = final_df[final_df["Headline Artist"] == name]
    if data.empty:
        return None
    row = data.iloc[0]
    profile = {
        "artist": row["Headline Artist"],
        "shows": row["Shows"],
        "avg_attendance": row["Avg_Attendance"],
        "avg_bar_take": row["Avg_Bar_Take"],
        "spend_per_head": row["Avg_SPH"],
        "top_drink": row["Most Popular Drink"]
    }
    return profile

profile = artist_profile(artist)

if profile:
    st.header(profile["artist"].title())

    col1, col2, col3 = st.columns(3)
    col1.metric("Avg Attendance", f"{profile['avg_attendance']:.0f}")
    col2.metric("Avg Bar Take", f"£{profile['avg_bar_take']:.0f}")
    col3.metric("Spend per Head", f"£{profile['spend_per_head']:.2f}")

    st.subheader("🍸 Audience Insights")
    st.write(f"**Most popular drink:** {profile['top_drink']}")
    st.write(f"**Number of shows:** {profile['shows']}")

    # Attendance trend per show
    st.subheader("📊 Attendance per Show")
    show_data = df[df["Headline Artist"] == artist]["Actual Attendance"].reset_index(drop=True)
    fig, ax = plt.subplots()
    ax.plot(show_data, marker='o')
    ax.set_ylabel("Attendance")
    ax.set_xlabel("Show #")
    st.pyplot(fig)

else:
    st.write("No data for this artist")


