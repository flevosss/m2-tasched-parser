from __future__ import annotations

import argparse
import csv
from icalendar import Calendar, Event
import datetime as dt

#this function reads the CSV file and returns a list of sessions
def get_sessions_for_ta(csv_filename: str, ta_name: str):
    target_index = -1
    with open(csv_filename, newline='', encoding='latin-1') as file:
        rows = list(csv.reader(file, delimiter=';'))

    if not rows:
        print('Empty CSV')
        return 0
    
    header = rows[0]
    for i, val in enumerate(header):
        if val.strip() == ta_name:
            target_index = i

    if target_index == -1:
        print(f"{ta_name} not found in the schedule.")
        return 0
        
    # now loop through the dates and find the rows with a 1 in the target column
    previous_date = None
    sessions = []
    for row in rows[1:]: # we skip the header
        if row[3]:  # If there's a date in this row, update previous_date
            previous_date = row[3]
        
        if row[target_index].strip() == '1':  # session is assigned
            date = row[3] if row[3] else previous_date
            time = row[4]
            # Handle case where time is missing
            if not time or not time.strip():
                time = "00:00"
            hours = row[6].replace('h', '')
            description = row[7] + " " + row[8]
            session = Session(date, time, float(hours), description)
            sessions.append(session)
    return sessions

def create_ical_file(sessions: list[Session], output_filename: str = 'schedule.ics'):
    cal = create_ical(sessions)
    with open(output_filename, 'wb') as file:
        file.write(cal.to_ical())

def create_ical(sessions: list[Session]):
    cal = Calendar()
    cal.add("X-WR-CALNAME", "M2 TA Schedule")
    for session in sessions:
        event = Event()
        event.add('summary', session.description)
        event.add('dtstart', session.date)
        event.add('dtend', session.date + session.hours)
        cal.add_component(event)
    return cal

class Session:
    def __init__(self, date_str: str, time_str: str, hours: float, description: str):
        current_year = dt.datetime.now().year
        start_time_str = time_str.split('-')[0]
        combined_datetime_str = f"{date_str} {current_year} {start_time_str}"
        self.date = dt.datetime.strptime(combined_datetime_str, '%d %b %Y %H:%M')
        self.time = time_str
        self.hours = dt.timedelta(hours=hours)
        self.description = description

    def __str__(self):
        return f"Session(date={self.date}, time={self.time}, hours={self.hours}, description={self.description})"

if __name__ == "__main__":
    # Set up argument parser
    parser = argparse.ArgumentParser(description='Generate iCal schedule for a TA')
    parser.add_argument('csv_file', type=str, 
                       help='Path to the CSV schedule file')
    parser.add_argument('--ta', type=str, required=True, 
                       help='Name of the TA')
    parser.add_argument('--output', '-o', type=str, 
                       help='Output filename for the iCal file (default: auto-generated)')
    args = parser.parse_args()
    
    csv_file = args.csv_file
    ta_name = args.ta
    
    sessions = get_sessions_for_ta(csv_file, ta_name)
    
    if sessions:
        if args.output:
            output_filename = args.output
        else:
            output_filename = ta_name.lower().replace(' ', '_') + '_schedule.ics'
        
        create_ical_file(sessions, output_filename)
        print(f"Created calendar file: {output_filename}")
        print(f"Total sessions: {len(sessions)}")
    else:
        print("No sessions found.")