import pandas as pd
import xml.etree.ElementTree as ET

# 1. Parse XML
tree = ET.parse('export.xml')
root = tree.getroot()

# 2. Extract Step Count records
records = []
for record in root.findall('Record'):
    if record.get('type') == 'HKQuantityTypeIdentifierStepCount':
        records.append({
            'timestamp': record.get('startDate'),
            'steps': int(record.get('value'))
        })

df = pd.DataFrame(records)

# 3. CLEANING: Convert to datetime and strip timezone for simplicity
df['timestamp'] = pd.to_datetime(df['timestamp'], utc=True).dt.tz_localize(None)

# 4. CLEANING: Create 'Date' and 'Hour' columns for your visualizations
df['Date'] = df['timestamp'].dt.date
df['Hour'] = df['timestamp'].dt.hour

# 5. AGGREGATION: Create a daily summary
daily_steps = df.groupby('Date')['steps'].sum().reset_index()

# Save both so we have options for Part 1
df.to_csv('hourly_steps_clean.csv', index=False)
daily_steps.to_csv('daily_steps_clean.csv', index=False)

print("Data is transformed, cleaned, and saved!")
print(daily_steps.head()) # This lets you see the first few days of your clean data