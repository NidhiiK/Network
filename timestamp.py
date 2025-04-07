import pandas as pd
import os
from datetime import datetime, timedelta

# Define the directory path for the processed folder
processed_folder = "processed"

# Define the starting timestamp and increment interval
start_timestamp = datetime(2024, 1, 1, 0, 0, 0)
time_increment = timedelta(seconds=1)

# List all files in the folder, ordered by name
all_files = sorted(os.listdir(processed_folder))

# Divide files into LTE1 and LTE2 halves
mid_index = len(all_files) // 2
lte1_files = all_files[:mid_index]
lte2_files = all_files[mid_index:]

# Initialize current timestamp for both LTE1 and LTE2
current_timestamp_lte1 = start_timestamp
current_timestamp_lte2 = start_timestamp

# Function to apply synchronized timestamps
def assign_synchronized_timestamps(file_list, current_timestamp):
    for file_name in file_list:
        file_path = os.path.join(processed_folder, file_name)
        df = pd.read_csv(file_path)
        
        # Assign consecutive timestamps starting from current_timestamp
        df['Timestamp'] = [current_timestamp + i * time_increment for i in range(len(df))]
        
        # Update the current timestamp for the next file
        current_timestamp += time_increment * len(df)
        
        # Save the modified file with updated timestamps
        df.to_csv(file_path, index=False)
    
    return current_timestamp

# Apply timestamps to LTE1 and LTE2 files, both starting from the same timestamp
current_timestamp_lte1 = assign_synchronized_timestamps(lte1_files, current_timestamp_lte1)
current_timestamp_lte2 = assign_synchronized_timestamps(lte2_files, current_timestamp_lte2)

print("Timestamps synchronized successfully across LTE1 and LTE2 files.")
