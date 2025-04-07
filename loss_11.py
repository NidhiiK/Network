import pandas as pd
import numpy as np
import os
import glob

# Define the folder path where files are stored
input_folder = "processed"
output_folder = "processed"

# Define thresholds for degraded conditions
LQI_threshold = 0.25  # Degraded LQI threshold
Loss_threshold = 5.0  # Packet loss percentage threshold for degraded link

# Process each CSV file in the folder
for file_path in glob.glob(os.path.join(input_folder, "*.csv")):
    # Load the CSV file
    data = pd.read_csv(file_path)

    # Add a new column for packet loss percentage with random values between 0 and 10
    np.random.seed(0)  # For reproducibility across all files
    data['LossPercentage'] = np.random.uniform(0, 10, size=len(data))

    # Apply the link switch condition based on degraded LQI or high packet loss
    data['LinkCondition'] = np.where(
        (data['LQI'] <= LQI_threshold) | (data['LossPercentage'] >= Loss_threshold), 
        1,  # Mark for switch if either condition is met
        0   # Otherwise, no switch
    )

    # Save the modified data back to the output folder, overwriting the original file
    data.to_csv(file_path, index=False)
    print(f"Processed and saved: {file_path}")

print("All files in the 'processed' folder have been updated.")
