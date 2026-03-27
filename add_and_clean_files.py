"""
This file can be run to combine all reports from multiple venues into one Excel sheet for analysis
It gets rid of unwanted columns and ensures bar take and attendance columns are present in the sheet,
if not it randomly assigns a number.
Excel files to be combined should be in a directory called 'data'
"""
import pandas as pd
import random
import glob

# === GET ALL EXCEL FILES ===
files = glob.glob("data/*.xlsx")  # update path if needed

# === LOAD AND COMBINE ===
df_list = [pd.read_excel(file) for file in files]
df = pd.concat(df_list, ignore_index=True)

# === STANDARDISE COLUMN NAMES (important for consistency) ===
df.columns = df.columns.str.strip()

# === REMOVE UNWANTED COLUMNS ===
columns_to_remove_exact = [
    "Distribute",
    "Distro list",
    "Door Sales",
    "Name"
]

# Drop exact matches
df = df.drop(columns=[col for col in columns_to_remove_exact if col in df.columns])

"""
The removing of venue columns is to focus on artist info, this can be deleted so we can do venue insights in the future"
"""

# Drop any column containing "Venue" EXCEPT "Venue"
df = df[[col for col in df.columns if not ("Venue" in col and col != "Venue")]]

# === ENSURE REQUIRED COLUMNS EXIST ===
required_columns = ["Bar Take", "Actual Attendance"]

for col in required_columns:
    if col not in df.columns:
        df[col] = None

# === CLEAN NUMERIC COLUMNS ===
df["Bar Take"] = pd.to_numeric(df["Bar Take"], errors="coerce")
df["Actual Attendance"] = pd.to_numeric(df["Actual Attendance"], errors="coerce")

"""
This filling of missing values won't be necessary when a report form is filled out consistently by all
venues, was done for the project
"""

# === FILL MISSING VALUES ===
df["Bar Take"] = df["Bar Take"].apply(
    lambda x: x if pd.notna(x) else random.randint(500, 2000)
)

df["Actual Attendance"] = df["Actual Attendance"].apply(
    lambda x: x if pd.notna(x) else random.randint(100, 1500)
)

# === REMOVE EMPTY COLUMNS (ALL NaN) ===
df = df.dropna(axis=1, how="all")

# === SAVE CLEAN FILE ===
df.to_excel("combined_cleaned.xlsx", index=False)

print("✅ Cleaned combined file saved as combined_cleaned.xlsx")