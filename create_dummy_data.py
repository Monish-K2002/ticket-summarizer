import pandas as pd
import datetime

# Create dummy data
data = {
    'Ticket Number': ['TICKET-123', 'TICKET-123', 'TICKET-456', 'TICKET-456', 'TICKET-789'],
    'Date': [
        datetime.date.today(),
        datetime.date.today(),
        datetime.date.today() - datetime.timedelta(days=1),
        datetime.date.today() - datetime.timedelta(days=1),
        datetime.date.today() - datetime.timedelta(days=2)
    ],
    'Changes Done': [
        'Fixed login bug',
        'Updated user profile styling',
        'Database migration for orders',
        'API endpoint for order history',
        'Updated documentation'
    ]
}

df = pd.DataFrame(data)
df.to_excel('dummy_tickets.xlsx', index=False)
print("Created dummy_tickets.xlsx")
