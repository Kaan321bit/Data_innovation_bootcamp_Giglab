"""
This was final mock up of the potential artist analysis that can be achieved from better data.
Get this event_data.xlsx by first running fake_data.py
Then to run this file type streamlit run app_ai.py in terminal
"""

import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt


# -----------------------------
# LOAD DATA
# -----------------------------
df = pd.read_excel("event_data.xlsx")

# -----------------------------
# CLEAN TEXT
# -----------------------------
df["Artist Name"] = df["Artist Name"].str.strip().str.lower()

# -----------------------------
# FIX NUMERIC DATA
# -----------------------------
df["Attendance"] = pd.to_numeric(df["Attendance"], errors="coerce")
df["Bar Take"] = pd.to_numeric(df["Bar Take"], errors="coerce")

# Spend per Head
df["Spend per Head"] = df.apply(
    lambda row: row["Bar Take"] / row["Attendance"]
    if pd.notnull(row["Bar Take"]) and pd.notnull(row["Attendance"]) and row["Attendance"] > 0
    else 0,
    axis=1
)

# -----------------------------
# AGGREGATE METRICS
# -----------------------------
metrics = df.groupby("Artist Name").agg(
    Avg_Attendance=("Attendance", "mean"),
    Avg_SPH=("Spend per Head", "mean"),
    Shows=("Artist Name", "count")
).reset_index()


"""
In order to calculate an average of these very low - very high questions they are each given a number score""
"""
# -----------------------------
# SCORING FUNCTIONS
# -----------------------------
def score_engagement(val):
    return {
        "very low": 20,
        "low": 40,
        "medium": 60,
        "high": 80,
        "very high": 100
    }.get(str(val).lower(), 0)

def score_reaction(val):
    return {
        "passive": 25,
        "engaged": 60,
        "highly energetic": 100,
        "leaving mid-set": 10
    }.get(str(val).lower(), 0)

def score_vibe(val):
    return {
        "poor": 25,
        "average": 50,
        "good": 75,
        "excellent": 100
    }.get(str(val).lower(), 0)

# -----------------------------
# PERFORMANCE CALCULATION
# -----------------------------
def calculate_artist_performance(artist):
    artist_data = df[df["Artist Name"] == artist]

    engagement = artist_data["Crowd Engagement"].apply(score_engagement).mean()
    retention = artist_data["Crowd Retention (%)"].mean()
    reaction = artist_data["Audience Reaction"].apply(score_reaction).mean()
    vibe = artist_data["Artist Match Venue Vibe"].apply(score_vibe).mean()

    """
    Each question is given a weight to how much they contribute to the artist performance average score
    based on their significance, this can be changed and modified
    """
    overall = round(
        engagement * 0.3 +
        retention * 0.3 +
        reaction * 0.2 +
        vibe * 0.2,
        1
    )

    return {
        "overall": overall,
        "engagement": round(engagement, 1),
        "retention": round(retention, 1),
        "reaction": round(reaction, 1),
        "vibe": round(vibe, 1)
    }

"""
This is to give an idea to what AI could generate as a summary about the artist and what types
of crowds they bring to the venue. Right now no AI is used and it is very rigid. In reality it would
be AI making this summary based on comments from the reports given by the venue and statistics from sph
and attendance.
"""

# -----------------------------
# FAKE AI INSIGHTS
# -----------------------------
def fake_ai_insights(profile):
    if profile["shows"] >= 5:
        reliability = "high"
    elif profile["shows"] >= 2:
        reliability = "medium"
    else:
        reliability = "low"

    if profile["sph"] > 7:
        crowd = "high energy, strong spend"
    elif profile["sph"] > 4:
        crowd = "moderate energy"
    else:
        crowd = "lower energy"

    if profile["avg_attendance"] > 1200:
        risk = "high demand"
    elif profile["avg_attendance"] > 600:
        risk = "balanced"
    else:
        risk = "low risk"

    return f"{crowd} audience, {reliability} reliability, {risk} profile."

# -----------------------------
# STREAMLIT UI
# -----------------------------
st.title("🎤 Artist Dashboard")

artist_list = sorted(metrics["Artist Name"].unique())
artist = st.selectbox("Select Artist", artist_list)

artist_data = metrics[metrics["Artist Name"] == artist].iloc[0]

# -----------------------------
# HEADER
# -----------------------------
st.header(artist.title())

col1, col2 = st.columns(2)
col1.metric("Avg Attendance", f"{artist_data['Avg_Attendance']:.0f}")
col2.metric("Spend per Head", f"£{artist_data['Avg_SPH']:.2f}")

# -----------------------------
# AI INSIGHT
# -----------------------------
st.caption("🧠 Insight")
profile = {
    "shows": artist_data["Shows"],
    "avg_attendance": artist_data["Avg_Attendance"],
    "sph": artist_data["Avg_SPH"]
}
st.write(fake_ai_insights(profile))

# -----------------------------
# ARTIST PERFORMANCE (COMPACT + BARS)
# -----------------------------
perf = calculate_artist_performance(artist)

st.markdown(f"### 🎯 Artist Performance: {perf['overall']}%")

with st.expander("View Breakdown"):
    st.write("**Engagement**")
    st.progress(perf["engagement"] / 100)

    st.write("**Retention**")
    st.progress(perf["retention"] / 100)

    st.write("**Reaction**")
    st.progress(perf["reaction"] / 100)

    st.write("**Vibe Match**")
    st.progress(perf["vibe"] / 100)

# -----------------------------
# ATTENDANCE CHART
# -----------------------------
st.subheader("Attendance Trend")

show_data = df[df["Artist Name"] == artist]["Attendance"].reset_index(drop=True)

fig, ax = plt.subplots()
ax.plot(show_data, marker='o')
ax.set_ylabel("Attendance")
ax.set_xlabel("Show #")

st.pyplot(fig)