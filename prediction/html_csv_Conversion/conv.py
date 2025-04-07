import os
import csv

def process_files(input_folder, output_folder):
    # Ensure the output folder exists
    os.makedirs(output_folder, exist_ok=True)

    # Iterate over all files in the input folder
    for filename in os.listdir(input_folder):
        if filename.startswith(("rsrp", "rsrq", "sinr")):  # Process only relevant files
            process_single_file(os.path.join(input_folder, filename), output_folder)

def process_single_file(input_file, output_folder):
    # Determine the type from the filename (e.g., "rsrp" from "rsrp_452")
    file_type = os.path.basename(input_file).split('_')[0].upper()  # RSRP, RSRQ, or SINR
    output_csv_file = os.path.join(output_folder, f"{file_type}.csv")

    rows = []

    # Read and process the file
    with open(input_file, 'r', encoding='utf-8') as file:
        for line in file:
            # Split the line into components
            parts = line.strip().split()
            if len(parts) == 4:  # Ensure valid format: Date, Time, Site ID, Value
                date, time, site_id, value = parts
                rows.append([date, time, site_id, value])

    # Write to CSV
    with open(output_csv_file, 'w', newline='', encoding='utf-8') as csvfile:
        csv_writer = csv.writer(csvfile)
        # Write header
        csv_writer.writerow(["Date", "Time", "Site ID", file_type])
        csv_writer.writerows(rows)

    print(f"Processed {input_file} -> {output_csv_file}")

# Example usage
input_folder = '/root/link_switching/prediction/html_csv_Conversion/data'  # Replace with actual folder
output_folder = '/root/link_switching/prediction/html_csv_Conversion/output_csvs'

process_files(input_folder, output_folder)
