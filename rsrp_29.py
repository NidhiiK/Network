import pandas as pd
import numpy as np
import glob
import os

# Define functions based on provided logic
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

# Function to process each file in place
def process_file_in_place(file_path):
    df = pd.read_csv(file_path)
    
    # Remove the Switch column if it exists
    if 'Switch' in df.columns:
        df.drop(columns=['Switch'], inplace=True)
    
    # Convert RSRP and RSRQ columns to numeric, setting errors='coerce' to handle non-numeric values
    df['RSRP'] = pd.to_numeric(df['RSRP'], errors='coerce').fillna(-100)
    df['RSRQ'] = pd.to_numeric(df['RSRQ'], errors='coerce').fillna(-20)
    
    # Calculate the number of RSRQ values to set to NaN (30% per file)
    rsrq_non_nan_count = df['RSRQ'].count()
    num_to_remove = int(rsrq_non_nan_count * 0.3)
    
    # Randomly set 30% of RSRQ values to NaN
    rsrq_indices = df[df['RSRQ'].notna()].sample(num_to_remove).index
    df.loc[rsrq_indices, 'RSRQ'] = np.nan
    
    # Calculate RSRPI and RSRQI indices
    df['RSRPI'] = df['RSRP'].apply(get_rsrp_index)
    df['RSRQI'] = df['RSRQ'].apply(lambda x: get_rsrq_index(x) if not np.isnan(x) else np.nan)
    
    # Calculate LQI based on RSRQI if available, otherwise use RSRPI
    df['LQI'] = df.apply(lambda row: row['RSRQI'] if not np.isnan(row['RSRQI']) and row['RSRQI'] >= 0.25 else row['RSRPI'], axis=1)
    
    # Calculate the rolling average of LQI over 5 samples
    df['LQI_avg'] = df['LQI'].rolling(window=5, min_periods=1).mean()
    
    # Determine LinkCondition based on average LQI (1 for switch condition, 0 for no switch)
    df['LinkCondition'] = df['LQI_avg'].apply(lambda x: 1 if x <= 0.25 else 0)
    
    # Save the modified file back to the same location
    df.to_csv(file_path, index=False)

# Process all files in the folder
processed_folder = 'processed'  # Replace with actual path to the processed folder
all_files = glob.glob(os.path.join(processed_folder, '*.csv'))

for file_path in all_files:
    process_file_in_place(file_path)

print("Processed all files in place and updated LinkCondition based on modified LQI logic.")
