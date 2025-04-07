import pandas as pd
import os
import numpy as np
from datetime import datetime, timedelta

# Define the directory path for the processed folder
processed_folder = "processed"

# Define the starting timestamp and increment interval
start_timestamp = datetime(2024, 1, 1, 0, 0, 0)
time_increment = timedelta(seconds=1)

# Define the logic functions
def get_rsrp_index(rsrp):
    if rsrp >= -80:
        return 1
    elif -90 <= rsrp < -80:
        return 0.75
    elif -100 <= rsrp < -90:
        return 0.5
    else:
        return 0.25

def get_rsrq_index(rsrq):
    if rsrq >= -10:
        return 1
    elif -15 <= rsrq < -10:
        return 0.75
    elif -20 <= rsrq < -15:
        return 0.5
    else:
        return 0.25

# Function to set timestamps and modify RSRQ values
def process_file(file_path, current_timestamp):
    df = pd.read_csv(file_path)
    
    # Set consecutive timestamps starting from current_timestamp
    df['Timestamp'] = [current_timestamp + i * time_increment for i in range(len(df))]
    
    # Set approximately 30% of RSRQ values to None to simulate missing data
    rsrq_sample_count = int(len(df) * 0.3)
    null_indices = np.random.choice(df.index, rsrq_sample_count, replace=False)
    df.loc[null_indices, 'RSRQ'] = np.nan  # Set RSRQ to NaN
    
    # Convert RSRP and RSRQ to numeric, handling missing values
    df['RSRP'] = pd.to_numeric(df['RSRP'], errors='coerce').fillna(-100)
    df['RSRQ'] = pd.to_numeric(df['RSRQ'], errors='coerce')

    # Calculate RSRPI and RSRQI
    df['RSRPI'] = df['RSRP'].apply(get_rsrp_index)
    df['RSRQI'] = df['RSRQ'].apply(lambda x: get_rsrq_index(x) if pd.notnull(x) else np.nan)

    # Calculate LQI based on available RSRQI or fallback to RSRPI
    df['LQI'] = df.apply(lambda row: row['RSRQI'] if pd.notnull(row['RSRQI']) and row['RSRQI'] >= 0.25 else row['RSRPI'], axis=1)

    # Calculate the rolling average of LQI over 5 samples
    df['LQI_avg'] = df['LQI'].rolling(window=5, min_periods=1).mean()

    # Determine LinkCondition based on LQI_avg (1 for switch, 0 for no switch)
    df['LinkCondition'] = df['LQI_avg'].apply(lambda x: 1 if x <= 0.25 else 0)

    # Save modified file with updated timestamps, LQI, and LinkCondition
    df.to_csv(file_path, index=False)
    
    # Return updated timestamp for next file
    return current_timestamp + time_increment * len(df)

# List and sort files in the processed folder
all_files = sorted(os.listdir(processed_folder))

# Divide files for LTE1 and LTE2
mid_index = len(all_files) // 2
lte1_files = all_files[:mid_index]
lte2_files = all_files[mid_index:]

# Initialize current timestamp for LTE1 and LTE2
current_timestamp = start_timestamp

# Apply timestamp synchronization and processing to LTE1 and LTE2 files
for file_name in lte1_files + lte2_files:
    file_path = os.path.join(processed_folder, file_name)
    current_timestamp = process_file(file_path, current_timestamp)

print("Processing completed. Timestamps aligned, RSRQ values set to null for ~30%, LQI and LinkCondition updated.")
