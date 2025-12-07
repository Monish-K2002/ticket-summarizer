import pandas as pd
import datetime
import os
import time
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def get_current_week_date_range():
    """
    Returns the start and end dates of the current week.
    Assumes Monday as the first day of the week.
    """
    today = datetime.date.today()
    days_since_monday = today.weekday() 
    start_of_week = today - datetime.timedelta(days=days_since_monday)
    end_of_week = start_of_week + datetime.timedelta(days=6)
    return start_of_week, end_of_week

def filter_data_by_ticket(filtered_data):
    obj = {}
    for ticket_number, group in filtered_data.groupby(['Ticket Number','Date']):
        obj[ticket_number] = group
    return obj

def fetch_changes(filtered_by_ticket):
    obj = {}
    for ticket_number, group in filtered_by_ticket.items():
        if ticket_number not in obj:
            obj[ticket_number] = group['Changes Done'].tolist()
        else:
            obj[ticket_number].extend(group['Changes Done'].tolist())
    return obj

def summarize_text(ticket_id, updates_text):
    """
    Stateless summarization for a specific ticket.
    """
    prompt = f"""
    You are a technical Project Manager. 
    Summarize the following weekly updates for Ticket {ticket_id} point by point.
    
    Raw Updates:
    {updates_text}
    
    Summary:
    """

    try:
        # Use models.generate_content for stateless calls (no memory of previous tickets)
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.3, # Lower temperature for more factual summaries
            )
        )
        return response.text.strip()
    except Exception as e:
        return f"Error: {e}"

if __name__ == "__main__":
    # Check for API Key
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("GEMINI_API_KEY not found in environment variables.")
        api_key = input("Please enter your Gemini API Key: ").strip()

    ticket_excel_path = r"C:\Users\monis\Downloads\Test.xlsx"
    
    if not os.path.exists(ticket_excel_path):
         print(f"File not found: {ticket_excel_path}")
         print("Please ensure dummy_tickets.xlsx exists or update the path.")
         exit()

    # print(f"Loading data from: {ticket_excel_path}")
    ticket_excel = pd.read_excel(ticket_excel_path)
    
    start_date, end_date = get_current_week_date_range()
    ticket_excel['Date'] = pd.to_datetime(ticket_excel['Date'])

    start_date = pd.to_datetime(start_date)
    end_date = pd.to_datetime(end_date)

    current_week_data = ticket_excel[(ticket_excel['Date'] >= start_date) & (ticket_excel['Date'] <= end_date)]

    filtered_by_ticket = filter_data_by_ticket(current_week_data)
    changes = fetch_changes(filtered_by_ticket)
    
    # print(changes)
    summarized_array = []
    
    # print("\n--- Generating Summaries ---\n")
    for ticket_tuple, change_list in changes.items():
        ticket_id = ticket_tuple[0] # Aggregating by ticket ID
        date = ticket_tuple[1]
        changes_text = "\n".join([f"- {c}" for c in change_list])
        
        summary = summarize_text(ticket_id, changes_text)
        
        # print(f"Ticket: {ticket_id}")
        # print(f"Date: {date}")
        # print(f"Date: {ticket_tuple[1]}") # Include date if needed
        # print(f"Original Changes:\n{changes_text}")
        # print(f"Summary:\n{summary}")
        # print("-" * 20)
        summarized_array.append({"Ticket": ticket_id, "Date": date.strftime("%A"), "Changes": summary})

        time.sleep(0.5)

    # print(summarized_array)

    df = pd.DataFrame(summarized_array)
    df.to_excel(f'summarized_tickets_{datetime.datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx', index=False)
    # print("Created summarized_tickets.xlsx")
