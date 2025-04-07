import os
import pandas as pd

def combine_txt_files_by_type(input_folder, output_folder):
    # Ensure the output folder exists
    os.makedirs(output_folder, exist_ok=True)
    
    # Get all .txt files in the input folder
    txt_files = [f for f in os.listdir(input_folder) if f.endswith('.txt')]
    
    # Group files by parameter type
    parameter_files = {}
    for txt_file in txt_files:
        parameter = txt_file.split('_')[0]  # Extract parameter (e.g., rsrp, rsrq, sinr)
        if parameter not in parameter_files:
            parameter_files[parameter] = []
        parameter_files[parameter].append(txt_file)
    
    # Process each parameter type
    for parameter, files in parameter_files.items():
        combined_data = []
        
        for txt_file in files:
            txt_file_path = os.path.join(input_folder, txt_file)
            with open(txt_file_path, 'r') as file:
                lines = file.readlines()
            
            # Parse the lines into rows
            for line in lines:
                # Skip empty or improperly formatted lines
                values = line.strip().split()
                if len(values) == 4:  # Ensure the line has exactly 4 values
                    date, time, site_id, value = values
                    combined_data.append([date, time, site_id, value])
                else:
                    print(f"Skipped malformed line in {txt_file}: {line.strip()}")

        # Create a DataFrame for the combined data
        df = pd.DataFrame(combined_data, columns=['Date', 'Time', 'Site ID', parameter])
        
        # Save the combined data to a single CSV file in the output folder
        combined_csv_name = f"combined_{parameter}.csv"
        combined_csv_path = os.path.join(output_folder, combined_csv_name)
        df.to_csv(combined_csv_path, index=False)
        print(f"Combined data for {parameter} saved to {combined_csv_path}")

# Define input and output paths
input_folder = '/root/link_switching/prediction/html_csv_Conversion/data'  # Replace with your input folder
output_folder = '/root/link_switching/prediction/html_csv_Conversion/output_csvs'  # Replace with your output folder

# Run the function
combine_txt_files_by_type(input_folder, output_folder)
