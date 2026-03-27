"""
This file was used to work out average ranges and mean of attendance, bar take and sph from reports given by
Giglab. Results stored in newly created Excel file artist_full_analysis. However, we found all the different
figures were inefficient to interpret information about the artist
"""

import pandas as pd

# === LOAD DATA ===
df = pd.read_excel("combined_cleaned.xlsx") #change Excel file to where your reports are

# === CLEAN ARTIST NAMES ===
df["Headline Artist"] = (
    df["Headline Artist"]
    .str.strip()
    .str.lower()
)

# === CLEAN NUMERIC COLUMNS ===
df["Actual Attendance"] = pd.to_numeric(df["Actual Attendance"], errors="coerce")
df["Bar Take"] = pd.to_numeric(df["Bar Take"], errors="coerce")

# === DROP BAD ROWS ===
df = df.dropna(subset=["Headline Artist", "Actual Attendance", "Bar Take"])

# === REMOVE ZERO VALUES ===
df = df[(df["Actual Attendance"] > 0) & (df["Bar Take"] > 0)]

# === CALCULATE SPEND PER HEAD ===
df["Spend Per Head"] = df["Bar Take"] / df["Actual Attendance"]

# === FILTER ARTISTS WITH 2+ SHOWS ===
counts = df["Headline Artist"].value_counts()
valid_artists = counts[counts >= 2].index
df = df[df["Headline Artist"].isin(valid_artists)]

# === GROUP ALL METRICS ===
result = df.groupby("Headline Artist").agg(
    # Attendance
    att_low=("Actual Attendance", "min"),
    att_high=("Actual Attendance", "max"),
    att_mean=("Actual Attendance", "mean"),

    # Bar Take
    bar_low=("Bar Take", "min"),
    bar_high=("Bar Take", "max"),
    bar_mean=("Bar Take", "mean"),

    # Spend Per Head
    sph_low=("Spend Per Head", "min"),
    sph_high=("Spend Per Head", "max"),
    sph_mean=("Spend Per Head", "mean"),

    count=("Headline Artist", "count")
).reset_index()

# === ROUND VALUES ===
result[[
    "att_low", "att_high", "att_mean",
    "bar_low", "bar_high", "bar_mean",
    "sph_low", "sph_high", "sph_mean"
]] = result[[
    "att_low", "att_high", "att_mean",
    "bar_low", "bar_high", "bar_mean",
    "sph_low", "sph_high", "sph_mean"
]].round(2)

# === CREATE NICE RANGE COLUMNS ===
result["Attendance Range"] = (
    result["att_low"].astype(int).astype(str) + " - " +
    result["att_high"].astype(int).astype(str)
)

result["Bar Range"] = (
    "£" + result["bar_low"].astype(int).astype(str) + " - £" +
    result["bar_high"].astype(int).astype(str)
)

result["SPH Range"] = (
    "£" + result["sph_low"].astype(str) + " - £" +
    result["sph_high"].astype(str)
)

# === SORT BY BEST METRIC (SPH) ===
result = result.sort_values(by="sph_mean", ascending=False)

# === FINAL OUTPUT COLUMNS ===
final = result[[
    "Headline Artist",
    "Attendance Range",
    "Bar Range",
    "SPH Range",
    "att_mean",
    "bar_mean",
    "sph_mean",
    "count"
]]

# === PRINT ===
print(final)

# === SAVE ===
final.to_excel("artist_full_analysis.xlsx", index=False)

print("✅ Saved as artist_full_analysis.xlsx")