import zipfile
import os
import pandas as pd

# Function to calculate LQI based on RSRP, RSRQ, and SNR
def calculate_lqi(row):
    try:
        rsrp = float(row['RSRP'])
        rsrq = float(row['RSRQ'])
        snr = float(row['SNR'])
        lqi = (rsrp + rsrq + snr) / -300  # Normalizing for LQI range (adjust this formula as needed)
        return max(0, min(1, lqi))  # Ensure LQI is between 0 and 1
    except ValueError:
        return None

# Function to process a single file: filter for LTE, calculate LQI, add 'switch' column
def process_file(file_path):
    df = pd.read_csv(file_path)
    # Filter for LTE network only
    df_lte = df[df['NetworkMode'] == 'LTE'].copy()
    # Calculate LQI for each row
    df_lte['LQI'] = df_lte.apply(calculate_lqi, axis=1)
    # Determine when to switch based on continuous degradation (LQI <= 0.25)
    df_lte['switch'] = df_lte['LQI'].rolling(window=5).apply(lambda x: (x <= 0.25).all()).fillna(0).astype(int)
    # Keep only relevant columns (Timestamp, RSRP, RSRQ, SNR, LQI, and Switch)
    df_filtered = df_lte[['Timestamp', 'RSRP', 'RSRQ', 'SNR', 'LQI', 'switch']]
    return df_filtered

# Function to process all CSV files in the extracted folder
def process_all_files(input_folder, output_folder):
    # List all CSV files
    files = [f for f in os.listdir(input_folder) if f.endswith('.csv')]
    for file_name in files:
        file_path = os.path.join(input_folder, file_name)
        processed_data = process_file(file_path)
        # Save processed data to output folder
        output_path = os.path.join(output_folder, file_name)
        processed_data.to_csv(output_path, index=False)
        print(f"Processed {file_name} and saved to {output_path}")

# Extracting the zip file
zip_file_path = '/root/link_switching/train.zip'  # Change this to the correct zip path
extract_dir = '/root/link_switching/extracted'  # Folder where zip content will be extracted

# Extract zip if not already extracted
if not os.path.exists(extract_dir):
    with zipfile.ZipFile(zip_file_path, 'r') as zip_ref:
        zip_ref.extractall(extract_dir)
        print(f"Extracted files to {extract_dir}")

# Set input and output folders
input_folder = extract_dir  # The folder containing extracted CSVs
output_folder = '/root/link_switching/processed'  # Folder for processed files

# Make sure the output folder exists
os.makedirs(output_folder, exist_ok=True)

# Process all files
process_all_files(input_folder, output_folder)
