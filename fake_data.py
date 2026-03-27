"""
Run this file to generate mock data to use for artist data insights. Mock data based on new questions
suggestions for the form. 'event_data' is the new Excel file created
"""
import pandas as pd
import random
from datetime import datetime, timedelta

# Number of rows
num_rows = 500

# Sample artist names
artist_names = [f"Artist_{i}" for i in range(1, 100)]

# Options for categorical fields
engagement_levels = ["very low", "low", "medium", "high", "very high"]
audience_reaction = ["passive", "engaged", "highly energetic", "leaving mid-set"]
venue_vibe = ["poor", "average", "good", "excellent"]
ticket_sales = ["low", "medium", "high", "very high"]
bar_performance = ["lower than usual", "normal", "higher than usual"]
crowd_type = ["regular venue crowd", "new audience", "mixed"]
yes_no = ["yes", "no"]
effectiveness = ["low", "medium", "high"]
punctuality = ["early", "on time", "late<15", "late>15"]
soundcheck = ["completed on time", "delayed", "not done"]
set_timing = ["started late", "on time", "overran"]
professionalism = ["none", "minor", "major"]
issues = ["late arrival", "uncooperative", "technical", "behavioural"]
book_again = ["yes", "no", "maybe"]

def random_time():
    base = datetime.strptime("18:00", "%H:%M")
    offset = timedelta(minutes=random.randint(0, 300))
    return (base + offset).strftime("%H:%M")

def random_end_time(start_time):
    start = datetime.strptime(start_time, "%H:%M")
    duration = timedelta(minutes=random.randint(30, 120))
    return (start + duration).strftime("%H:%M")

data = []

for _ in range(num_rows):
    start_time = random_time()
    end_time = random_end_time(start_time)

    row = {
        "Artist Name": random.choice(artist_names),
        "Attendance": random.randint(50, 2000),
        "Capacity of Venue": random.randint(100, 2500),
        "Act Start Time": start_time,
        "Act End Time": end_time,
        "Bar Take": round(random.uniform(500, 20000), 2),
        "Crowd Engagement": random.choice(engagement_levels),
        "Crowd Retention (%)": random.randint(50, 100),
        "Audience Reaction": random.choice(audience_reaction),
        "Artist Match Venue Vibe": random.choice(venue_vibe),
        "Artist Drive Ticket Sales": random.choice(ticket_sales),
        "Bar Performance": random.choice(bar_performance),
        "Type of Crowd": random.choice(crowd_type),
        "Did Artist Promote": random.choice(yes_no),
        "Effectiveness": random.choice(effectiveness),
        "Artist Punctuality": random.choice(punctuality),
        "Soundcheck": random.choice(soundcheck),
        "Set Timing": random.choice(set_timing),
        "Artist Professionalism": random.choice(professionalism),
        "Nature of Issue": random.choice(issues),
        "Would You Book Again": random.choice(book_again),
        "Why": "Sample feedback text " + str(random.randint(1, 1000))
    }

    data.append(row)

# Create DataFrame
df = pd.DataFrame(data)

# Save to Excel
file_name = "event_data.xlsx"
df.to_excel(file_name, index=False)

print(f"Excel file '{file_name}' generated with {num_rows} rows.")