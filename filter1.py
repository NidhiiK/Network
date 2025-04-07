import os
import pandas as pd

# Function to calculate LQI based on RSRP, RSRQ, and SNR (adjust as needed)
def calculate_lqi(row):
    try:
        rsrp = row['RSRP']
        rsrq = row['RSRQ']
        snr = row['SNR']
        # Example LQI formula; modify this based on the correct logic for LQI calculation
        lqi = (rsrp + rsrq + snr) / 3
        return lqi
    except Exception as e:
        print(f"Error calculating LQI for row: {row} - Error: {e}")
        return None

# Function to determine if a switch is needed (based on degradation in LQI)
def determine_switch(df, degradation_threshold=0.25, window_size=3):
    try:
        df['LQI'] = df.apply(calculate_lqi, axis=1)  # Calculate LQI for each row
        df['Switch'] = 0  # Default value for switch: 0 (no switch)

        # Check for continuous degradation in LQI over a given window of time
        for i in range(window_size, len(df)):
            if all(df['LQI'].iloc[i-window_size:i] <= degradation_threshold):  # Check degradation
                df.loc[i, 'Switch'] = 1  # Mark the need to switch in the 'Switch' column

        return df
    except Exception as e:
        print(f"Error determining switch: {e}")
        return df

# Function to process each file and save to output folder
def process_file(file_path, output_file_path):
    print(f"Processing file: {file_path}")
    try:
        df = pd.read_csv(file_path)
        print(f"Initial data read. Number of rows: {len(df)}")

        # Filter the necessary columns: Timestamp, NetworkMode, RSRP, RSRQ, SNR
        if {'Timestamp', 'NetworkMode', 'RSRP', 'RSRQ', 'SNR'}.issubset(df.columns):
            df = df[['Timestamp', 'NetworkMode', 'RSRP', 'RSRQ', 'SNR']]
        else:
            print(f"Error: Required columns not found in {file_path}")
            return

        # Keep only the rows where NetworkMode is LTE
        df = df[df['NetworkMode'] == 'LTE']
        print(f"Filtered LTE rows. Number of rows after filtering: {len(df)}")

        # Add LQI and Switch columns based on continuous degradation logic
        df = determine_switch(df)

        # Save the processed file to the output folder
        df.to_csv(output_file_path, index=False)
        print(f"Processed file saved: {output_file_path}")
    except Exception as e:
        print(f"Error processing {file_path}: {e}")

# Function to process all files in the input folder
def process_all_files(input_folder, output_folder):
    # Create the output folder if it doesn't exist
    os.makedirs(output_folder, exist_ok=True)

    # Loop through all CSV files in the input folder
    for filename in os.listdir(input_folder):
        if filename.endswith('.csv'):  # Only process CSV files
            file_path = os.path.join(input_folder, filename)
            output_file_path = os.path.join(output_folder, f"processed_{filename}")
            process_file(file_path, output_file_path)
        else:
            print(f"Skipping non-CSV file: {filename}")

# Main execution
input_folder = '/root/link_switching/extracted/train'  # Update this to your input folder path
output_folder = '/root/link_switching/processed'  # Update this to your desired output folder path

print(f"Input folder: {input_folder}")
print(f"Output folder: {output_folder}")

if os.path.exists(input_folder):
    process_all_files(input_folder, output_folder)
    print("Processing complete.")
else:
    print(f"Error: Input folder {input_folder} does not exist.")
