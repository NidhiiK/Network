import pandas as pd
import numpy as np
import os
import glob
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier

# Constants
n = 1000  # Example: number of signal samples per test instance
x = 60  # Example: duration of each instance in seconds
p = 500  # Example: number of packets transmitted
c = 3  # Example: number of instances needed for a switching decision
f = 5 * 60  # Time period between instances in seconds (5 minutes)
z = 15 * 60  # Total duration of sample set in seconds (15 minutes)
LT = 0.25  # Loss Threshold

# Paths
processed_folder = "processed"

# Function to calculate average LQI in 5-minute intervals
def calculate_average_lqi(df, interval=5):
    # Resample data over the interval in minutes and compute mean LQI
    df['Timestamp'] = pd.to_datetime(df['Timestamp'])
    df.set_index('Timestamp', inplace=True)
    avg_lqi = df['LQI'].resample(f'{interval}T').mean().dropna()
    return avg_lqi

# Function to check degradation for each link
def check_degradation(lqi_series, threshold=LT):
    return (lqi_series.mean() <= threshold)  # If avg LQI <= threshold, mark as degraded

# List all processed files and divide into LTE1 and LTE2 based on file order
processed_files = sorted(glob.glob(os.path.join(processed_folder, "*.csv")))
half_count = len(processed_files) // 2
lte1_files = processed_files[:half_count]
lte2_files = processed_files[half_count:]

# Function to load and concatenate files
def load_files(file_list):
    df_list = [pd.read_csv(file) for file in file_list]
    return pd.concat(df_list, ignore_index=True)

# Load and process LTE1 and LTE2 data
lte1_df = load_files(lte1_files)
lte2_df = load_files(lte2_files)

# Calculate average LQI every 5 minutes within 15-minute intervals for both LTE links
lte1_avg_lqi = calculate_average_lqi(lte1_df, interval=5)
lte2_avg_lqi = calculate_average_lqi(lte2_df, interval=5)

# Check degradation within each 15-minute sample
time_periods = len(lte1_avg_lqi) // (z // (f * 3))  # Number of 15-min samples
results = []
for period in range(time_periods):
    # Select 15-minute sample data for both links
    lte1_sample = lte1_avg_lqi[period * 3:(period + 1) * 3]
    lte2_sample = lte2_avg_lqi[period * 3:(period + 1) * 3]

    # Check degradation condition
    lte1_degraded = check_degradation(lte1_sample)
    lte2_degraded = check_degradation(lte2_sample)

    # Determine switching decision
    if lte1_degraded and lte2_degraded:
        decision = "None"
    elif not lte1_degraded and lte2_degraded:
        decision = "LTE1"
    elif lte1_degraded and not lte2_degraded:
        decision = "LTE2"
    else:
        decision = "Both"

    results.append({
        'TimePeriod': period,
        'LTE1_AvgLQI': lte1_sample.mean(),
        'LTE2_AvgLQI': lte2_sample.mean(),
        'Decision': decision
    })

# Convert results to DataFrame
results_df = pd.DataFrame(results)
print(results_df)

# Machine Learning Model Training
# Label data for model training based on the results
lte1_df['Decision'] = np.where((results_df['Decision'] == "LTE1") | (results_df['Decision'] == "Both"), 1, 0)
lte2_df['Decision'] = np.where((results_df['Decision'] == "LTE2") | (results_df['Decision'] == "Both"), 1, 0)

# Combine data for training, with Decision label indicating switching condition
combined_df = pd.concat([lte1_df, lte2_df])

# Select features and target for training
X = combined_df[['RSRP', 'RSRQ', 'LQI']]
y = combined_df['Decision']

# Split data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)

# Initialize and train the model
model = RandomForestClassifier(random_state=42)
model.fit(X_train, y_train)

# Evaluate the model
accuracy = model.score(X_test, y_test)
print(f"Model accuracy: {accuracy * 100:.2f}%")
