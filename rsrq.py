import pandas as pd
import os
import glob

# Paths for folders
processed_folder = "processed"  # Folder with the processed CSV files

# RSRP and RSRQ thresholds and indices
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
    if rsrq >= -8:
        return 1
    elif -11 <= rsrq < -8:
        return 0.75
    elif -14 <= rsrq < -11:
        return 0.5
    else:  # RSRQ ≤ -14
        return 0.25

# Function to process each file
def process_file(file_path, network_mode):
    df = pd.read_csv(file_path)
    
    # Remove Switch column if it exists
    if 'Switch' in df.columns:
        df.drop(columns=['Switch'], inplace=True)
    
    # Convert RSRP and RSRQ columns to numeric, setting errors='coerce' to handle non-numeric values
    df['RSRP'] = pd.to_numeric(df['RSRP'], errors='coerce').fillna(-100)
    df['RSRQ'] = pd.to_numeric(df['RSRQ'], errors='coerce').fillna(-20)
    
    # Calculate indices for RSRP and RSRQ
    df['RSRPI'] = df['RSRP'].apply(get_rsrp_index)
    df['RSRQI'] = df['RSRQ'].apply(get_rsrq_index)
    
    # Calculate LQI based on RSRPI and RSRQI logic
    df['LQI'] = df.apply(lambda row: row['RSRQI'] if row['RSRQI'] >= 0.25 else row['RSRPI'], axis=1)
    
    # Calculate the rolling average of LQI over 5 samples
    df['LQI_avg'] = df['LQI'].rolling(window=5, min_periods=1).mean()
    
    # Determine LinkCondition based on average LQI (1 for switch condition, 0 for no switch)
    df['LinkCondition'] = df['LQI_avg'].apply(lambda x: 1 if x <= 0.25 else 0)
    
    # Drop the temporary LQI_avg column
    df.drop(columns=['LQI_avg'], inplace=True)
    
    # Set NetworkMode to either LTE1 or LTE2
    df['NetworkMode'] = network_mode

    # Save the modified file back
    df.to_csv(file_path, index=False)
    print(f"Processed and saved {file_path}")

# List all processed files
processed_files = sorted(glob.glob(os.path.join(processed_folder, "*.csv")))

# Divide files into two halves for LTE1 and LTE2
half_count = len(processed_files) // 2
lte1_files = processed_files[:half_count]
lte2_files = processed_files[half_count:]

# Process files with LTE1 and LTE2 NetworkMode
for file_path in lte1_files:
    process_file(file_path, "LTE1")

for file_path in lte2_files:
    process_file(file_path, "LTE2")
