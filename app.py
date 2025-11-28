from flask import Flask, render_template, request
from datetime import datetime, timedelta
import pandas as pd
import os

app = Flask(__name__)

# Folder to save Excel files
SAVE_FOLDER = "attendance_files"
os.makedirs(SAVE_FOLDER, exist_ok=True)

# AM/PM time list
def build_times_list(interval_minutes=30):
    times = []
    # AM
    for h in range(1,13):
        for m in range(0,60,interval_minutes):
            times.append(f"{h:02d}:{m:02d} AM")
    # PM
    for h in range(1,13):
        for m in range(0,60,interval_minutes):
            times.append(f"{h:02d}:{m:02d} PM")
    return times

TIMES = build_times_list()

# Convert 12h to 24h
def to_24(time_str):
    return datetime.strptime(time_str, "%I:%M %p").strftime("%H:%M")

# Calculate hours float
def calc_hours(in24, out24):
    t_in = datetime.strptime(in24, "%H:%M")
    t_out = datetime.strptime(out24, "%H:%M")
    if t_out < t_in:
        t_out += timedelta(days=1)
    return round((t_out - t_in).total_seconds()/3600,2)

# Get Excel filename for current month
def get_month_file():
    now = datetime.now()
    filename = f"{SAVE_FOLDER}/{now.month:02d}-{now.year}.xlsx"
    return filename

@app.route("/", methods=["GET","POST"])
def index():
    message = ""
    monthly_total = None
    if request.method=="POST":
        emp = request.form["employee"]
        time_in = request.form["time_in"]
        time_out = request.form["time_out"]

        t_in24 = to_24(time_in)
        t_out24 = to_24(time_out)
        hours = calc_hours(t_in24, t_out24)

        filename = get_month_file()
        today = datetime.now().strftime("%Y-%m-%d")

        # Append to Excel
        if os.path.exists(filename):
            df = pd.read_excel(filename)
        else:
            df = pd.DataFrame(columns=["Date","Employee","Time In","Time Out","Hours"])
        df = pd.concat([df, pd.DataFrame([[today,emp,time_in,time_out,hours]], columns=df.columns)], ignore_index=True)
        df.to_excel(filename, index=False)

        message = f"Saved: {emp} | {time_in}-{time_out} | Hours: {hours}"

        # Calculate monthly total
        monthly_total = df["Hours"].sum()

    return render_template("index.html", times=TIMES, message=message, monthly_total=monthly_total)

if __name__=="__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
